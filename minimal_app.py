"""Minimal Flask application for testing login"""
import os
from datetime import datetime
from flask import Flask, render_template, request, flash, redirect, url_for, session
from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)
app.config['SECRET_KEY'] = 'minimal-test-key'
app.config['TEMPLATES_AUTO_RELOAD'] = True
csrf = CSRFProtect(app)

class User:
    def __init__(self, id, name, email):
        self.id = id
        self.name = name
        self.email = email
        self.is_admin = True
        self.is_active = True

@app.route('/')
def index():
    if 'user_id' in session:
        user = User(session['user_id'], session['user_name'], session['user_email'])
        return f"You are logged in as {user.name}"
    return render_template("simple_login.html")

@app.route('/login', methods=['GET', 'POST'])
@app.route('/simple-login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '')
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))
        
        if email == 'admin@example.com' and password == 'admin123':
            session['user_id'] = 1
            session['user_name'] = 'admin'
            session['user_email'] = 'admin@example.com'
            flash('Login successful!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Login failed!', 'danger')
    
    return render_template("simple_login.html")

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('index'))

@app.route('/home')
def home():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return "Welcome to the home page!"

if __name__ == '__main__':
    app.run(debug=True, port=5002)
