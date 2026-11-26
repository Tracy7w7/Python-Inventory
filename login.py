from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash
from models import User
import sqlite3
import os  # ← Debe ir arriba, no dentro de una función
from config import DB_PATH

login_bp = Blueprint('login_bp', __name__)

@login_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.get_by_username(username)
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('index'))  # Asegúrate de que app.py tenga esta ruta
        flash("Usuario o contraseña incorrectos")
        return redirect(url_for('login_bp.login'))
    return render_template('login.html')


@login_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if not username or not password:
            flash("Datos incompletos")
            return redirect(url_for('login_bp.register'))

        password_hash = generate_password_hash(password)

        # ✅ Imprimir ruta real de la base de datos
        print("📂 Ruta real usada para la base de datos:", os.path.abspath(DB_PATH))

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        try:
            cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, password_hash))
            conn.commit()
            flash("Usuario creado exitosamente. Ya puedes iniciar sesión.")
            return redirect(url_for('login_bp.login'))
        except sqlite3.IntegrityError:
            flash("El nombre de usuario ya existe")
            return redirect(url_for('login_bp.register'))
        finally:
            conn.close()

    return render_template('register.html')


@login_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login_bp.login'))
