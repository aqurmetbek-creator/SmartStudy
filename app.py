import csv
import io

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, Response
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from config import Config
from app.business.models import db, User, Task
from app.infrastructure.database import init_db
from app.infrastructure.repositories import TaskRepository
from app.business.services import TaskService, EXPORT_COLUMNS
from app.business.validators import TaskValidator

app = Flask(__name__, 
            template_folder='app/presentation/templates',
            static_folder='app/presentation/static')
app.config.from_object(Config)

init_db(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Имя пользователя немесе құпия сөз қате!', 'error')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if User.query.filter_by(username=username).first():
            flash('Бұл пайдаланушы аты бос емес!', 'error')
            return redirect(url_for('register'))
            
        hashed_pw = generate_password_hash(password, method='scrypt')
        new_user = User(username=username, email=email, password_hash=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        flash('Сәтті тіркелдіңіз! Енді жүйеге кіріңіз.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    metrics = TaskService.calculate_user_metrics(current_user.id)
    tasks = TaskRepository.get_all_by_user(current_user.id)
    analytics = TaskService.get_analytics(current_user.id)
    return render_template('dashboard.html', metrics=metrics, tasks=tasks, analytics=analytics)

@app.route('/analytics')
@login_required
def analytics():
    data = TaskService.get_analytics(current_user.id)
    return render_template('analytics.html', analytics=data)

@app.route('/api/analytics')
@login_required
def api_analytics():
    return jsonify(TaskService.get_analytics(current_user.id))

@app.route('/export/tasks.csv')
@login_required
def export_tasks_csv():
    """Power BI-ға жүктеуге арналған CSV (UTF-8 BOM — қазақ әріптері дұрыс көрінеді)."""
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=EXPORT_COLUMNS)
    writer.writeheader()
    writer.writerows(TaskService.export_rows(current_user.id, current_user.username))
    return Response('\ufeff' + buffer.getvalue(), mimetype='text/csv',
                    headers={'Content-Disposition': 'attachment; filename=tasks.csv'})

@app.route('/tasks')
@login_required
def tasks():
    search = request.args.get('search')
    status = request.args.get('status')
    tasks_list = TaskRepository.get_all_by_user(current_user.id, search_query=search, status_filter=status)
    return render_template('tasks.html', tasks=tasks_list)

@app.route('/tasks/add', methods=['GET', 'POST'])
@login_required
def add_task():
    if request.method == 'POST':
        errors = TaskValidator.validate_task_data(request.form)
        if errors:
            for err in errors:
                flash(err, 'error')
            return render_template('task_form.html')
        try:
            TaskService.add_new_task(current_user.id, request.form)
            flash('Тапсырма сәтті қосылды!', 'success')
            return redirect(url_for('tasks'))
        except ValueError as e:
            flash(str(e), 'error')
    return render_template('task_form.html')

@app.route('/tasks/edit/<int:task_id>', methods=['GET', 'POST'])
@login_required
def edit_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.user_id != current_user.id:
        flash('Рұқсат етілмеген әрекет!', 'error')
        return redirect(url_for('tasks'))
        
    if request.method == 'POST':
        from datetime import datetime
        updated_data = {
            'subject': request.form.get('subject'),
            'title': request.form.get('title'),
            'description': request.form.get('description'),
            'priority': request.form.get('priority'),
            'status': request.form.get('status'),
            'deadline': datetime.strptime(request.form.get('deadline'), '%Y-%m-%dT%H:%M')
        }
        TaskRepository.update_task(task_id, updated_data)
        flash('Тапсырма жаңартылды!', 'success')
        return redirect(url_for('tasks'))
        
    return render_template('task_form.html', task=task)

@app.route('/tasks/delete/<int:task_id>')
@login_required
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.user_id == current_user.id:
        TaskRepository.delete_task(task_id)
        flash('Тапсырма өшірілді!', 'success')
    return redirect(url_for('tasks'))

@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html')

if __name__ == '__main__':
    app.run(debug=True)
