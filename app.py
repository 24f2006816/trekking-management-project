import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = "trekking_management_super_secret_key"

# Database Configuration (SQLite)
# Saves database inside the instance folder automatically
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trekking.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ---------------------------------------------------------
# Database Models
# ---------------------------------------------------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(80), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin', 'staff', 'trekker'
    contact = db.Column(db.String(20), nullable=True)
    is_active = db.Column(db.Boolean, default=True)  # False means deactivated/blacklisted

class Trek(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)  # 'Easy', 'Moderate', 'Hard'
    duration = db.Column(db.Integer, nullable=False)  # in days
    available_slots = db.Column(db.Integer, nullable=False)
    assigned_staff_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    status = db.Column(db.String(20), default='Pending')  # 'Pending', 'Approved', 'Open', 'Closed', 'Completed'
    start_date = db.Column(db.String(20), nullable=False)
    end_date = db.Column(db.String(20), nullable=False)

    staff = db.relationship('User', foreign_keys=[assigned_staff_id], backref='assigned_treks')

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    trek_id = db.Column(db.Integer, db.ForeignKey('trek.id'), nullable=False)
    booking_date = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), default='Booked')  # 'Booked', 'Cancelled', 'Completed'

    user = db.relationship('User', backref='bookings')
    trek = db.relationship('Trek', backref='bookings')

# ---------------------------------------------------------
# Authentication Decorators
# ---------------------------------------------------------

