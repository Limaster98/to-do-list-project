from flask import render_template, request, redirect, url_for, Blueprint, flash
from extensions import db
from flask_login import login_user, current_user, logout_user, login_required
from models import User
from werkzeug.security import generate_password_hash, check_password_hash

user_route = Blueprint('user', __name__, template_folder='templates')

@user_route.route("/login", methods=["POST","GET"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.home'))
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')

        if not username:
            flash('Nome de usuário inválido!', 'danger')
            return render_template('login.html')
        elif not password:
            flash('Senha inválida!', 'danger')
            return render_template('login.html')

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard.home'))
        else:
            flash('Senha ou usuário inválido!', 'danger')
            return render_template("login.html")
        
    return render_template("login.html")

@user_route.route("/register", methods=["POST","GET"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.home'))
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')

        if not username or ' ' in username:
            flash('Nome de usuário inválido!', 'danger')
            return render_template('register.html')
        elif not password or ' ' in password:
            flash('Senha inválida!', 'danger')
            return render_template('register.html')

        user = User.query.filter_by(username=username).first()

        if user:
            flash('Nome de usuário já existe!', 'danger')
            return render_template('register.html')

        new_user = User(username=username, password=generate_password_hash(password))
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for('dashboard.home'))

    return render_template("register.html")

@user_route.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home.home'))