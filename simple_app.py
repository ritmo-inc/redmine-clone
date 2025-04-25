"""Simple Flask application for testing login"""
import os
from datetime import datetime
from flask import Flask, render_template, request, flash, redirect, url_for
from flask_login import LoginManager, UserMixin, login_user, current_user, logout_user

app = Flask(__name__)
app.config['SECRET_KEY'] = 'simple-test-key'
app.config['TEMPLATES_AUTO_RELOAD'] = True

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = None  # Disable automatic redirects

class User(UserMixin):
    def __init__(self, id, name, email):
        self.id = id
        self.name = name
        self.email = email
        self.is_admin = True
        self.is_active = True
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

@login_manager.user_loader
def load_user(user_id):
    if user_id == '1':
        return User(1, 'admin', 'admin@example.com')
    return None

@app.route('/')
def index():
    if current_user.is_authenticated:
        return f"You are logged in as {current_user.name}"
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Simple Login</title>
    </head>
    <body>
        <h1>Simple Login</h1>
        <p>Admin login: admin@example.com / admin123</p>
        <form method="POST" action="/login">
            <div>
                <label for="email">Email:</label>
                <input type="email" id="email" name="email" value="admin@example.com">
            </div>
            <div>
                <label for="password">Password:</label>
                <input type="password" id="password" name="password" value="admin123">
            </div>
            <div>
                <input type="checkbox" id="remember" name="remember">
                <label for="remember">Remember me</label>
            </div>
            <button type="submit">Login</button>
        </form>
    </body>
    </html>
    """

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '')
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))
        
        if email == 'admin@example.com' and password == 'admin123':
            user = User(1, 'admin', 'admin@example.com')
            login_user(user, remember=remember)
            flash('Login successful!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Login failed!', 'danger')
    
    return render_template('simple_login.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5001)
