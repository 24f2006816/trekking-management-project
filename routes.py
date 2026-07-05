import os
from flask import render_template, request, redirect, url_for, session, flash
from app_setup import app, db
from models import User, Trek, Booking
from datetime import datetime
from functools import wraps



def login_required(role=None):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash("Please log in to access this page.", "warning")
                return redirect(url_for('login'))
            user = User.query.get(session['user_id'])
            if not user or not user.is_active:
                session.clear()
                flash("Your account has been deactivated or is pending approval.", "danger")
                return redirect(url_for('login'))
            if role and session.get('role') != role:
                flash("Unauthorized access. You do not have permission to view that page.", "danger")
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
                if user.role == 'staff':
                    flash("Your staff account is pending administrator approval.", "warning")
                else:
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
        email = request.form.get('email', "").strip()
        contact = request.form.get('contact').strip()
        role = request.form.get('role', 'trekker').strip()
        if role not in ['trekker', 'staff']:
            role = 'trekker'
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash("Username is already taken. Please choose another one.", "warning")
            return redirect(url_for('register'))
        is_active = (role == 'trekker')
        new_user = User(
            username=username,
            password=password,
            name=name,
            role=role,
            contact=contact,
            email = email,
            is_active=is_active
        )
        db.session.add(new_user)
        db.session.commit()
        if role == 'staff':
            flash("Registration successful! Your staff account is pending admin approval.", "info")
        else:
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




