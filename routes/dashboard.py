from flask import render_template, request, redirect, url_for, Blueprint, flash
from extensions import db
from flask_login import login_required, current_user
from models import Tasks

dashboard_routes = Blueprint('dashboard', __name__, template_folder='templates')

@dashboard_routes.route("/", methods=["POST","GET"])
@login_required
def home():
    todo_tasks, progress_tasks, complete_tasks= [], [], []
    all_tasks = current_user.tasks

    if all_tasks:
        for task in all_tasks:
            match task.status:
                case "todo":
                    todo_tasks.append(task)
                case "progress":
                    progress_tasks.append(task)
                case "complete":
                    complete_tasks.append(task)

    return render_template("dashboard.html", todo_tasks=todo_tasks, progress_tasks=progress_tasks, complete_tasks=complete_tasks, username=current_user.username)

@dashboard_routes.route("/task_add/type_<int:type_task>", methods=["POST","GET"])
@login_required
def add_task(type_task):
    if type_task < 0 or type_task > 2:
        return redirect(url_for('dashboard.home'))

    if request.method == 'POST':
        status_task = request.form.get('status')
        description_task = request.form.get('description','').strip()

        if status_task and description_task and status_task in ['todo', 'progress','complete']:
            task = Tasks(user_id=current_user.id, status=status_task, description=description_task)
            db.session.add(task)
            db.session.commit()
            return redirect(url_for('dashboard.home'))
        else:
            flash('Campo inválido !','danger')     

    return render_template("add_task.html", type_task=type_task)

@dashboard_routes.route("/task_edit/<int:task_id>", methods=["POST","GET"])
@login_required
def edit_task(task_id):
    task = db.session.query(Tasks).filter_by(id=task_id, user_id=current_user.id).first()
    if not task:
        return redirect(url_for('dashboard.home'))

    if request.method == 'POST':
        new_status_task = request.form.get('status')
        new_description_task = request.form.get('description','').strip()

        if new_status_task == task.status and new_description_task == task.description:
            flash('Dados não alterados','danger')
        elif new_status_task and new_description_task and new_status_task in ['todo', 'progress', 'complete']:
            task.status = new_status_task
            task.description = new_description_task
            db.session.commit()
            return redirect(url_for('dashboard.home'))
        else:
            flash('Campo inválido !','danger')

    return render_template("edit_task.html", task=task)

@dashboard_routes.route("/task_delete/<int:task_id>", methods=["POST"])
@login_required
def delete_task(task_id):
    task = db.session.query(Tasks).filter_by(id=task_id, user_id=current_user.id).first()
    if task:
        db.session.delete(task)
        db.session.commit()
    return redirect(url_for('dashboard.home'))

@dashboard_routes.route("/update_task/<int:task_id>/<int:new_type_task>", methods=["POST"])
@login_required
def update_task(task_id, new_type_task):
    task = db.session.query(Tasks).filter_by(id=task_id, user_id=current_user.id).first()
    if not task:
        return redirect(url_for('dashboard.home'))

    match new_type_task:
        case 0:
            new_status_task = "todo"
        case 1:
            new_status_task = "progress"
        case 2:
            new_status_task = "complete"
        case _:
            flash('Tipo de tarefa inválida','danger')
            return redirect(url_for('dashboard.home'))     

    task.status = new_status_task
    db.session.commit()
    return redirect(url_for('dashboard.home'))