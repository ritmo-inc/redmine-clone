from app import create_app
from app.user.model import User

app = create_app()
with app.app_context():
    active_users = User.query.filter_by(is_active=True).all()
    print(f"Active users: {[u.name for u in active_users]}")
    print(f"Total users: {User.query.count()}")
