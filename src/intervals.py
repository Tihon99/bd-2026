import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.metrics import roc_auc_score, average_precision_score
from .temporal_report import read_dates, competition_windows, result_labels, early_activity

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--snapshot", type=pd.Timestamp, required=True)
    parser.add_argument("--cutoff", type=pd.Timestamp, default=pd.Timestamp("2024-01-01"))
    args = parser.parse_args()
    if args.snapshot <= args.cutoff:
        parser.error("--snapshot must be later than --cutoff")
    comp = read_dates(args.data / "Competitions.csv",
                      ["Id", "HostSegmentTitle", "EnabledDate", "DeadlineDate", "TotalTeams"], "EnabledDate")
    comp["DeadlineDate"] = pd.to_datetime(comp.DeadlineDate, format="mixed", errors="coerce")
    windows = competition_windows(comp, args.cutoff, args.snapshot)
    teams = pd.read_csv(args.data / "Teams.csv", usecols=["Id", "CompetitionId", "PrivateLeaderboardRank"])
    labels = result_labels(teams, windows)
    chunks = pd.read_csv(args.data / "Submissions.csv", usecols=["TeamId", "SubmissionDate", "IsAfterDeadline"],
                         chunksize=500_000)
    activity = early_activity(
        (chunk.assign(SubmissionDate=pd.to_datetime(chunk.SubmissionDate, format="mixed", errors="coerce"))
         for chunk in chunks), labels)
    frame = labels.join(activity, how="inner")

    train, test = frame[frame.period.eq("train")], frame[frame.period.eq("test")]
    x = ["submissions_7d"]
    model = LGBMClassifier(n_estimators=100, random_state=42, n_jobs=4, verbosity=-1)
    model.fit(train[x], train.top10)
    y = test.top10.to_numpy()
    a = test.submissions_7d.to_numpy()
    b = model.predict_proba(test[x])[:, 1]
    groups = list(test.groupby("CompetitionId").indices.values())
    rng = np.random.default_rng(42)
    def metrics(ix):
        result = {}
        for label, func in (("auc",roc_auc_score),("ap",average_precision_score)):
            left, right = (float(func(y[ix], z[ix])) for z in (a,b))
            result.update({label:left, label+"_gb":right, label+"_delta":right-left})
        return result
    draws = []
    for _ in range(1000):
        ix = np.concatenate([groups[j] for j in rng.integers(len(groups),size=len(groups))])
        if np.unique(y[ix]).size == 2:
            draws.append(metrics(ix))
    args.out.mkdir(parents=True, exist_ok=False)
    raw = pd.DataFrame(draws)
    raw.to_csv(args.out/"draws.csv",index=False)
    stats = raw.quantile([.025,.975]).T
    stats["estimate"] = pd.Series(metrics(slice(None)))
    stats.to_csv(args.out/"intervals.csv")

if __name__ == "__main__":
    main()
