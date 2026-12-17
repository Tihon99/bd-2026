import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from src.validate_snapshot import audit, valid


class AuditTests(unittest.TestCase):
    def check_ids(self, local, source):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            ref = root / "source"
            ref.mkdir()
            for folder, ids in ((root, local), (ref, source)):
                (folder / "x.csv").write_text("Id,name\n" + "".join(f"{i},x\n" for i in ids))
            return valid(audit(root, ref, ["x"]))

    def test_equal_ids_in_different_order(self):
        self.assertTrue(self.check_ids([2,1], [1,2]))

    def test_replaced_id_same_count(self):
        self.assertFalse(self.check_ids([1,3], [1,2]))

    def test_duplicates(self):
        self.assertFalse(self.check_ids([1,1], [1,2]))

    def test_missing(self):
        self.assertFalse(self.check_ids(["",2], [1,2]))
