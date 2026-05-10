from app import app, db
from models import User
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt(app)

with app.app_context():
    # Check all users
    all_users = User.query.all()
    print(f"\n📊 Total users in database: {len(all_users)}")
    
    for user in all_users:
        print(f"  - {user.email} | Admin: {user.is_admin} | Premium: {user.is_premium}")
    
    # Check for admin user
    admin = User.query.filter_by(is_admin=True).first()
    
    if admin:
        print(f"\n✅ Admin user found: {admin.email}")
    else:
        print("\n❌ No admin user found! Creating one...")
        
        # Create admin
        admin_email = "admin@aisaas.com"
        admin_password = "admin123"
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
        print(f"   Email: {admin_email}")
        print(f"   Password: {admin_password}")