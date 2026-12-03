import unittest
from datetime import datetime, timedelta
from types import SimpleNamespace

from app.business.validators import TaskValidator
from app.business.services import build_analytics, task_to_export_row, EXPORT_COLUMNS

class TestBusinessLogic(unittest.TestCase):
    def test_task_validator_empty(self):
        data = {'title': '', 'subject': '', 'deadline': ''}
        errors = TaskValidator.validate_task_data(data)
        self.assertEqual(len(errors), 3)

    def test_task_validator_valid(self):
        data = {'title': 'Lab 1', 'subject': 'Math', 'deadline': '2026-12-31T23:59'}
        errors = TaskValidator.validate_task_data(data)
        self.assertEqual(len(errors), 0)


class TestAnalytics(unittest.TestCase):
    NOW = datetime(2026, 11, 10, 12, 0)

    def make(self, subject, status, priority, days):
        return SimpleNamespace(id=1, subject=subject, title='T', status=status, priority=priority,
                               deadline=self.NOW + timedelta(days=days), created_at=self.NOW)

    def test_empty(self):
        a = build_analytics([], now=self.NOW)
        self.assertEqual(a['by_status'], {'Pending': 0, 'Completed': 0})
        self.assertEqual(a['overdue'], 0)
        self.assertEqual(a['by_subject'], [])

    def test_counts(self):
        tasks = [
            self.make('Math', 'Completed', 'High', -3),
            self.make('Math', 'Pending', 'Low', -1),     # кешіккен
            self.make('Math', 'Pending', 'Medium', 3),   # 7 күн ішінде
            self.make('Web', 'Pending', 'Medium', 30),   # алыс
        ]
        a = build_analytics(tasks, now=self.NOW)
        self.assertEqual(a['by_status'], {'Pending': 3, 'Completed': 1})
        self.assertEqual(a['by_priority'], {'Low': 1, 'Medium': 2, 'High': 1})
        self.assertEqual(a['overdue'], 1)
        self.assertEqual(a['upcoming_7d'], 1)
        self.assertEqual(a['by_subject'][0], {'subject': 'Math', 'completed': 1, 'pending': 2})
        self.assertEqual(sum(r['count'] for r in a['timeline']), 4)

    def test_export_row_has_all_columns(self):
        row = task_to_export_row(self.make('Math', 'Pending', 'High', 1), 'user1')
        self.assertEqual(list(row.keys()), EXPORT_COLUMNS)
        self.assertEqual(row['priority_order'], 3)


if __name__ == '__main__':
    unittest.main()
