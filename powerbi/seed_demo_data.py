"""Power BI есебі мағыналы көрінуі үшін демо-тапсырмалар қосады.

Іске қосу (жоба папкасынан):
    python powerbi/seed_demo_data.py            # 30 демо-тапсырма қосады
    python powerbi/seed_demo_data.py --remove   # демо-тапсырмаларды өшіреді

Демо-жазбалар сипаттамасында [DEMO] белгісі бар, сондықтан өз тапсырмаларыңызға тимейді.
Алдымен қосымшаны бір рет іске қосып, тіркеліп алыңыз (users кестесінде пайдаланушы болуы керек).
"""
import random
import sqlite3
import sys
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / 'instance' / 'smartstudy.db'
MARK = '[DEMO]'

SUBJECTS = [
    'Жүйелік талдау және шешім қабылдау теориясы',
    'Веб-архитектура',
    'Деректер қорлары',
    'Алгоритмдер мен деректер құрылымы',
    'Ағылшын тілі',
]
KINDS = ['Зертханалық жұмыс', 'Үй тапсырмасы', 'Реферат', 'Презентация', 'Тест дайындығы']


def main():
    if not DB_PATH.exists():
        sys.exit(f'Дерекқор табылмады: {DB_PATH}\nАлдымен "python app.py" іске қосып, тіркеліңіз.')
    con = sqlite3.connect(DB_PATH)

    if '--remove' in sys.argv:
        n = con.execute('DELETE FROM tasks WHERE description LIKE ?', (f'{MARK}%',)).rowcount
        con.commit()
        print(f'{n} демо-тапсырма өшірілді.')
        return

    user = con.execute('SELECT id, username FROM users ORDER BY id LIMIT 1').fetchone()
    if not user:
        sys.exit('users кестесі бос. Алдымен қосымшада тіркеліңіз.')
    if con.execute('SELECT COUNT(*) FROM tasks WHERE description LIKE ?', (f'{MARK}%',)).fetchone()[0]:
        sys.exit('Демо-деректер бұрын қосылған. Қайта қосу үшін алдымен --remove орындаңыз.')

    rnd = random.Random(42)  # әр жолы бірдей нәтиже
    now = datetime.now().replace(second=0, microsecond=0)
    rows = []
    for i in range(1, 31):
        subject = rnd.choice(SUBJECTS)
        kind = rnd.choice(KINDS)
        priority = rnd.choices(['Low', 'Medium', 'High'], weights=[2, 4, 3])[0]
        offset_days = rnd.randint(-14, 21)                  # өткен және болашақ мерзімдер
        deadline = (now + timedelta(days=offset_days)).replace(hour=23, minute=59)
        created = now - timedelta(days=rnd.randint(15, 30), hours=rnd.randint(0, 23))
        # Мерзімі өткендердің көбі орындалған, бірнешеуі — кешіккен
        if offset_days < 0:
            status = 'Completed' if rnd.random() < 0.75 else 'Pending'
        else:
            status = 'Completed' if rnd.random() < 0.2 else 'Pending'
        rows.append((f'{kind} №{i}', subject, f'{MARK} Демо-тапсырма', priority, status,
                     deadline.strftime('%Y-%m-%d %H:%M:%S.000000'), user[0],
                     created.strftime('%Y-%m-%d %H:%M:%S.000000')))

    con.executemany(
        'INSERT INTO tasks (title, subject, description, priority, status, deadline, user_id, created_at) '
        'VALUES (?, ?, ?, ?, ?, ?, ?, ?)', rows)
    con.commit()
    print(f'{len(rows)} демо-тапсырма "{user[1]}" пайдаланушысына қосылды.')


if __name__ == '__main__':
    main()
