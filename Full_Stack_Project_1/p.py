from app import app
from models import db, User

with app.app_context():

    user = User.query.filter_by(email="Joe7@gmail.com").first()

    if user:
        user.is_admin = True
        db.session.commit()
        print("Admin updated successfully")
    else:
        print("User not found")