from app import app
from models import db, User

with app.app_context():

    user = User.query.filter_by(
        email="jyothi@gmail.com"
    ).first()

    if user:
        user.is_premium = True

        db.session.commit()

        print("You are now premium!")

    else:
        print("User not found")