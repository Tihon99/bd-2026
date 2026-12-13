"""Run an equivalent reduction on one or two local worker processes."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import platform
import statistics
import sys
import time

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.temporal_report import competition_windows, result_labels, early_activity

COLUMNS = ["TeamId", "SubmissionDate", "IsAfterDeadline"]
LABELS = None


def initialize(path):
    global LABELS
    LABELS = pd.read_parquet(path)


def process(path):
    frame = pd.read_parquet(path)
    frame["SubmissionDate"] = pd.to_datetime(frame["SubmissionDate"], format="mixed", errors="coerce")
    return early_activity([frame], LABELS)


def run(files, labels_path, workers):
    start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=workers, initializer=initialize, initargs=(labels_path,)) as pool:
        parts = list(pool.map(process, files))
    result = pd.concat(parts).groupby(level=0).sum().sort_index()
    return result, time.perf_counter() - start


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--rows", type=int, default=8_000_000)
    args = parser.parse_args()
    args.scratch.mkdir()
    comp = pd.read_csv(args.data / "Competitions.csv", usecols=[
        "Id", "HostSegmentTitle", "EnabledDate", "DeadlineDate", "TotalTeams"])
    for col in ["EnabledDate", "DeadlineDate"]:
        comp[col] = pd.to_datetime(comp[col], format="mixed", errors="coerce")
    windows = competition_windows(comp, pd.Timestamp("2024-01-01"), pd.Timestamp("2026-11-06"))
    teams = pd.read_csv(args.data / "Teams.csv", usecols=["Id", "CompetitionId", "PrivateLeaderboardRank"])
    labels = result_labels(teams, windows)[["EnabledDate"]]
    label_path = args.scratch / "lookup.parquet"
    labels.to_parquet(label_path)
    files, rows = [], 0
    for part in pd.read_csv(args.data / "Submissions.csv", usecols=COLUMNS,
                            dtype={"IsAfterDeadline": "string"}, nrows=args.rows, chunksize=500_000):
        file = args.scratch / f"part-{len(files):02}.parquet"
        part.to_parquet(file, index=False)
        files.append(file)
        rows += len(part)
    samples = {1: [], 2: []}
    expected = None
    for order in [(1, 2), (2, 1), (1, 2)]:
        for workers in order:
            result, elapsed = run(files, label_path, workers)
            if expected is None:
                expected = result
                if expected.empty:
                    raise RuntimeError("The chosen input has no matching teams")
            else:
                pd.testing.assert_series_equal(expected, result)
            samples[workers].append(elapsed)
            print(f"{workers} workers: {elapsed:.3f}s", flush=True)
    data = {"rows": rows, "partitions": len(files), "matching_teams": len(expected),
            "counted_submissions": int(expected.sum()), "equal": True,
            "seconds": samples, "median": {w: statistics.median(v) for w,v in samples.items()},
            "python": platform.python_version(), "os": platform.platform(), "pandas": pd.__version__}
    with args.output.open("x", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


if __name__ == "__main__":
    main()
