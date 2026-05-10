from app import app
from models import db, User
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt(app)

with app.app_context():
    print("\n" + "="*60)
    print("🔧 FIXING ADMIN ACCESS")
    print("="*60)
    
    # Make Joe7@gmail.com an admin
    admin_user = User.query.filter_by(email="Joe7@gmail.com").first()
    
    if admin_user:
        admin_user.is_admin = True
        admin_user.is_premium = True
        admin_user.credits = 999
        db.session.commit()
        print(f"\n✅ SUCCESS! {admin_user.email} is now an ADMIN!")
        print(f"   Email: {admin_user.email}")
        print(f"   Password: [your existing password]")
    else:
        print(f"\n❌ User Joe7@gmail.com not found!")
        print("   Creating a new admin user instead...")
        
        # Create new admin
        admin_email = "admin@aisaas.com"
        admin_password = "admin123"
        hashed_password = bcrypt.generate_password_hash(admin_password).decode('utf-8')
        
        new_admin = User(
            email=admin_email,
            password=hashed_password,
            credits=999,
            is_admin=True,
            is_premium=True
        )
        db.session.add(new_admin)
        db.session.commit()
        print(f"\n✅ New admin created!")
        print(f"   Email: {admin_email}")
        print(f"   Password: {admin_password}")
    
    # List all users
    print("\n📋 All users in database:")
    users = User.query.all()
    for user in users:
        admin_status = "👑 ADMIN" if user.is_admin else "👤 User"
        print(f"   {admin_status} - {user.email}")
    
    print("\n" + "="*60)
    print("📍 Admin Login: http://localhost:5000/admin-login")
    print("="*60)