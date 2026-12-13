"""Cohort retention and publication popularity from Meta Kaggle CSV files."""
import argparse
from pathlib import Path

import pandas as pd


def read_dates(path, columns, date):
    frame = pd.read_csv(path, usecols=columns)
    frame[date] = pd.to_datetime(frame[date], format="mixed", errors="coerce")
    return frame


def retention(events, snapshot, days=180):
    events = events.dropna(subset=["UserId", "CompetitionId", "RequestDate"])
    events = events[events.RequestDate < snapshot]
    first_events = events.groupby(["UserId", "CompetitionId"], as_index=False).RequestDate.min()
    first_two = first_events.sort_values("RequestDate").groupby("UserId").head(2)
    users = first_two.groupby("UserId").RequestDate.agg(["min", "max", "size"])
    horizon = pd.Timedelta(days=days)
    users = users[users["min"] + horizon < snapshot].copy()
    users["returned"] = users["size"].eq(2) & (users["max"] - users["min"]).le(horizon)
    users["cohort"] = users["min"].dt.year
    return users.groupby("cohort")["returned"].agg(users="size", returned="sum", rate="mean")


def popularity(frame, snapshot, date, views="TotalViews", votes="TotalVotes"):
    age = (snapshot - frame[date]).dt.days
    frame = frame.loc[(age >= 0) & frame[views].ge(0) & frame[votes].ge(0)].copy()
    frame["age"] = pd.cut(age.loc[frame.index], [-1, 29, 179, 364, float("inf")],
                          labels=["0–29", "30–179", "180–364", "365+"])
    return frame.groupby("age", observed=True).agg(
        publications=(views, "size"), median_views=(views, "median"), median_votes=(votes, "median"),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--snapshot", type=pd.Timestamp, required=True,
                        help="Exclusive observation boundary, e.g. 2026-11-06")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    teams = pd.read_csv(args.data / "Teams.csv", usecols=["Id", "CompetitionId"])
    members = read_dates(args.data / "TeamMemberships.csv", ["TeamId", "UserId", "RequestDate"], "RequestDate")
    events = members.join(teams.set_index("Id"), on="TeamId", how="inner", validate="many_to_one")
    retention(events, args.snapshot).to_csv(args.out / "retention.csv")
    kernels = read_dates(args.data / "Kernels.csv", ["MadePublicDate", "TotalViews", "TotalVotes"], "MadePublicDate")
    popularity(kernels, args.snapshot, "MadePublicDate").to_csv(args.out / "notebook_popularity.csv")
    datasets_path = args.data / "Datasets.csv"
    if datasets_path.is_file():
        datasets = read_dates(datasets_path, ["CreationDate", "TotalViews", "TotalVotes"], "CreationDate")
        popularity(datasets, args.snapshot, "CreationDate").to_csv(args.out / "dataset_popularity.csv")
    else:
        print("Datasets.csv is absent. Dataset popularity was not calculated.")


if __name__ == "__main__":
    main()
