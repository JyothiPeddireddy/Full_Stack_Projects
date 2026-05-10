# Run this script separately to create an admin user
from app import app, db
from models import User
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt(app)

with app.app_context():
    # Check if admin exists
    admin = User.query.filter_by(is_admin=True).first()
    
    if not admin:
        admin_email = input("Enter admin email: ")
        admin_password = input("Enter admin password: ")
        
        hashed_password = bcrypt.generate_password_hash(admin_password).decode('utf-8')
        
        admin_user = User(
            email=admin_email,
            password=hashed_password,
            credits=999,
            is_admin=True,
            is_premium=True
        )
        
        db.session.add(admin_user)
        db.session.commit()
        
        print(f"\n✅ Admin user created successfully!")
        print(f"Email: {admin_email}")
        print(f"Password: {admin_password}")
        print("\n⚠️  Please save these credentials securely!")
    else:
        print(f"Admin user already exists: {admin.email}")
        print("\nTo create another admin, set is_admin=False for existing one first.")