def login_required(role=None):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash("Please log in to access this page.", "warning")
                return redirect(url_for('login'))
            
            # Check if user is still active (not blacklisted)
            user = User.query.get(session['user_id'])
            if not user or not user.is_active:
                session.clear()
                flash("Your account has been deactivated/blacklisted.", "danger")
                return redirect(url_for('login'))
            
            if role and session.get('role') != role:
                flash("Unauthorized access. You do not have permission to view that page.", "danger")
                # Redirect user to their respective dashboard
                current_role = session.get('role')
                if current_role == 'admin':
                    return redirect(url_for('admin_dashboard'))
                elif current_role == 'staff':
                    return redirect(url_for('staff_dashboard'))
                else:
                    return redirect(url_for('user_dashboard'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# ---------------------------------------------------------
# Core Authentication Routes
# ---------------------------------------------------------

@app.route('/')
def index():
    if 'user_id' in session:
        role = session.get('role')
        if role == 'admin':
            return redirect(url_for('admin_dashboard'))
        elif role == 'staff':
            return redirect(url_for('staff_dashboard'))
        else:
            return redirect(url_for('user_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username').strip()
        password = request.form.get('password').strip()
        
        user = User.query.filter_by(username=username).first()
        if user and user.password == password:
            if not user.is_active:
                flash("Your account has been deactivated. Please contact the administrator.", "danger")
                return redirect(url_for('login'))
            
            session['user_id'] = user.id
            session['role'] = user.role
            session['username'] = user.username
            session['name'] = user.name
            
            flash(f"Welcome back, {user.name}!", "success")
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user.role == 'staff':
                return redirect(url_for('staff_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash("Invalid username or password.", "danger")
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username').strip()
        password = request.form.get('password').strip()
        name = request.form.get('name').strip()
        contact = request.form.get('contact').strip()
        
        # Check if username already exists
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash("Username is already taken. Please choose another one.", "warning")
            return redirect(url_for('register'))
            
        new_user = User(
            username=username,
            password=password,
            name=name,
            role='trekker',
            contact=contact,
            is_active=True
        )
        db.session.add(new_user)
        db.session.commit()
        
        flash("Registration successful! You can now log in.", "success")
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

@app.route('/profile', methods=['GET', 'POST'])
@login_required(role='trekker')
def profile():
    user = User.query.get(session['user_id'])
    if request.method == 'POST':
        user.name = request.form.get('name').strip()
        user.contact = request.form.get('contact').strip()
        new_password = request.form.get('password').strip()
        if new_password:
            user.password = new_password
        
        db.session.commit()
        session['name'] = user.name
        flash("Profile updated successfully!", "success")
        return redirect(url_for('user_dashboard'))
        
    return render_template('profile.html', user=user)

# ---------------------------------------------------------
# Admin Routes
# ---------------------------------------------------------

@app.route('/admin/dashboard')
@login_required(role='admin')
def admin_dashboard():
    # Gather counts
    total_treks = Trek.query.count()
    total_users_staff = User.query.filter(User.role != 'admin').count()
    total_bookings = Booking.query.count()
    
    # Simple statistics for dashboard visual bars (booking stats)
    # Treks with bookings count
    treks = Trek.query.all()
    trek_stats = []
    for t in treks:
        bookings_count = Booking.query.filter_by(trek_id=t.id, status='Booked').count()
        trek_stats.append({
            'name': t.name,
            'bookings': bookings_count,
            'slots': t.available_slots + bookings_count, # total original slots estimation
            'percent': int((bookings_count / (t.available_slots + bookings_count) * 100)) if (t.available_slots + bookings_count) > 0 else 0
        })
    # Sort by booking percentage
    trek_stats = sorted(trek_stats, key=lambda x: x['percent'], reverse=True)[:5]
    
    # Handle search parameters
    trek_query = request.args.get('trek_q', '').strip()
    user_query = request.args.get('user_q', '').strip()
    
    # Filter treks based on query
    if trek_query:
        if trek_query.isdigit():
            admin_treks = Trek.query.filter((Trek.id == int(trek_query)) | (Trek.name.like(f"%{trek_query}%"))).all()
        else:
            admin_treks = Trek.query.filter(Trek.name.like(f"%{trek_query}%") | Trek.location.like(f"%{trek_query}%")).all()
    else:
        admin_treks = Trek.query.all()
        
    # Filter users and staff based on query
    if user_query:
        if user_query.isdigit():
            admin_users = User.query.filter((User.id == int(user_query)) | (User.name.like(f"%{user_query}%")) & (User.role != 'admin')).all()
        else:
            admin_users = User.query.filter((User.name.like(f"%{user_query}%") | User.username.like(f"%{user_query}%")) & (User.role != 'admin')).all()
    else:
        admin_users = User.query.filter(User.role != 'admin').all()
        
    all_bookings = Booking.query.order_by(Booking.id.desc()).all()
    staff_members = User.query.filter_by(role='staff', is_active=True).all()
    
    return render_template(
        'admin_dashboard.html',
        total_treks=total_treks,
        total_users_staff=total_users_staff,
        total_bookings=total_bookings,
        trek_stats=trek_stats,
        admin_treks=admin_treks,
        admin_users=admin_users,
        all_bookings=all_bookings,
        staff_members=staff_members,
        trek_q=trek_query,
        user_q=user_query
    )

@app.route('/admin/trek/add', methods=['POST'])
@login_required(role='admin')
def add_trek():
    name = request.form.get('name').strip()
    location = request.form.get('location').strip()
    difficulty = request.form.get('difficulty')
    duration = int(request.form.get('duration'))
    slots = int(request.form.get('available_slots'))
    staff_id = request.form.get('staff_id')
    status = request.form.get('status')
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')
    
    assigned_staff_id = int(staff_id) if staff_id else None
    
    new_trek = Trek(
        name=name,
        location=location,
        difficulty=difficulty,
        duration=duration,
        available_slots=slots,
        assigned_staff_id=assigned_staff_id,
        status=status,
        start_date=start_date,
        end_date=end_date
    )
    db.session.add(new_trek)
    db.session.commit()
    
    flash("New Trek route created successfully!", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/trek/edit/<int:id>', methods=['GET', 'POST'])
@login_required(role='admin')
def edit_trek(id):
    trek = Trek.query.get_or_404(id)
    staff_members = User.query.filter_by(role='staff', is_active=True).all()
    
    if request.method == 'POST':
        trek.name = request.form.get('name').strip()
        trek.location = request.form.get('location').strip()
        trek.difficulty = request.form.get('difficulty')
        trek.duration = int(request.form.get('duration'))
        trek.available_slots = int(request.form.get('available_slots'))
        staff_id = request.form.get('staff_id')
        trek.assigned_staff_id = int(staff_id) if staff_id else None
        trek.status = request.form.get('status')
        trek.start_date = request.form.get('start_date')
        trek.end_date = request.form.get('end_date')
        
        db.session.commit()
        flash("Trek route updated successfully!", "success")
        return redirect(url_for('admin_dashboard'))
        
    return render_template('edit_trek.html', trek=trek, staff_members=staff_members)

@app.route('/admin/trek/delete/<int:id>', methods=['POST'])
@login_required(role='admin')
def delete_trek(id):
    trek = Trek.query.get_or_404(id)
    # Delete associated bookings or cancel them first
    Booking.query.filter_by(trek_id=trek.id).delete()
    db.session.delete(trek)
    db.session.commit()
    flash("Trek route deleted successfully.", "info")
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/staff/add', methods=['POST'])
@login_required(role='admin')
def add_staff():
    username = request.form.get('username').strip()
    password = request.form.get('password').strip()
    name = request.form.get('name').strip()
    contact = request.form.get('contact').strip()
    
    # Check duplicate
    existing = User.query.filter_by(username=username).first()
    if existing:
        flash("Username already exists.", "warning")
        return redirect(url_for('admin_dashboard'))
        
    new_staff = User(
        username=username,
        password=password,
        name=name,
        role='staff',
        contact=contact,
        is_active=True
    )
    db.session.add(new_staff)
    db.session.commit()
    
    flash("New Trek Staff added successfully!", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/user/toggle_status/<int:id>', methods=['POST'])
@login_required(role='admin')
def toggle_user_status(id):
    user = User.query.get_or_404(id)
    if user.role == 'admin':
        flash("Cannot modify System Administrator status.", "danger")
        return redirect(url_for('admin_dashboard'))
        
    user.is_active = not user.is_active
    db.session.commit()
    
    status_str = "activated" if user.is_active else "blacklisted/deactivated"
    flash(f"User {user.name} has been {status_str}.", "info")
    return redirect(url_for('admin_dashboard'))

# ---------------------------------------------------------
# Trek Staff Routes
# ---------------------------------------------------------

@app.route('/staff/dashboard')
@login_required(role='staff')
def staff_dashboard():
    staff_id = session.get('user_id')
    assigned_treks = Trek.query.filter_by(assigned_staff_id=staff_id).all()
    
    # Get registrations count and details for each trek
    treks_with_participants = []
    for trek in assigned_treks:
        bookings = Booking.query.filter_by(trek_id=trek.id, status='Booked').all()
        treks_with_participants.append({
            'trek': trek,
            'bookings': bookings,
            'count': len(bookings)
        })
        
    return render_template(
        'staff_dashboard.html',
        treks_with_participants=treks_with_participants
    )

@app.route('/staff/trek/update/<int:id>', methods=['POST'])
@login_required(role='staff')
def update_trek_staff(id):
    trek = Trek.query.get_or_404(id)
    
    # Security check: Make sure this staff member is assigned to the trek
    if trek.assigned_staff_id != session.get('user_id'):
        flash("Unauthorized. You are not assigned to manage this trek.", "danger")
        return redirect(url_for('staff_dashboard'))
        
    slots = request.form.get('available_slots')
    status = request.form.get('status')
    
    if slots is not None:
        trek.available_slots = int(slots)
    if status is not None:
        trek.status = status
        
    db.session.commit()
    flash(f"Trek '{trek.name}' updated successfully!", "success")
    return redirect(url_for('staff_dashboard'))

# ---------------------------------------------------------
# User (Trekker) Routes
# ---------------------------------------------------------

@app.route('/user/dashboard')
@login_required(role='trekker')
def user_dashboard():
    user_id = session.get('user_id')
    
    # Search and filters
    search_q = request.args.get('search_q', '').strip()
    difficulty = request.args.get('difficulty', '').strip()
    
    # Start with open treks
    query = Trek.query.filter_by(status='Open')
    
    if search_q:
        query = query.filter(Trek.name.like(f"%{search_q}%") | Trek.location.like(f"%{search_q}%"))
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
        
    available_treks = query.all()
    
    # Get user booking history
    user_bookings = Booking.query.filter_by(user_id=user_id).order_by(Booking.id.desc()).all()
    
    # Map trek IDs user already booked to avoid double booking
    booked_trek_ids = [b.trek_id for b in user_bookings if b.status == 'Booked']
    
    return render_template(
        'user_dashboard.html',
        available_treks=available_treks,
        user_bookings=user_bookings,
        booked_trek_ids=booked_trek_ids,
        search_q=search_q,
        difficulty=difficulty
    )

@app.route('/user/book/<int:id>', methods=['POST'])
@login_required(role='trekker')
def book_trek(id):
    user_id = session.get('user_id')
    trek = Trek.query.get_or_404(id)
    
    # Core Validations
    if trek.status != 'Open':
        flash("This trek is not open for bookings.", "danger")
        return redirect(url_for('user_dashboard'))
        
    if trek.available_slots <= 0:
        flash("Sorry, this trek is fully booked!", "danger")
        return redirect(url_for('user_dashboard'))
        
    # Check duplicate booking
    existing = Booking.query.filter_by(user_id=user_id, trek_id=id, status='Booked').first()
    if existing:
        flash("You have already booked this trek.", "warning")
        return redirect(url_for('user_dashboard'))
        
    # Book trek programmatically
    trek.available_slots -= 1
    new_booking = Booking(
        user_id=user_id,
        trek_id=id,
        booking_date=datetime.now().strftime('%Y-%m-%d'),
        status='Booked'
    )
    db.session.add(new_booking)
    db.session.commit()
    
    flash(f"Successfully booked '{trek.name}'!", "success")
    return redirect(url_for('user_dashboard'))

@app.route('/user/booking/cancel/<int:id>', methods=['POST'])
@login_required(role='trekker')
def cancel_booking(id):
    user_id = session.get('user_id')
    booking = Booking.query.filter_by(id=id, user_id=user_id).first_or_404()
    
    if booking.status == 'Booked':
        booking.status = 'Cancelled'
        trek = Trek.query.get(booking.trek_id)
        if trek:
            trek.available_slots += 1 # refund slot
        db.session.commit()
        flash(f"Booking for '{booking.trek.name}' has been cancelled.", "info")
    else:
        flash("Booking cannot be cancelled.", "warning")
        
    return redirect(url_for('user_dashboard'))

# ---------------------------------------------------------
# Database Initialization & Seeding
# ---------------------------------------------------------

def seed_database():
    db.create_all()
    # Check if admin already exists
    admin_user = User.query.filter_by(username='admin').first()
    if not admin_user:
        # Create default Admin
        admin = User(
            username='admin',
            password='admin',
            name='System Administrator',
            role='admin',
            contact='9999999999',
            is_active=True
        )
        db.session.add(admin)
        
        # Create default Trek Staff
        staff1 = User(
            username='staff1',
            password='password123',
            name='Amit Sharma',
            role='staff',
            contact='9876543210',
            is_active=True
        )
        staff2 = User(
            username='staff2',
            password='password123',
            name='Priya Patel',
            role='staff',
            contact='9123456780',
            is_active=True
        )
        db.session.add(staff1)
        db.session.add(staff2)
        
        # Create default Trekker
        trekker = User(
            username='trekker',
            password='password123',
            name='Rohan Das',
            role='trekker',
            contact='8888888888',
            is_active=True
        )
        db.session.add(trekker)
        db.session.commit()  # commit users first so they have IDs
        
        # Create initial Treks
        trek1 = Trek(
            name='Hampta Pass Trek',
            location='Manali, Himachal Pradesh',
            difficulty='Moderate',
            duration=5,
            available_slots=14,  # seeded 15, booked 1
            assigned_staff_id=staff1.id,
            status='Open',
            start_date='2026-07-01',
            end_date='2026-07-05'
        )
        trek2 = Trek(
            name='Valley of Flowers',
            location='Chamoli, Uttarakhand',
            difficulty='Easy',
            duration=6,
            available_slots=20,
            assigned_staff_id=staff2.id,
            status='Open',
            start_date='2026-08-10',
            end_date='2026-08-16'
        )
        trek3 = Trek(
            name='Roopkund Trek',
            location='Garhwal, Uttarakhand',
            difficulty='Hard',
            duration=8,
            available_slots=10,
            assigned_staff_id=staff1.id,
            status='Approved',
            start_date='2026-09-05',
            end_date='2026-09-13'
        )
        trek4 = Trek(
            name='Kedarkantha Trek',
            location='Sankri, Uttarakhand',
            difficulty='Easy',
            duration=5,
            available_slots=0,
            assigned_staff_id=staff2.id,
            status='Closed',
            start_date='2026-12-20',
            end_date='2026-12-25'
        )
        db.session.add(trek1)
        db.session.add(trek2)
        db.session.add(trek3)
        db.session.add(trek4)
        db.session.commit()
        
        # Create one default Booking
        booking = Booking(
            user_id=trekker.id,
            trek_id=trek1.id,
            booking_date=datetime.now().strftime('%Y-%m-%d'),
            status='Booked'
        )
        db.session.add(booking)
        db.session.commit()
        
        print("Database initialized and pre-seeded successfully!")

if __name__ == '__main__':
    with app.app_context():
        seed_database()
    app.run(debug=True, port=5000)
