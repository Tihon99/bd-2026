"""Датасет для модели: команды Featured-соревнований, признаки и цель (попадание в топ-10%).

Сборка долгая (Submissions читается по частям), поэтому результат кешируется в data/processed/.
Пересобрать из корня репозитория: python -m src.build_dataset
"""
import argparse
from pathlib import Path

import pandas as pd

from src.data_loader import DATA_DIR, iter_chunks, load
from src.features import team_features, submission_counts

PROCESSED_DIR = Path(__file__).resolve().parents[1] / "data" / "processed"
DATASET_PATH = PROCESSED_DIR / "teams_dataset.parquet"

# Только то, что известно в начале соревнования (общее число посылок — нет, это утечка)
# PerformanceTier в текущей выгрузке — уровень на сегодня, он может зависеть
# от результата этого соревнования. Не используем его, чтобы избежать утечки.
FEATURES = ["team_size", "max_prev_comps", "mean_prev_comps", "n_subs_first7d"]
TARGET = "top10"


def assemble(comp, teams, members, users, *, chunks=None) -> pd.DataFrame:
    featured = comp.loc[comp["HostSegmentTitle"] == "Featured", ["Id", "TotalTeams", "EnabledDate"]]
    df = teams.merge(featured, left_on="CompetitionId", right_on="Id", suffixes=("", "_comp"))
    df = df.loc[df.PrivateLeaderboardRank.gt(0) & df.TotalTeams.gt(0)].set_index("Id")

    df[TARGET] = df["PrivateLeaderboardRank"] / df["TotalTeams"] <= 0.1
    df["year"] = df["EnabledDate"].dt.year

    df = df.join(team_features(teams, members, users)).join(
        submission_counts(teams, comp, chunks=chunks))
    df["team_size"] = df["team_size"].fillna(1)
    df["n_subs_first7d"] = df["n_subs_first7d"].fillna(0)
    return df[["CompetitionId", "year"] + FEATURES + [TARGET]]


def build(data_dir: Path = DATA_DIR) -> pd.DataFrame:
    comp, teams, members, users = (
        load(name, data_dir=data_dir)
        for name in ("Competitions", "Teams", "TeamMemberships", "Users")
    )
    return assemble(comp, teams, members, users,
                    chunks=iter_chunks("Submissions", data_dir=data_dir))


def get_dataset(rebuild: bool = False) -> pd.DataFrame:
    """Датасет из кеша; если кеша нет (или rebuild=True) — собирает заново."""
    if DATASET_PATH.exists() and not rebuild:
        return pd.read_parquet(DATASET_PATH)
    df = build()
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df.to_parquet(DATASET_PATH)
    return df


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA_DIR)
    parser.add_argument("--out", type=Path, default=DATASET_PATH)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Output already exists. Choose a new --out path.")
    data = build(args.data)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    data.to_parquet(args.out)
    print(f"{len(data)} команд, доля top10: {data[TARGET].mean():.3f}")
    print(f"сохранено: {args.out}")
