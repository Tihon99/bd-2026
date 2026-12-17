import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd
from lightgbm import LGBMClassifier

from src.build_dataset import assemble
from src.community_report import popularity, retention
from src.temporal_report import competition_windows, early_activity, score


class PipelineTests(unittest.TestCase):
    def test_feature_table_excludes_invalid_labels_and_late_submissions(self):
        competitions = pd.DataFrame({
            "Id": [1], "HostSegmentTitle": ["Featured"],
            "TotalTeams": [20], "EnabledDate": pd.to_datetime(["2023-01-01"]),
        })
        teams = pd.DataFrame({"Id": [10, 11], "CompetitionId": [1, 1],
                              "PrivateLeaderboardRank": [2, 0]})
        members = pd.DataFrame({"TeamId": [10, 10], "UserId": [1, 2],
                                "RequestDate": pd.to_datetime(["2023-01-01"] * 2)})
        users = pd.DataFrame({"Id": [1, 2], "PerformanceTier": [1, 2]})
        submissions = pd.DataFrame({
            "TeamId": [10, 10, 10, 99],
            "SubmissionDate": pd.to_datetime(["2023-01-01", "2023-01-08", "2023-01-02", "2023-01-01"]),
            "IsAfterDeadline": [False, False, True, False],
        })
        table = assemble(competitions, teams, members, users, chunks=[submissions])
        self.assertEqual(list(table.index), [10])
        self.assertEqual(table.loc[10, "team_size"], 2)
        self.assertEqual(table.loc[10, "n_subs_first7d"], 1)
        self.assertTrue(table.loc[10, "top10"])
        self.assertNotIn("max_tier", table.columns)

    def test_temporal_split_excludes_overlap_and_unfinished(self):
        competitions = pd.DataFrame({
            "Id": [1, 2, 3, 4], "HostSegmentTitle": ["Featured"] * 4,
            "EnabledDate": pd.to_datetime(["2023-11-01", "2023-12-01", "2024-01-01", "2024-04-01"]),
            "DeadlineDate": pd.to_datetime(["2023-12-01", "2024-02-01", "2024-03-01", "2024-06-01"]),
        })
        selected = competition_windows(competitions, pd.Timestamp("2024-01-01"), pd.Timestamp("2024-05-01"))
        self.assertEqual(dict(zip(selected.Id, selected.period, strict=True)), {1: "train", 3: "test"})

    def test_temporal_feature_excludes_unknown_flags_and_day_seven(self):
        teams = pd.DataFrame({"EnabledDate": pd.to_datetime(["2024-01-01"])}, index=[10])
        chunk = pd.DataFrame({"TeamId": [10, 10, 10],
                              "SubmissionDate": pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-08"]),
                              "IsAfterDeadline": [False, None, False]})
        self.assertEqual(early_activity([chunk, chunk], teams).to_dict(), {10: 2})

    def test_model_scores_include_constant_and_early_activity_baselines(self):
        frame = pd.DataFrame({"period": ["train"] * 8 + ["test"] * 4,
                              "top10": [False, True] * 6,
                              "submissions_7d": [1, 5] * 6})
        small_model = LGBMClassifier(n_estimators=2, min_child_samples=1, n_jobs=1, verbosity=-1)
        metrics = score(frame, booster=small_model).set_index("model")
        self.assertEqual(metrics.loc["constant", "roc_auc"], 0.5)
        self.assertEqual(metrics.loc["submission_count", "roc_auc"], 1)
        self.assertTrue(metrics.loc["lightgbm"].between(0, 1).all())

    def test_retention_uses_distinct_competitions_and_complete_followup(self):
        events = pd.DataFrame({
            "UserId": [1, 1, 1, 2, 2, 3], "CompetitionId": [1, 1, 2, 1, 2, 1],
            "RequestDate": pd.to_datetime(["2023-01-01", "2023-01-02", "2023-03-01",
                                           "2023-01-01", "2023-10-01", "2023-12-20"]),
        })
        result = retention(events, pd.Timestamp("2024-01-01"))
        self.assertEqual(tuple(result.loc[2023]), (2, 1, 0.5))

    def test_popularity_filters_invalid_dates_and_counts(self):
        frame = pd.DataFrame({"date": pd.to_datetime(["2024-01-01", "2023-12-25", "2024-01-11", None]),
                              "TotalViews": [10, -1, 99, 50], "TotalVotes": [2, 0, 0, 3]})
        result = popularity(frame, pd.Timestamp("2024-01-10"), "date")
        self.assertEqual(tuple(result.loc["0–29"]), (1, 10, 2))

    def test_competition_command_writes_readable_outputs(self):
        fixtures = Path(__file__).parent / "fixtures"
        with tempfile.TemporaryDirectory() as output:
            subprocess.run([sys.executable, "-m", "src.competition_report", "--data", str(fixtures),
                            "--out", output, "--snapshot", "2026-11-06"], check=True)
            self.assertEqual(pd.read_csv(Path(output) / "themes.csv")["count"].sum(), 4)
            self.assertGreater((Path(output) / "years.png").stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
