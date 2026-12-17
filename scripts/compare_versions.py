"""Compare historical and fresh Kaggle tables. Report drift, not data loss."""
from pathlib import Path
import pandas as pd
import argparse, json, hashlib

def digest(path):
    checksum = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            checksum.update(chunk)
    return checksum.hexdigest()


def compare(local, remote, columns):
    def read(file):
        data = pd.read_csv(file, usecols=columns, dtype=str, keep_default_na=False)
        if data.Id.str.strip().eq("").any() or data.Id.duplicated().any():
            raise ValueError(f"{file.name}: missing or duplicate key")
        return data.set_index("Id")[columns[1:]]
    left, right = read(local), read(remote)
    common = left.index.intersection(right.index)
    matches = left.loc[common].eq(right.loc[common]).all(axis=1)
    return dict(local=len(left), source=len(right), common=len(common),
                local_only=len(left)-len(common), source_only=len(right)-len(common),
                equal_fields=int(matches.sum()), fields=columns[1:],
                sha256=[digest(p) for p in (local,remote)])

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    for arg in ("local","remote","report"):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    checks={"Competitions":["Id","Slug","HostSegmentTitle","EnabledDate"],
            "CompetitionTags":["Id","CompetitionId","TagId"], "Tags":["Id","Name"]}
    out={name:compare(args.local/(name+".csv"),args.remote/(name+".csv"),cols)
         for name,cols in checks.items()}
    with args.report.open("x",encoding="utf8") as f:
        json.dump(out,f,indent=2)
    for name,row in out.items():
        print(name,*list(row.values())[:6])

