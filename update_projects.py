from app import create_app, db
from app.project.model import Project
from app.user.model import User

app = create_app()
with app.app_context():
    user = User.query.filter_by(role_id=1).first() or User.query.first()
    if user:
        projects = Project.query.filter_by(user_id=None).all()
        for project in projects:
            project.user_id = user.id
            print(
                f"Updating project {project.id}: {project.title} with user_id={user.id}"
            )
        db.session.commit()
        print(f"Updated {len(projects)} projects")
    else:
        print("No users found")
