import unittest
from typing import Any, List, Tuple
from unittest.mock import patch

from backend.base.custom_exceptions import InvalidKeyValue, KeyNotFound
from backend.implementations.volumes import Issue


class FakeCursor:
    def __init__(self):
        self.executed: List[Tuple[str, Any]] = []

    def execute(self, sql: str, params: Any):
        self.executed.append((sql, params))

    def changes(self):
        return {
            sql.split('SET ')[1].split(' ')[0]: params[0]
            for sql, params in self.executed
        }


class IssueUpdateValidation(unittest.TestCase):
    def setUp(self):
        self.cursor = FakeCursor()
        self.db_patch = patch(
            'backend.implementations.volumes.get_db',
            return_value=self.cursor
        )
        self.db_patch.start()

    def tearDown(self):
        self.db_patch.stop()

    def test_issue_number_recomputes_calculated_number(self):
        Issue(5, check_existence=False).update(
            {'issue_number': '4'}, from_public=True
        )
        changes = self.cursor.changes()
        self.assertEqual(changes['issue_number'], '4')
        self.assertEqual(changes['calculated_issue_number'], 4.0)

    def test_empty_title_becomes_none(self):
        Issue(5).update({'title': '   '}, from_public=True)
        self.assertIsNone(self.cursor.changes()['title'])

    def test_invalid_issue_number(self):
        with self.assertRaises(InvalidKeyValue):
            Issue(5).update({'issue_number': ''}, from_public=True)

    def test_invalid_date(self):
        with self.assertRaises(InvalidKeyValue):
            Issue(5).update({'date': '30-04-2014'}, from_public=True)

    def test_disallowed_key(self):
        with self.assertRaises(KeyNotFound):
            Issue(5).update({'comicvine_id': 1}, from_public=True)
