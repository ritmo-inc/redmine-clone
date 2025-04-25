"""Simple login test with inline HTML template"""
import os
import sqlite3
from flask import Flask, flash, redirect, request, session, url_for

app = Flask(__name__)
app.secret_key = "test-secret-key"

base_dir = os.path.abspath(os.path.dirname(__file__))
instance_dir = os.path.join(base_dir, "instance")
db_path = os.path.join(instance_dir, "site.db")

print(f"Database path: {db_path}")
print(f"Database exists: {os.path.exists(db_path)}")

if os.path.exists(db_path):
    print(f"Database permissions: {oct(os.stat(db_path).st_mode)[-3:]}")

@app.route("/")
def index():
    if "user_id" in session:
        return f"Logged in as {session.get('user_name')} (ID: {session.get('user_id')})"
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    error_message = ""
    success_message = ""
    
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        
        print(f"Login attempt: {email}, {bool(password)}")
        
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT id, name, email, password FROM user WHERE email = ?", (email,))
            user = cursor.fetchone()
            
            if user:
                user_id, name, user_email, hashed_password = user
                
                session["user_id"] = user_id
                session["user_name"] = name
                session["user_email"] = user_email
                
                cursor.execute("UPDATE user SET last_login = CURRENT_TIMESTAMP WHERE id = ?", (user_id,))
                conn.commit()
                
                success_message = "ログインしました。"
                return redirect(url_for("index"))
            
            error_message = "ログインに失敗しました。メールアドレスまたはパスワードが正しくありません。"
            
        except Exception as e:
            print(f"Login error: {e}")
            print(f"Error type: {type(e).__name__}")
            error_message = f"ログイン処理中にエラーが発生しました: {e}"
        finally:
            if 'conn' in locals():
                conn.close()
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Simple Login Test</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; }}
            .container {{ max-width: 500px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 5px; }}
            .form-group {{ margin-bottom: 15px; }}
            label {{ display: block; margin-bottom: 5px; }}
            input[type="email"], input[type="password"] {{ width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; }}
            button {{ background-color: #0275d8; color: white; padding: 10px 15px; border: none; border-radius: 4px; cursor: pointer; }}
            .alert-info {{ background-color: #d9edf7; padding: 15px; margin-bottom: 20px; border: 1px solid #bce8f1; border-radius: 4px; color: #31708f; }}
            .alert-danger {{ background-color: #f2dede; padding: 15px; margin-bottom: 20px; border: 1px solid #ebccd1; border-radius: 4px; color: #a94442; }}
            .alert-success {{ background-color: #dff0d8; padding: 15px; margin-bottom: 20px; border: 1px solid #d6e9c6; border-radius: 4px; color: #3c763d; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>ログイン</h1>
            
            {f'<div class="alert-danger">{error_message}</div>' if error_message else ''}
            {f'<div class="alert-success">{success_message}</div>' if success_message else ''}
            
            <div class="alert-info">
                管理者ログイン: admin@example.com / admin123
            </div>
            
            <form method="POST" action="/login">
                <div class="form-group">
                    <label for="email">メールアドレス</label>
                    <input type="email" id="email" name="email" value="admin@example.com" required>
                </div>
                
                <div class="form-group">
                    <label for="password">パスワード</label>
                    <input type="password" id="password" name="password" value="admin123" required>
                </div>
                
                <div class="form-group">
                    <label>
                        <input type="checkbox" name="remember"> ログインを記憶する
                    </label>
                </div>
                
                <button type="submit">ログイン</button>
            </form>
        </div>
    </body>
    </html>
    """
    
    return html

if __name__ == "__main__":
    app.run(debug=True, port=5001)
