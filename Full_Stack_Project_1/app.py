from flask import Flask, render_template, request, redirect, url_for, flash
from dotenv import load_dotenv
import os
import requests
import base64
from datetime import datetime, timedelta

from config import Config
from models import db, User, Image
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_bcrypt import Bcrypt

load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
bcrypt = Bcrypt(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = "Please login to access this page."

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Stability AI API Configuration
API_KEY = os.getenv("STABILITY_API_KEY")
API_URL = "https://api.stability.ai/v2beta/stable-image/generate/core"

def generate_image(prompt):
    """Generate image using Stability AI API"""
    if not API_KEY:
        # Return a placeholder image for demo if no API key
        return None, "API key not configured. Please add STABILITY_API_KEY to .env file"
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Accept": "image/*"
    }
    
    try:
        response = requests.post(
            API_URL,
            headers=headers,
            files={
                "prompt": (None, prompt),
                "output_format": (None, "png"),
            },
            timeout=60
        )
        
        if response.status_code == 200:
            return response.content, None
        else:
            return None, f"API Error: {response.status_code}"
    
    except Exception as e:
        return None, str(e)

# ==================== MAIN ROUTES ====================

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        
        if not email or not password:
            error = "Email and password are required."
        elif User.query.filter_by(email=email).first():
            error = "Email already registered."
        else:
            hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
            user = User(email=email, password=hashed_password, credits=5)
            db.session.add(user)
            db.session.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("login"))
    
    return render_template("register.html", error=error)

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        
        if not email or not password:
            error = "Please fill in all fields."
        else:
            user = User.query.filter_by(email=email).first()
            
            if user and bcrypt.check_password_hash(user.password, password):
                login_user(user)
                flash(f"Welcome back, {user.email}!", "success")
                
                if user.is_admin:
                    return redirect(url_for("admin"))
                else:
                    return redirect(url_for("dashboard"))
            else:
                error = "Invalid email or password."
    
    return render_template("login.html", error=error)

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    """Dedicated admin login page"""
    error = None
    
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        
        if not email or not password:
            error = "Please fill in all fields."
        else:
            user = User.query.filter_by(email=email).first()
            
            if user and bcrypt.check_password_hash(user.password, password) and user.is_admin:
                login_user(user)
                flash("Welcome to Admin Dashboard!", "success")
                return redirect(url_for("admin"))
            else:
                error = "Invalid admin credentials. Make sure you have admin privileges."
    
    return render_template("admin_login.html", error=error)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))

@app.route("/dashboard", methods=["GET", "POST"])
@login_required
def dashboard():
    image_url = None
    error = None
    
    if request.method == "POST":
        if current_user.credits <= 0 and not current_user.is_premium:
            error = "No credits left! Please upgrade to premium."
        else:
            prompt = request.form.get("prompt", "").strip()
            style = request.form.get("style", "realistic")
            
            if not prompt:
                error = "Please enter a prompt."
            else:
                final_prompt = f"{style} style, {prompt}"
                
                img_bytes, api_error = generate_image(final_prompt)
                
                if img_bytes:
                    image_url = "data:image/png;base64," + base64.b64encode(img_bytes).decode()
                    
                    new_image = Image(
                        prompt=final_prompt,
                        image_url=image_url,
                        user_id=current_user.id
                    )
                    db.session.add(new_image)
                    
                    if not current_user.is_admin and not current_user.is_premium:
                        current_user.credits -= 1
                    
                    db.session.commit()
                    flash("Image generated successfully!", "success")
                else:
                    error = api_error or "Failed to generate image."
    
    images = Image.query.filter_by(user_id=current_user.id).order_by(Image.id.desc()).all()
    
    return render_template(
        "dashboard.html",
        image_url=image_url,
        images=images,
        credits=current_user.credits,
        error=error,
        is_premium=current_user.is_premium
    )

@app.route("/topup")
@login_required
def topup():
    current_user.credits += 5
    db.session.commit()
    flash("5 credits added!", "success")
    return redirect(url_for("dashboard"))

@app.route("/pricing")
@login_required
def pricing():
    return render_template("pricing.html")

@app.route("/buy-premium")
@login_required
def buy_premium():
    if not current_user.is_premium:
        current_user.is_premium = True
        current_user.credits = 999
        db.session.commit()
        flash("🎉 You are now a Premium member!", "success")
    return redirect(url_for("dashboard"))

# ==================== ADMIN ROUTES ====================

@app.route("/admin")
@login_required
def admin():
    if not current_user.is_admin:
        flash("Access denied. Admin privileges required.", "error")
        return redirect(url_for("dashboard"))
    
    users = User.query.all()
    total_images = Image.query.count()
    total_credits = sum(u.credits for u in users)
    
    week_ago = datetime.utcnow() - timedelta(days=7)
    images_last_week = Image.query.filter(Image.created_at >= week_ago).count()
    new_users_last_week = User.query.filter(User.created_at >= week_ago).count()
    
    premium_users = len([u for u in users if u.is_premium])
    conversion_rate = round((premium_users / len(users)) * 100) if users else 0
    monthly_revenue = premium_users * 9.99
    
    return render_template(
        "admin.html",
        users=users,
        total_images=total_images,
        total_credits=total_credits,
        images_last_week=images_last_week,
        new_users_last_week=new_users_last_week,
        conversion_rate=conversion_rate,
        monthly_revenue=f"${monthly_revenue:,.2f}"
    )

@app.route("/admin/add/<int:user_id>")
@login_required
def add_credits(user_id):
    if not current_user.is_admin:
        flash("Access denied.", "error")
        return redirect(url_for("dashboard"))
    
    user = User.query.get_or_404(user_id)
    user.credits += 5
    db.session.commit()
    flash(f"Added 5 credits to {user.email}", "success")
    return redirect(url_for("admin"))

@app.route("/admin/remove/<int:user_id>")
@login_required
def remove_credits(user_id):
    if not current_user.is_admin:
        flash("Access denied.", "error")
        return redirect(url_for("dashboard"))
    
    user = User.query.get_or_404(user_id)
    if user.credits > 0:
        user.credits -= 1
        db.session.commit()
        flash(f"Removed 1 credit from {user.email}", "success")
    return redirect(url_for("admin"))

@app.route("/admin/make-premium/<int:user_id>")
@login_required
def make_premium(user_id):
    if not current_user.is_admin:
        flash("Access denied.", "error")
        return redirect(url_for("dashboard"))
    
    user = User.query.get_or_404(user_id)
    user.is_premium = True
    user.credits = 999
    db.session.commit()
    flash(f"{user.email} is now a Premium user!", "success")
    return redirect(url_for("admin"))

@app.route("/admin/remove-premium/<int:user_id>")
@login_required
def remove_premium(user_id):
    if not current_user.is_admin:
        flash("Access denied.", "error")
        return redirect(url_for("dashboard"))
    
    user = User.query.get_or_404(user_id)
    user.is_premium = False
    user.credits = 5
    db.session.commit()
    flash(f"Removed Premium status from {user.email}", "success")
    return redirect(url_for("admin"))

@app.route("/admin/delete/<int:user_id>")
@login_required
def delete_user(user_id):
    if not current_user.is_admin:
        flash("Access denied.", "error")
        return redirect(url_for("dashboard"))
    
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("You cannot delete yourself.", "error")
        return redirect(url_for("admin"))
    
    # Delete user's images
    Image.query.filter_by(user_id=user.id).delete()
    db.session.delete(user)
    db.session.commit()
    flash(f"Deleted user {user.email}", "success")
    return redirect(url_for("admin"))

@app.route("/admin/create", methods=["POST"])
@login_required
def create_admin():
    if not current_user.is_admin:
        flash("Access denied.", "error")
        return redirect(url_for("dashboard"))
    
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")
    
    if not email or not password:
        flash("Email and password required.", "error")
    elif User.query.filter_by(email=email).first():
        flash("User already exists.", "error")
    else:
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        new_admin = User(
            email=email,
            password=hashed_password,
            credits=999,
            is_admin=True,
            is_premium=True
        )
        db.session.add(new_admin)
        db.session.commit()
        flash(f"Admin user {email} created!", "success")
    
    return redirect(url_for("admin"))

# ==================== DATABASE SETUP ====================

with app.app_context():
    db.create_all()
    
    # Create default admin if absolutely none exists
    admin_exists = User.query.filter_by(is_admin=True).first()
    if not admin_exists:
        print("\n" + "="*50)
        print("🔧 Creating default admin user...")
        hashed_password = bcrypt.generate_password_hash("admin123").decode('utf-8')
        admin_user = User(
            email="superadmin@aisaas.com",
            password=hashed_password,
            credits=999,
            is_admin=True,
            is_premium=True
        )
        db.session.add(admin_user)
        db.session.commit()
        print("✅ Admin created: superadmin@aisaas.com / admin123")
        print("="*50)

if __name__ == "__main__":
    print("\n" + "="*50)
    print("🚀 AI Image SaaS Application")
    print("="*50)
    print("📍 Main App: http://localhost:5000")
    print("👑 Admin Login: http://localhost:5000/admin-login")
    print("📧 Use your existing admin: Joe7@gmail.com")
    print("🔑 Use your existing password")
    print("="*50)
    app.run(debug=True, port=5000)