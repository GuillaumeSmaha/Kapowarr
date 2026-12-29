import unittest
from typing import Any, List, Tuple
from unittest.mock import patch

from backend.implementations import file_matching


class FakeResult:
    def __init__(self, rows: List[Any]):
        self.rows = rows

    def fetchone(self):
        return self.rows[0] if self.rows else None

    def __iter__(self):
        return iter(self.rows)


class FakeCursor:
    def __init__(self, volume_folder: str = "/comics/Volume 1"):
        self.executed: List[Tuple[str, Any]] = []
        self.volume_folder = volume_folder

    def execute(self, sql: str, params: Any = ()):
        self.executed.append((sql, params))
        if "SELECT folder FROM volumes" in sql:
            return FakeResult([(self.volume_folder,)])
        return FakeResult([])

    def executemany(self, sql: str, params: Any):
        self.executed.append((sql, list(params)))
        return FakeResult([])

    def sqls(self) -> str:
        return " ".join(sql for sql, _ in self.executed)


class SetFileMatchingUnmatched(unittest.TestCase):
    def run_match(self, entry: dict) -> FakeCursor:
        cursor = FakeCursor()
        with patch.object(
            file_matching, 'get_db', return_value=cursor
        ), patch.object(
            file_matching.FilesDB, 'add_file', return_value=42
        ), patch.object(
            file_matching, 'scan_files'
        ), patch.object(
            file_matching, 'folder_is_inside_folder', return_value=True
        ):
            file_matching.set_file_matching(1, [entry])

        return cursor

    def test_unmatched_removes_links_and_stores_marker(self):
        cursor = self.run_match({
            "filepath": "/comics/Volume 1/issue.cbz",
            "issue_ids": [],
            "general_file": False,
            "forced_match": True,
            "unmatched": True
        })

        self.assertIn("INSERT INTO unmatched_files", cursor.sqls())
        self.assertIn("DELETE FROM issues_files", cursor.sqls())
        self.assertIn("DELETE FROM volume_files", cursor.sqls())

    def test_matching_removes_unmatched_marker(self):
        cursor = self.run_match({
            "filepath": "/comics/Volume 1/issue.cbz",
            "issue_ids": [3],
            "general_file": False,
            "forced_match": True,
            "unmatched": False
        })

        self.assertIn("DELETE FROM unmatched_files", cursor.sqls())
