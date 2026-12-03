from collections import Counter, OrderedDict
from datetime import datetime, timedelta

from app.infrastructure.repositories import TaskRepository

# Power BI мен CSV экспортқа арналған бағандар (тәртібі маңызды)
EXPORT_COLUMNS = [
    'task_id', 'username', 'subject', 'title', 'priority', 'priority_order',
    'status', 'deadline', 'deadline_date', 'created_at', 'created_date',
]
PRIORITY_ORDER = {'Low': 1, 'Medium': 2, 'High': 3}


def build_analytics(tasks, now=None):
    """Тапсырмалар тізімінен диаграммаларға керекті статистиканы есептейді.

    Дерекқорға тәуелсіз таза функция, сондықтан оңай тестіленеді.
    """
    now = now or datetime.now()
    week_ahead = now + timedelta(days=7)

    by_status = Counter(t.status for t in tasks)
    by_priority = Counter(t.priority for t in tasks)

    subjects = OrderedDict()
    for t in tasks:
        row = subjects.setdefault(t.subject, {'subject': t.subject, 'completed': 0, 'pending': 0})
        if t.status == 'Completed':
            row['completed'] += 1
        else:
            row['pending'] += 1
    by_subject = sorted(subjects.values(),
                        key=lambda r: r['completed'] + r['pending'], reverse=True)

    timeline = Counter(t.deadline.strftime('%Y-%m-%d') for t in tasks)

    overdue = sum(1 for t in tasks if t.status != 'Completed' and t.deadline < now)
    upcoming = sum(1 for t in tasks
                   if t.status != 'Completed' and now <= t.deadline <= week_ahead)

    return {
        'by_status': {
            'Pending': by_status.get('Pending', 0),
            'Completed': by_status.get('Completed', 0),
        },
        'by_priority': {p: by_priority.get(p, 0) for p in ('Low', 'Medium', 'High')},
        'by_subject': by_subject,
        'timeline': [{'date': d, 'count': timeline[d]} for d in sorted(timeline)],
        'overdue': overdue,
        'upcoming_7d': upcoming,
    }


def task_to_export_row(task, username):
    """Бір тапсырманы Power BI-ға арналған CSV жолына айналдырады."""
    return {
        'task_id': task.id,
        'username': username,
        'subject': task.subject,
        'title': task.title,
        'priority': task.priority,
        'priority_order': PRIORITY_ORDER.get(task.priority, 2),
        'status': task.status,
        'deadline': task.deadline.strftime('%Y-%m-%d %H:%M:%S'),
        'deadline_date': task.deadline.strftime('%Y-%m-%d'),
        'created_at': task.created_at.strftime('%Y-%m-%d %H:%M:%S') if task.created_at else '',
        'created_date': task.created_at.strftime('%Y-%m-%d') if task.created_at else '',
    }


class TaskService:
    @staticmethod
    def add_new_task(user_id, form_data):
        deadline = datetime.strptime(form_data['deadline'], '%Y-%m-%dT%H:%M')
        if deadline < datetime.now():
            raise ValueError("Тапсырманың мерзімі өткен уақыт болуы мүмкін емес!")

        task_payload = {
            'user_id': user_id,
            'title': form_data['title'].strip(),
            'subject': form_data['subject'].strip(),
            'description': form_data.get('description', ''),
            'priority': form_data.get('priority', 'Medium'),
            'status': 'Pending',
            'deadline': deadline
        }
        return TaskRepository.create_task(task_payload)

    @staticmethod
    def calculate_user_metrics(user_id):
        tasks = TaskRepository.get_all_by_user(user_id)
        total = len(tasks)
        completed = sum(1 for t in tasks if t.status == 'Completed')
        pending = sum(1 for t in tasks if t.status == 'Pending')
        completion_rate = round((completed / total * 100), 1) if total > 0 else 0

        return {
            'total': total,
            'completed': completed,
            'pending': pending,
            'completion_rate': completion_rate
        }

    @staticmethod
    def get_analytics(user_id):
        return build_analytics(TaskRepository.get_all_by_user(user_id))

    @staticmethod
    def export_rows(user_id, username):
        tasks = TaskRepository.get_all_by_user(user_id, sort_by='deadline')
        return [task_to_export_row(t, username) for t in tasks]
