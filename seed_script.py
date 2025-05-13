from app import create_app
from app.seed import seed_test_data

app = create_app()
with app.app_context():
    seed_test_data()
    print("Seed data created successfully!")
