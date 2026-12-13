"""Compare baselines on competitions that start after the training cutoff."""
import argparse
from pathlib import Path

from lightgbm import LGBMClassifier
import pandas as pd

from .community_report import read_dates
from .modeling import baseline_models, evaluate


def competition_windows(frame, cutoff, snapshot):
    start, end = frame.EnabledDate, frame.DeadlineDate
    eligible = frame.HostSegmentTitle.eq("Featured") & (start + pd.Timedelta(days=7)).le(end)
    train = eligible & end.lt(cutoff)
    test = eligible & start.ge(cutoff) & end.lt(snapshot)
    return frame.loc[train | test].assign(period="train").assign(
        period=lambda x: x.period.mask(test.loc[x.index], "test"))


def result_labels(teams, windows):
    joined = teams.merge(windows, left_on="CompetitionId", right_on="Id", suffixes=("", "_competition"),
                         validate="many_to_one")
    valid = joined.PrivateLeaderboardRank.gt(0) & joined.TotalTeams.gt(0)
    joined = joined.loc[valid].copy()
    joined["top10"] = joined.PrivateLeaderboardRank.div(joined.TotalTeams).le(0.1)
    return joined.set_index("Id", verify_integrity=True)


def early_activity(chunks, teams):
    counts = pd.Series(dtype="int64")
    for chunk in chunks:
        start = chunk.TeamId.map(teams.EnabledDate)
        elapsed = chunk.SubmissionDate - start
        after_deadline = chunk.IsAfterDeadline.astype(str).str.strip().str.lower()
        mask = elapsed.ge(pd.Timedelta(0)) & elapsed.lt(pd.Timedelta(days=7)) & after_deadline.isin(["false", "0"])
        counts = counts.add(chunk.loc[mask, "TeamId"].value_counts(), fill_value=0)
    return counts.astype("int64").rename("submissions_7d")


def score(frame, booster=None):
    train, test = frame[frame.period.eq("train")], frame[frame.period.eq("test")]
    if train.top10.nunique() != 2 or test.top10.nunique() != 2:
        raise ValueError("Both periods must contain examples of both classes")
    feature = ["submissions_7d"]
    rows = []
    models = baseline_models()
    models["lightgbm"] = booster if booster is not None else LGBMClassifier(
        n_estimators=100, random_state=42, n_jobs=4, verbosity=-1,
    )
    for name, model in models.items():
        model.fit(train[feature], train.top10)
        values = evaluate(test.top10, model.predict_proba(test[feature])[:, 1])
        rows.append(dict(model=name, **values))
    rows.append(dict(model="submission_count", **evaluate(test.top10, test.submissions_7d)))
    return pd.DataFrame(rows)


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
    scores = score(frame)
    args.out.mkdir(parents=True, exist_ok=True)
    scores.to_csv(args.out / "temporal_scores.csv", index=False)
    frame.groupby("period").agg(teams=("top10", "size"), competitions=("CompetitionId", "nunique"),
                                  top10_rate=("top10", "mean")).to_csv(args.out / "temporal_sample.csv")


if __name__ == "__main__":
    main()
