from app import create_app
from app.task.model import Task
from app.user.model import User

app = create_app()
with app.app_context():
    task = Task.query.order_by(Task.id.desc()).first()
    print(f"Task ID: {task.id}, Title: {task.title}, User ID: {task.user_id}")
    
    user2 = User.query.filter_by(name="user2").first()
    if user2:
        print(f"User2 ID: {user2.id}, Name: {user2.name}")
    
    users = User.query.all()
    print("All users:")
    for user in users:
        print(f"  User ID: {user.id}, Name: {user.name}")
