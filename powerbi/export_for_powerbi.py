"""SQLite дерекқорынан Power BI үшін CSV файл жасайды.

Іске қосу (жоба папкасынан):
    python powerbi/export_for_powerbi.py

Нәтиже: powerbi/data/tasks.csv  (UTF-8 BOM, қазақ әріптері дұрыс көрінеді).
Құпия сөз хештері мен email экспортталмайды.
Power BI-да деректер өзгергенде осы скриптті қайта іске қосып, Power BI-да "Refresh" басыңыз.
"""
import csv
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / 'instance' / 'smartstudy.db'
OUT_PATH = Path(__file__).resolve().parent / 'data' / 'tasks.csv'

# Қосымшадағы /export/tasks.csv бағандарымен бірдей (app/business/services.py → EXPORT_COLUMNS)
COLUMNS = ['task_id', 'username', 'subject', 'title', 'priority', 'priority_order',
           'status', 'deadline', 'deadline_date', 'created_at', 'created_date']
PRIORITY_ORDER = {'Low': 1, 'Medium': 2, 'High': 3}


def parse(value):
    return datetime.strptime(value.split('.')[0], '%Y-%m-%d %H:%M:%S') if value else None


def main():
    if not DB_PATH.exists():
        sys.exit(f'Дерекқор табылмады: {DB_PATH}')
    con = sqlite3.connect(DB_PATH)
    query = ('SELECT t.id, u.username, t.subject, t.title, t.priority, t.status, t.deadline, t.created_at '
             'FROM tasks t JOIN users u ON u.id = t.user_id ORDER BY t.deadline')
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with open(OUT_PATH, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for tid, username, subject, title, priority, status, deadline, created in con.execute(query):
            d, c = parse(deadline), parse(created)
            writer.writerow({
                'task_id': tid, 'username': username, 'subject': subject, 'title': title,
                'priority': priority, 'priority_order': PRIORITY_ORDER.get(priority, 2),
                'status': status,
                'deadline': d.strftime('%Y-%m-%d %H:%M:%S'), 'deadline_date': d.strftime('%Y-%m-%d'),
                'created_at': c.strftime('%Y-%m-%d %H:%M:%S') if c else '',
                'created_date': c.strftime('%Y-%m-%d') if c else '',
            })
            count += 1
    print(f'{count} жол жазылды -> {OUT_PATH}')


if __name__ == '__main__':
    main()
