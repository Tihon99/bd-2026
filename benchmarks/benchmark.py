"""Baseline timing of the existing Meta Kaggle methods on full real CSV files."""
import argparse
from collections import defaultdict
from contextlib import contextmanager
import csv
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import threading
import time
from unittest.mock import patch

INTERVAL = .025
ROOT = Path(__file__).resolve().parent
STAGES = ("read_csv", "features", "training", "analysis", "export", "complete")
FILES = ("Competitions", "Teams", "TeamMemberships", "Users", "Submissions", "CompetitionTags", "Tags")


def worker(data, out, initialization_start):
    sys.path.insert(0, str(ROOT.parent))
    import pandas as pd
    import psutil
    from matplotlib.figure import Figure
    from src import competition_report, model_report
    from src.build_dataset import assemble
    from src.data_loader import load, _parse_dates, COLUMNS
    from src.team_report import summarize

    process = psutil.Process()
    phase = None
    peak = defaultdict(int)
    seconds = defaultdict(float)
    rows = {}
    stop = threading.Event()

    def sample():
        rss = process.memory_info().rss
        peak["complete"] = max(peak["complete"], rss)
        if phase:
            peak[phase] = max(peak[phase], rss)

    def poll():
        while not stop.wait(INTERVAL):
            sample()

    @contextmanager
    def measure(name):
        nonlocal phase
        previous = phase
        phase = name
        start = time.perf_counter()
        sample()
        try:
            yield
        finally:
            elapsed = time.perf_counter() - start
            sample()
            seconds[name] += elapsed
            if previous is not None and previous != name:
                seconds[previous] -= elapsed
            phase = previous

    out.mkdir()
    initialization = time.perf_counter() - initialization_start
    watcher = threading.Thread(target=poll, daemon=True)
    watcher.start()
    start = time.perf_counter()
    try:
        # Keep the loader's parsing rules, while timing parser I/O independently.
        read_csv = pd.read_csv
        def read(*args, **kwargs):
            with measure("read_csv"):
                result = read_csv(*args, **kwargs)
            if isinstance(result, pd.DataFrame):
                rows[Path(args[0]).stem] = len(result)
            return result
        savefig = Figure.savefig
        def save(self, *args, **kwargs):
            with measure("export"):
                return savefig(self, *args, **kwargs)
        to_csv = pd.DataFrame.to_csv
        series_csv = pd.Series.to_csv
        def export_csv(original):
            def write(self, *args, **kwargs):
                with measure("export"):
                    return original(self, *args, **kwargs)
            return write

        def measured_chunks():
            with measure("read_csv"):
                reader = read_csv(data / "Submissions.csv", usecols=COLUMNS["Submissions"],
                                  chunksize=1_000_000)
            count = 0
            with reader:
                while True:
                    with measure("read_csv"):
                        chunk = next(reader, None)
                    if chunk is None:
                        break
                    count += len(chunk)
                    yield _parse_dates(chunk, "Submissions")
            rows["Submissions"] = count

        with patch.object(pd, "read_csv", read):
            with measure("features"):
                comp, teams, members, users = [
                    load(name, data_dir=data) for name in ("Competitions", "Teams", "TeamMemberships", "Users")]
                frame = assemble(comp, teams, members, users, chunks=measured_chunks())
                del comp, teams, members, users
            with measure("training"):
                model = model_report.summarize(frame)
            with measure("analysis"):
                team = summarize(frame)
                with patch.object(Figure, "savefig", save), \
                     patch.object(pd.DataFrame, "to_csv", export_csv(to_csv)), \
                     patch.object(pd.Series, "to_csv", export_csv(series_csv)):
                    competition_report.main(["--data", str(data), "--out", str(out / "competition"),
                                             "--snapshot", "2026-11-06"])
            with measure("export"):
                frame.to_parquet(out / "teams.parquet")
                model.to_csv(out / "model.csv", index=False)
                team.to_csv(out / "teams.csv", index=False)
                import matplotlib.pyplot as plt
                plt.close("all")
        seconds["complete"] = time.perf_counter() - start
        sample()
    finally:
        stop.set()
        watcher.join()
    (out / "metrics.json").write_text(json.dumps({
        "seconds": seconds, "rss_bytes": peak, "initialization_s": initialization,
        "rows": rows, "feature_shape": frame.shape,
        "featured_competitions": int(frame.CompetitionId.nunique()),
        "native_peak_rss_bytes": getattr(process.memory_info(), "peak_wset", None),
    }), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument("--worker", action="store_true")
    args = parser.parse_args()
    if args.worker:
        worker(args.data, args.out, BOOT)
        return
    import psutil
    import importlib.metadata as md
    args.scratch.mkdir()
    runs = []
    for i in range(6):
        target = args.scratch / f"run-{i}"
        subprocess.run([sys.executable, __file__, "--worker", "--data", str(args.data),
                        "--out", str(target), "--scratch", str(args.scratch)], check=True)
        record = json.loads((target / "metrics.json").read_text())
        runs.append(record)
        print(f"run {i}: {record['seconds']['complete']:.2f} s", flush=True)
    with (args.out / "benchmark_raw.csv").open("x", newline="") as file:
        w = csv.writer(file)
        w.writerow(["run", "warmup", "stage", "seconds", "peak_rss_mb", "initialization_s", "native_peak_rss_mb"])
        for i, record in enumerate(runs):
            for stage in STAGES:
                w.writerow([i, i == 0, stage, record["seconds"][stage],
                            record["rss_bytes"][stage]/1e6, record["initialization_s"],
                            (record["native_peak_rss_bytes"] or 0)/1e6 if stage == "complete" else ""])
    with (args.out / "benchmark_summary.csv").open("x", newline="") as file:
        w = csv.writer(file)
        w.writerow(["stage", "mean_s", "median_s", "stdev_s", "peak_rss_mb", "time_share_pct"])
        for stage in STAGES:
            times = [r["seconds"][stage] for r in runs[1:]]
            shares = [100*r["seconds"][stage]/r["seconds"]["complete"] for r in runs[1:]]
            w.writerow([stage, statistics.mean(times), statistics.median(times), statistics.stdev(times),
                        max(r["rss_bytes"][stage] for r in runs[1:])/1e6, statistics.mean(shares)])
    cpu = platform.processor()
    if sys.platform == "win32":
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
            cpu = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
    env = {"cpu": cpu, "physical_cores": psutil.cpu_count(logical=False),
           "logical_cores": psutil.cpu_count(), "ram_bytes": psutil.virtual_memory().total,
           "gpu_used": False, "os": platform.platform(), "python": platform.python_version(),
           "libraries": {p: md.version(p) for p in ("pandas", "numpy", "lightgbm", "scikit-learn",
                                                     "matplotlib", "psutil", "pyarrow")},
           "input_bytes": {n: (args.data / f"{n}.csv").stat().st_size for n in FILES},
           "rows": runs[1]["rows"], "feature_shape": runs[1]["feature_shape"],
           "featured_competitions": runs[1]["featured_competitions"],
           "repeats": 5, "warmup_runs": 1, "rss_interval_s": INTERVAL}
    with (args.out / "benchmark_environment.json").open("x", encoding="utf-8") as file:
        json.dump(env, file, indent=2)


if __name__ == "__main__":
    BOOT = time.perf_counter()
    main()
