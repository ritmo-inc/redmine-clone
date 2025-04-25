"""Minimal Flask app to test database connection"""
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

base_dir = os.path.abspath(os.path.dirname(__file__))
instance_dir = os.path.join(base_dir, "instance")
db_path = os.path.join(instance_dir, "site.db")

print(f"Database path: {db_path}")
print(f"Database exists: {os.path.exists(db_path)}")
print(f"Database permissions: {oct(os.stat(db_path).st_mode)[-3:]}")
print(f"Directory permissions: {oct(os.stat(instance_dir).st_mode)[-3:]}")

app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class Test(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)

@app.route('/')
def index():
    try:
        with app.app_context():
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            print(f"Tables in database: {tables}")
            
            if 'test' in tables:
                columns = [c['name'] for c in inspector.get_columns('test')]
                print(f"Columns in test table: {columns}")
                
                if 'name' not in columns:
                    print("Dropping test table with incorrect schema")
                    from sqlalchemy import text
                    db.session.execute(text("DROP TABLE test"))
                    db.session.commit()
            
            db.create_all()
        
        with app.app_context():
            test = Test(name="test")
            db.session.add(test)
            db.session.commit()
        
        with app.app_context():
            tests = Test.query.all()
            return f"Database connection successful! Records: {len(tests)}"
    except Exception as e:
        return f"Database connection error: {str(e)}"

if __name__ == "__main__":
    app.run(debug=True, port=5001)
