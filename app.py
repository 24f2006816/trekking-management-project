from app_setup import app, db
from models import User
import routes  # registers the routes on the app

def seed_database():
    db.create_all()
    admin_user = User.query.filter_by(username='admin').first()
    if not admin_user:
        admin = User(
            username='admin',
            password='admin',
            name='System Administrator',
            role='admin',
            contact='9999999999',
            is_active=True
        )
        db.session.add(admin)
        db.session.commit()
        print("Database initialized and admin user pre-seeded successfully!")

if __name__ == '__main__':
    with app.app_context():
        seed_database()
    app.run(debug=True, port=5000)