@app.route('/admin/dashboard')
@login_required(role='admin')
def admin_dashboard():
    total_treks = Trek.query.count()
    total_trekkers = User.query.filter_by(role='trekker', is_active=True).count()
    total_staff = User.query.filter_by(role='staff', is_active=True).count()
    total_bookings = Booking.query.count()
    treks = Trek.query.all()
    trek_stats = []
    for t in treks:
        bookings_count = Booking.query.filter_by(trek_id=t.id, status='Booked').count()
        trek_stats.append({
            'name': t.name,
            'bookings': bookings_count,
            'slots': t.available_slots + bookings_count,
            'percent': int((bookings_count / (t.available_slots + bookings_count) * 100)) if (t.available_slots + bookings_count) > 0 else 0
        })
    trek_stats = sorted(trek_stats, key=lambda x: x['percent'], reverse=True)[:5]
    trek_query = request.args.get('trek_q', '').strip()
    user_query = request.args.get('user_q', '').strip()
    if trek_query:
        if trek_query.isdigit():
            admin_treks = Trek.query.filter((Trek.id == int(trek_query)) | (Trek.name.like(f"%{trek_query}%"))).all()
        else:
            admin_treks = Trek.query.filter(Trek.name.like(f"%{trek_query}%") | Trek.location.like(f"%{trek_query}%")).all()
    else:
        admin_treks = Trek.query.all()
    if user_query:
        if user_query.isdigit():
            admin_trekkers = User.query.filter(((User.id == int(user_query)) | (User.name.like(f"%{user_query}%"))) & (User.role == 'trekker')).all()
            admin_staff = User.query.filter(((User.id == int(user_query)) | (User.name.like(f"%{user_query}%"))) & (User.role == 'staff')).all()
        else:
            admin_trekkers = User.query.filter((User.name.like(f"%{user_query}%") | User.username.like(f"%{user_query}%")) & (User.role == 'trekker')).all()
            admin_staff = User.query.filter((User.name.like(f"%{user_query}%") | User.username.like(f"%{user_query}%")) & (User.role == 'staff')).all()
    else:
        admin_trekkers = User.query.filter_by(role='trekker').all()
        admin_staff = User.query.filter_by(role='staff').all()
    easy_count = Booking.query.join(Trek).filter(Trek.difficulty == 'Easy', Booking.status == 'Booked').count()
    moderate_count = Booking.query.join(Trek).filter(Trek.difficulty == 'Moderate', Booking.status == 'Booked').count()
    hard_count = Booking.query.join(Trek).filter(Trek.difficulty == 'Hard', Booking.status == 'Booked').count()
    difficulty_stats = {
        'Easy': easy_count,
        'Moderate': moderate_count,
        'Hard': hard_count
    }

    status_stats = {
        'Open': Trek.query.filter_by(status='Open').count(),
        'Closed': Trek.query.filter_by(status='Closed').count(),
        'Completed': Trek.query.filter_by(status='Completed').count(),
        'Approved': Trek.query.filter_by(status='Approved').count(),
        'Pending': Trek.query.filter_by(status='Pending').count()
    }

    booking_query = request.args.get('booking_q', '').strip()
    if booking_query:
        if booking_query.isdigit():
            all_bookings = Booking.query.join(Trek).join(User).filter(
                (Booking.id == int(booking_query)) | 
                (Trek.name.like(f"%{booking_query}%")) | 
                (User.name.like(f"%{booking_query}%"))
            ).order_by(Booking.id.desc()).all()
        else:
            all_bookings = Booking.query.join(Trek).join(User).filter(
                (Trek.name.like(f"%{booking_query}%")) | 
                (User.name.like(f"%{booking_query}%")) |
                (User.username.like(f"%{booking_query}%"))
            ).order_by(Booking.id.desc()).all()
    else:
        all_bookings = Booking.query.order_by(Booking.id.desc()).all()
    staff_members = User.query.filter_by(role='staff', is_active=True).all()
    active_tab = request.args.get('tab', 'treks').strip()
    return render_template(
        'admin_dashboard.html',
        total_treks=total_treks,
        total_trekkers=total_trekkers,
        total_staff=total_staff,
        total_bookings=total_bookings,
        trek_stats=trek_stats,
        difficulty_stats=difficulty_stats,
        status_stats=status_stats,
        admin_treks=admin_treks,
        admin_trekkers=admin_trekkers,
        admin_staff=admin_staff,
        all_bookings=all_bookings,
        staff_members=staff_members,
        trek_q=trek_query,
        user_q=user_query,
        booking_q=booking_query,
        active_tab=active_tab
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
    return redirect(url_for('admin_dashboard', tab='treks'))
    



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
        

    return render_template('edit_trek.html', trek=trek, staff_members=staff_members)



@app.route('/admin/trek/delete/<int:id>', methods=['POST'])
@login_required(role='admin')
def delete_trek(id):
    trek = Trek.query.get_or_404(id)
    Booking.query.filter_by(trek_id=trek.id).delete()
    db.session.delete(trek)
    db.session.commit()
    flash("Trek route deleted successfully.", "info")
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
    if user.role == 'staff' and user.is_active:
        status_str = "approved or activate"
    else:
        status_str = "activated" if user.is_active else "blacklisted or deactivate"
    flash(f"User {user.name} has been {status_str}.", "info")
    target_tab = 'staff' if user.role == 'staff' else 'users'
    return redirect(url_for('admin_dashboard', tab=target_tab))




@app.route('/staff/dashboard')
@login_required(role='staff')
def staff_dashboard():
    staff_id = session.get('user_id')
    assigned_treks = Trek.query.filter_by(assigned_staff_id=staff_id).all()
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

    if trek.assigned_staff_id != session.get('user_id'):
        flash("Unauthorized. You are not assigned to manage this trek.", "danger")
        return redirect(url_for('staff_dashboard'))
    slots = request.form.get('available_slots')
    status = request.form.get('status')
    if slots is not None:
        trek.available_slots = int(slots)
    if status is not None:
        if status in ['Open', 'Closed', 'Completed']:
            trek.status = status
    db.session.commit()
    flash(f"Trek '{trek.name}' updated successfully!", "success")
    return redirect(url_for('staff_dashboard'))



@app.route('/user/dashboard')
@login_required(role='trekker')
def user_dashboard():
    user_id = session.get('user_id')
    search_q = request.args.get('search_q', '').strip()
    difficulty = request.args.get('difficulty', '').strip()
    query = Trek.query.filter_by(status='Open')
    if search_q:
        query = query.filter(Trek.name.like(f"%{search_q}%") | Trek.location.like(f"%{search_q}%"))
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    available_treks = query.all()
    user_bookings = Booking.query.filter_by(user_id=user_id).order_by(Booking.id.desc()).all()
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
    if trek.status != 'Open':
        flash("This trek is not open for bookings.", "danger")
        return redirect(url_for('user_dashboard'))
    if trek.available_slots <= 0:
        flash("Sorry, this trek is fully booked!", "danger")
        return redirect(url_for('user_dashboard'))
    existing = Booking.query.filter_by(user_id=user_id, trek_id=id, status='Booked').first()
    if existing:
        flash("You have already booked this trek.", "warning")
        return redirect(url_for('user_dashboard'))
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
            trek.available_slots += 1
        db.session.commit()
        flash(f"Booking for '{booking.trek.name}' has been cancelled.", "info")
    else:
        flash("Booking cannot be cancelled.", "warning")
    return redirect(url_for('user_dashboard'))