"""Загрузка таблиц Meta Kaggle из data/raw."""
from pathlib import Path
from typing import Iterator

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"

# Читаем только нужные колонки: некоторые таблицы весят гигабайты
COLUMNS = {
    "Competitions": [
        "Id", "Slug", "Title", "HostSegmentTitle", "EnabledDate", "DeadlineDate",
        "RewardType", "RewardQuantity", "TotalTeams", "TotalCompetitors", "TotalSubmissions",
    ],
    "Users": ["Id", "UserName", "RegisterDate", "PerformanceTier"],
    "Teams": [
        "Id", "CompetitionId", "TeamLeaderId", "ScoreFirstSubmittedDate",
        "LastSubmissionDate", "Medal", "PrivateLeaderboardRank",
    ],
    "TeamMemberships": ["TeamId", "UserId", "RequestDate"],
    "Submissions": ["TeamId", "SubmissionDate", "IsAfterDeadline"],
    "Kernels": [
        "Id", "AuthorUserId", "CreationDate", "MadePublicDate",
        "TotalViews", "TotalComments", "TotalVotes",
    ],
    "Tags": ["Id", "Name"],
    "CompetitionTags": ["CompetitionId", "TagId"],
    "KernelTags": ["KernelId", "TagId"],
}

DATE_COLUMNS = {
    "Competitions": ["EnabledDate", "DeadlineDate"],
    "Users": ["RegisterDate"],
    "Teams": ["ScoreFirstSubmittedDate", "LastSubmissionDate"],
    "TeamMemberships": ["RequestDate"],
    "Submissions": ["SubmissionDate"],
    "Kernels": ["CreationDate", "MadePublicDate"],
}

TIERS = {0: "Novice", 1: "Contributor", 2: "Expert", 3: "Master", 4: "Grandmaster", 5: "Staff"}


def _path(name: str, data_dir: Path = DATA_DIR) -> Path:
    path = data_dir / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(f"{path} не найден — скачайте данные в data/raw/")
    return path


def _parse_dates(df: pd.DataFrame, name: str) -> pd.DataFrame:
    for col in DATE_COLUMNS.get(name, []):
        df[col] = pd.to_datetime(df[col], format="mixed", errors="coerce")
    return df


def load(name: str, nrows: int | None = None, *, data_dir: Path = DATA_DIR) -> pd.DataFrame:
    """Читает data/raw/<name>.csv, оставляет нужные колонки и парсит даты."""
    df = pd.read_csv(_path(name, data_dir), usecols=COLUMNS.get(name), nrows=nrows, low_memory=False)
    return _parse_dates(df, name)


def iter_chunks(name: str, chunksize: int = 1_000_000, *, data_dir: Path = DATA_DIR) -> Iterator[pd.DataFrame]:
    """Читает большую таблицу (например, Submissions) по частям."""
    for chunk in pd.read_csv(_path(name, data_dir), usecols=COLUMNS.get(name), chunksize=chunksize):
        yield _parse_dates(chunk, name)
