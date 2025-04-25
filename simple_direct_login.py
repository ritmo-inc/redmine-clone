"""Simple direct login app with minimal dependencies"""
import os
import sqlite3
from datetime import datetime

from flask import Flask, flash, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-key-for-testing"

@app.route("/")
def index():
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))
        
        print(f"Login attempt: {email}, {password}, {remember}")
        
        try:
            db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "simple.db")
            print(f"Database path: {db_path}")
            print(f"Database exists: {os.path.exists(db_path)}")
            
            if not os.path.exists(db_path):
                return f"Database file does not exist at {db_path}"
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='user'")
            if not cursor.fetchone():
                return "User table does not exist in database"
            
            cursor.execute("SELECT id, name, email, password FROM user WHERE email = ?", (email,))
            user = cursor.fetchone()
            conn.close()
            
            if user:
                if email == "admin@example.com" and password == "admin123":
                    session["user_id"] = user[0]
                    session["user_name"] = user[1]
                    session["user_email"] = user[2]
                    flash("ログインしました。", "success")
                    return redirect(url_for("success"))
            
            flash("ログインに失敗しました。", "danger")
        except Exception as e:
            return f"Database error: {str(e)}"
    
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Simple Login</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body { font-family: Arial, sans-serif; margin: 0; padding: 20px; }
            .container { max-width: 400px; margin: 0 auto; }
            .form-group { margin-bottom: 15px; }
            label { display: block; margin-bottom: 5px; }
            input[type="email"], input[type="password"] { width: 100%; padding: 8px; box-sizing: border-box; }
            button { background: #0066cc; color: white; border: none; padding: 10px 15px; cursor: pointer; }
            .alert { padding: 10px; margin-bottom: 15px; border-radius: 4px; }
            .alert-danger { background-color: #f8d7da; color: #721c24; }
            .alert-success { background-color: #d4edda; color: #155724; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Simple Login</h1>
            
            <div class="alert alert-info">
                Admin login: admin@example.com / admin123
            </div>
            
            <form method="POST" action="/login">
                <div class="form-group">
                    <label for="email">Email:</label>
                    <input type="email" id="email" name="email" value="admin@example.com" required>
                </div>
                
                <div class="form-group">
                    <label for="password">Password:</label>
                    <input type="password" id="password" name="password" value="admin123" required>
                </div>
                
                <div class="form-group">
                    <label>
                        <input type="checkbox" name="remember"> Remember me
                    </label>
                </div>
                
                <button type="submit">Login</button>
            </form>
        </div>
    </body>
    </html>
    """

@app.route("/success")
def success():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return f"Login successful! User: {session.get('user_name')} ({session.get('user_email')})"

@app.route("/create-db")
def create_db():
    """Create a simple database with admin user"""
    try:
        db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "simple.db")
        
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            is_admin BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        cursor.execute("SELECT id FROM user WHERE email = ?", ("admin@example.com",))
        admin = cursor.fetchone()
        
        if not admin:
            cursor.execute(
                "INSERT INTO user (name, email, password, is_admin) VALUES (?, ?, ?, ?)",
                ("Admin User", "admin@example.com", "admin123", 1)
            )
            
            cursor.execute(
                "INSERT INTO user (name, email, password, is_admin) VALUES (?, ?, ?, ?)",
                ("Test User", "user1@example.com", "password", 0)
            )
        
        conn.commit()
        conn.close()
        
        os.chmod(db_path, 0o777)  # rwxrwxrwx
        
        return f"""
        <h1>Database Created</h1>
        <p>Database path: {db_path}</p>
        <p>Database exists: {os.path.exists(db_path)}</p>
        <p>Database permissions: {oct(os.stat(db_path).st_mode)[-3:]}</p>
        <p><a href="/check-db">Check Database</a></p>
        <p><a href="/login">Go to Login</a></p>
        """
    except Exception as e:
        return f"<h1>Database Error</h1><p>Error: {str(e)}</p><p>Error type: {type(e).__name__}</p>"

@app.route("/check-db")
def check_db():
    """Check database connection and users"""
    try:
        db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "simple.db")
        
        if not os.path.exists(db_path):
            return f"<h1>Database Error</h1><p>Database file does not exist at {db_path}</p>"
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        result = "<h1>Database Check</h1>"
        result += f"<p>Database path: {db_path}</p>"
        result += f"<p>Database exists: {os.path.exists(db_path)}</p>"
        result += f"<p>Database permissions: {oct(os.stat(db_path).st_mode)[-3:]}</p>"
        result += f"<p>Tables: {', '.join([t[0] for t in tables])}</p>"
        
        if any(t[0] == 'user' for t in tables):
            cursor.execute("SELECT id, name, email, is_admin FROM user")
            users = cursor.fetchall()
            
            result += f"<p>Found {len(users)} users:</p><ul>"
            for user in users:
                result += f"<li>ID: {user[0]}, Name: {user[1]}, Email: {user[2]}, Admin: {user[3]}</li>"
            result += "</ul>"
        else:
            result += "<p>No user table found</p>"
        
        conn.close()
        
        result += f"<p><a href='/create-db'>Create/Reset Database</a></p>"
        result += f"<p><a href='/login'>Go to Login</a></p>"
        
        return result
    except Exception as e:
        return f"<h1>Database Error</h1><p>Error: {str(e)}</p><p>Error type: {type(e).__name__}</p>"

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5002, debug=True)
