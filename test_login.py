"""Minimal test app for login functionality"""
from flask import Flask, render_template, request, session, redirect, url_for, flash
from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)
app.config['SECRET_KEY'] = 'test-key'
app.config['TEMPLATES_AUTO_RELOAD'] = True
csrf = CSRFProtect(app)

@app.route('/')
def index():
    if 'user_id' in session:
        return f"You are logged in as {session['user_name']}"
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '')
        password = request.form.get('password', '')
        
        if email == 'admin@example.com' and password == 'admin123':
            session['user_id'] = 1
            session['user_name'] = 'Admin'
            session['user_email'] = 'admin@example.com'
            flash('Login successful!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Login failed!', 'danger')
    
    return render_template('app/templates/simple_login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True, port=5001)
