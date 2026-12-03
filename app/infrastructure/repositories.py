from app.business.models import db, Task, User

class TaskRepository:
    @staticmethod
    def get_all_by_user(user_id, search_query=None, status_filter=None, sort_by=None):
        query = Task.query.filter_by(user_id=user_id)
        
        if search_query:
            query = query.filter(Task.title.ilike(f"%{search_query}%") | Task.subject.ilike(f"%{search_query}%"))
        
        if status_filter:
            query = query.filter_by(status=status_filter)
            
        if sort_by == 'deadline':
            query = query.order_by(Task.deadline.asc())
        elif sort_by == 'priority':
            query = query.order_by(Task.priority.desc())
        else:
            query = query.order_by(Task.created_at.desc())
            
        return query.all()

    @staticmethod
    def create_task(task_data):
        new_task = Task(**task_data)
        db.session.add(new_task)
        db.session.commit()
        return new_task

    @staticmethod
    def update_task(task_id, updated_data):
        task = Task.query.get(task_id)
        if task:
            for key, value in updated_data.items():
                setattr(task, key, value)
            db.session.commit()
        return task

    @staticmethod
    def delete_task(task_id):
        task = Task.query.get(task_id)
        if task:
            db.session.delete(task)
            db.session.commit()
            return True
        return False
