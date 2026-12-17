"""Audit a local snapshot. Optional reference must be from the same version."""
import argparse
import json
from pathlib import Path
import pandas as pd

TABLES = "Competitions CompetitionTags Tags Teams TeamMemberships Users Submissions Kernels KernelTags".split()


def audit(folder, reference=None, tables=TABLES):
    result = {}
    for table in tables:
        file = folder / (table + ".csv")
        ids = pd.read_csv(file, usecols=["Id"], dtype={"Id": "Int64"})["Id"]
        stats = dict(rows=len(ids), missing=int(ids.isna().sum()),
                     duplicates=int(ids.dropna().duplicated().sum()))
        if reference:
            other = reference / file.name
            if other.samefile(file):
                raise ValueError("Independent source required")
            source = pd.read_csv(other, usecols=["Id"], dtype={"Id": "Int64"})["Id"]
            stats.update(source_rows=len(source), absent=int((~source.isin(ids)).sum()),
                         extra=int((~ids.isin(source)).sum()),
                         source_invalid=int(source.isna().sum()+source.duplicated().sum()))
            del source
        result[table] = stats
        del ids
    return result


def valid(result):
    return all(not any(v for k,v in row.items() if k not in ("rows","source_rows"))
               and row["rows"] > 0 for row in result.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = audit(args.folder, args.reference)
    with args.out.open("x") as stream:
        json.dump(report, stream, indent=2)
    raise SystemExit(0 if valid(report) else 1)
