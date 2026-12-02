from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity, get_jwt
from flask_caching import Cache
from werkzeug.security import generate_password_hash, check_password_hash
import config
from models import db, User, Trek, Booking
from datetime import datetime
from sqlalchemy import or_

# Initializing Flask app
app = Flask(__name__)

# Loading configuration from config.py
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = config.SQLALCHEMY_DATABASE_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = config.SQLALCHEMY_TRACK_MODIFICATIONS
app.config['JWT_SECRET_KEY'] = config.JWT_SECRET_KEY
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = config.JWT_ACCESS_TOKEN_EXPIRES
app.config['DEBUG'] = config.DEBUG
app.config['CACHE_TYPE'] = config.CACHE_TYPE
app.config['CACHE_REDIS_URL'] = config.CACHE_REDIS_URL
app.config['CACHE_DEFAULT_TIMEOUT'] = config.CACHE_DEFAULT_TIMEOUT

# Initializing extensions
db.init_app(app)
CORS(app)
jwt = JWTManager(app)
cache = Cache(app)


# trek statuses
TREK_STATUSES = ['Pending', 'Approved', 'Open', 'Closed', 'Started', 'Completed']
BOOKING_STATUSES = ['Booked', 'Cancelled', 'Completed']

TREKS_CACHE_KEY = 'open_treks'  #cache key used by get_open_treks and cache.delete


# AUTH ROUTES

@app.route('/api/auth/register', methods=['POST'])
def register():
    #path for trekkers to register
    data = request.get_json()

    if not data or not data.get('name') or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Missing required fields'}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 409

    user = User(
        name=data['name'],
        email=data['email'],
        password=generate_password_hash(data['password']),
        contact=data.get('contact'),
        role='user'  #self registered users are always trekkers
    )
    db.session.add(user)
    db.session.commit()

    return jsonify({'message': 'Registered successfully', 'user_id': user.id}), 201


@app.route('/api/auth/login', methods=['POST'])
def login():
    #path for login
    data = request.get_json()

    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Missing email or password'}), 400

    user = User.query.filter_by(email=data['email']).first()

    if not user or not check_password_hash(user.password, data['password']):
        return jsonify({'error': 'Invalid email or password'}), 401

    if user.status == 'blacklisted':
        return jsonify({'error': 'This account has been blacklisted by the admin'}), 403

    #role goes in the token so later requests need no database lookup
    access_token = create_access_token(identity=str(user.id), additional_claims={'role': user.role})

    return jsonify({
        'message': 'Login successful',
        'access_token': access_token,
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'role': user.role
        }
    }), 200


@app.route('/api/auth/profile', methods=['GET'])
@jwt_required()
def get_profile():
    #path to view the logged in user's profile
    current_user_id = int(get_jwt_identity())
    user = User.query.get(current_user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    return jsonify({
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'contact': user.contact,
        'role': user.role,
        'status': user.status
    }), 200


@app.route('/api/auth/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    #path to update the logged in user's profile
    current_user_id = int(get_jwt_identity())
    user = User.query.get(current_user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    if data.get('name'):
        user.name = data['name']
    if data.get('contact'):
        user.contact = data['contact']
    if data.get('password'):
        user.password = generate_password_hash(data['password'])

    db.session.commit()
    return jsonify({'message': 'Profile updated successfully'}), 200


# ADMIN ROUTES

@app.route('/api/admin/dashboard', methods=['GET'])
@jwt_required()
def admin_dashboard():
    #path for admin dashboard counts
    if get_jwt().get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    return jsonify({
        'total_treks': Trek.query.count(),
        'total_users': User.query.filter_by(role='user').count(),
        'total_staff': User.query.filter_by(role='staff').count(),
        'total_bookings': Booking.query.count()
    }), 200


@app.route('/api/admin/treks', methods=['GET'])
@jwt_required()
def admin_list_treks():
    #path for admin to list treks, with search by name, location or ID
    if get_jwt().get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    search = request.args.get('q', '')
    query = Trek.query
    if search:
        like = f'%{search}%'
        try:
            search_id = int(search)
        except ValueError:
            search_id = 0   #ids start at 1 so 0 matches nothing
        query = query.filter(or_(Trek.name.like(like), Trek.location.like(like), Trek.id == search_id))
    treks = query.all()

    result = []
    for t in treks:
        result.append({
            'id': t.id,
            'name': t.name,
            'location': t.location,
            'difficulty': t.difficulty,
            'duration_days': t.duration_days,
            'available_slots': t.available_slots,
            'status': t.status,
            'start_date': t.start_date.isoformat(),
            'end_date': t.end_date.isoformat(),
            'assigned_staff_id': t.assigned_staff_id,
            'assigned_staff_name': t.assigned_staff.name if t.assigned_staff else None
        })
    return jsonify(result), 200


@app.route('/api/admin/treks', methods=['POST'])
@jwt_required()
def admin_create_trek():
    #path for admin to create a trek
    if get_jwt().get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json()
    required = ['name', 'location', 'difficulty', 'duration_days', 'available_slots', 'start_date', 'end_date']
    if not data or not all(data.get(f) for f in required):
        return jsonify({'error': 'Missing required fields'}), 400

    trek = Trek(
        name=data['name'],
        location=data['location'],
        difficulty=data['difficulty'],
        duration_days=data['duration_days'],
        available_slots=data['available_slots'],
        start_date=datetime.strptime(data['start_date'], '%Y-%m-%d'),
        end_date=datetime.strptime(data['end_date'], '%Y-%m-%d'),
        status='Pending'
    )
    db.session.add(trek)
    db.session.commit()

    cache.delete(TREKS_CACHE_KEY)  #clear the cached trek list

    return jsonify({'message': 'Trek created successfully', 'id': trek.id}), 201


@app.route('/api/admin/treks/<int:trek_id>', methods=['PUT'])
@jwt_required()
def admin_update_trek(trek_id):
    #path for admin to edit a trek
    if get_jwt().get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({'error': 'Trek not found'}), 404

    data = request.get_json()
    if 'status' in data and data['status'] not in TREK_STATUSES:
        return jsonify({'error': 'Invalid trek status'}), 400

    trek.name = data.get('name', trek.name)
    trek.location = data.get('location', trek.location)
    trek.difficulty = data.get('difficulty', trek.difficulty)
    trek.available_slots = data.get('available_slots', trek.available_slots)
    trek.status = data.get('status', trek.status)

    db.session.commit()
    cache.delete(TREKS_CACHE_KEY)

    return jsonify({'message': 'Trek updated successfully'}), 200


@app.route('/api/admin/treks/<int:trek_id>', methods=['DELETE'])
@jwt_required()
def admin_delete_trek(trek_id):
    #path for admin to delete a trek
    if get_jwt().get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({'error': 'Trek not found'}), 404

    db.session.delete(trek)
    db.session.commit()
    cache.delete(TREKS_CACHE_KEY)

    return jsonify({'message': 'Trek removed successfully'}), 200


@app.route('/api/admin/treks/<int:trek_id>/assign', methods=['POST'])
@jwt_required()
def admin_assign_staff(trek_id):
    #path for admin to assign a staff member to a trek
    if get_jwt().get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({'error': 'Trek not found'}), 404

    data = request.get_json()
    staff = User.query.filter_by(id=data.get('staff_id'), role='staff').first()
    if not staff:
        return jsonify({'error': 'Staff member not found'}), 404

    trek.assigned_staff_id = staff.id
    db.session.commit()

    return jsonify({'message': 'Staff assigned successfully'}), 200


@app.route('/api/admin/staff', methods=['GET'])
@jwt_required()
def admin_list_staff():
    #path for admin to list staff, with search by name, email or ID
    if get_jwt().get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    search = request.args.get('q', '')
    query = User.query.filter_by(role='staff')
    if search:
        like = f'%{search}%'
        try:
            search_id = int(search)
        except ValueError:
            search_id = 0   #ids start at 1 so 0 matches nothing
        query = query.filter(or_(User.name.like(like), User.email.like(like), User.id == search_id))

    staff = query.all()
    return jsonify([{'id': s.id, 'name': s.name, 'email': s.email, 'contact': s.contact, 'status': s.status} for s in staff]), 200


@app.route('/api/admin/staff', methods=['POST'])
@jwt_required()
def admin_create_staff():
    #path for admin to create a staff account
    if get_jwt().get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json()
    if not data or not data.get('name') or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Missing required fields'}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 409

    staff = User(
        name=data['name'],
        email=data['email'],
        password=generate_password_hash(data['password']),
        contact=data.get('contact'),
        role='staff'
    )
    db.session.add(staff)
    db.session.commit()

    return jsonify({'message': 'Staff account created successfully', 'id': staff.id}), 201


@app.route('/api/admin/users', methods=['GET'])
@jwt_required()
def admin_list_users():
    #path for admin to list users, with search by name, email or ID and a role filter
    if get_jwt().get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    search = request.args.get('q', '')
    role_filter = request.args.get('role', '')

    query = User.query.filter(User.role != 'admin')
    if role_filter:
        query = query.filter_by(role=role_filter)
    if search:
        like = f'%{search}%'
        try:
            search_id = int(search)
        except ValueError:
            search_id = 0   #ids start at 1 so 0 matches nothing
        query = query.filter(or_(User.name.like(like), User.email.like(like), User.id == search_id))

    users = query.all()
    return jsonify([{'id': u.id, 'name': u.name, 'email': u.email, 'role': u.role, 'status': u.status} for u in users]), 200


@app.route('/api/admin/users/<int:user_id>/blacklist', methods=['POST'])
@jwt_required()
def admin_toggle_blacklist(user_id):
    #path for admin to blacklist or reactivate a user
    if get_jwt().get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    user = User.query.get(user_id)
    if not user or user.role == 'admin':
        return jsonify({'error': 'User not found'}), 404

    user.status = 'blacklisted' if user.status == 'active' else 'active'
    db.session.commit()

    return jsonify({'message': 'User status updated', 'status': user.status}), 200


@app.route('/api/admin/bookings', methods=['GET'])
@jwt_required()
def admin_all_bookings():
    #path for admin to view all bookings
    if get_jwt().get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    bookings = Booking.query.all()
    return jsonify([{
        'id': b.id,
        'user_name': b.user.name,
        'trek_name': b.trek.name,
        'status': b.status,
        'payment_status': b.payment_status,
        'booking_date': b.booking_date.isoformat()
    } for b in bookings]), 200


@app.route('/api/admin/statistics', methods=['GET'])
@jwt_required()
def admin_statistics():
    #path for admin trekking statistics
    if get_jwt().get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    treks_by_status = {}
    for status in TREK_STATUSES:
        treks_by_status[status] = Trek.query.filter_by(status=status).count()

    bookings_by_status = {}
    for status in BOOKING_STATUSES:
        bookings_by_status[status] = Booking.query.filter_by(status=status).count()

    participants = []  #ids of different users with a non-cancelled booking
    trek_summary = []
    for t in Trek.query.all():
        count = 0
        for b in t.bookings:
            if b.status != 'Cancelled':
                count += 1
                if b.user_id not in participants:
                    participants.append(b.user_id)
        trek_summary.append({'name': t.name, 'bookings': count})

    ranked = sorted(trek_summary, key=lambda t: t['bookings'], reverse=True) #most booked first
    popular = []
    for r in ranked:
        if len(popular) < 5:
            popular.append(r)

    return jsonify({
        'treks_by_status': treks_by_status,
        'bookings_by_status': bookings_by_status,
        'participants': len(participants),
        'popular_treks': popular
    }), 200


# STAFF ROUTES

@app.route('/api/staff/treks', methods=['GET'])
@jwt_required()
def staff_my_treks():
    #path for staff to list the treks assigned to them
    if get_jwt().get('role') != 'staff':
        return jsonify({'error': 'Staff access required'}), 403

    current_user_id = int(get_jwt_identity())
    treks = Trek.query.filter_by(assigned_staff_id=current_user_id).all()

    result = []
    for t in treks:
        registered = Booking.query.filter_by(trek_id=t.id, status='Booked').count()
        result.append({
            'id': t.id, 'name': t.name, 'location': t.location, 'difficulty': t.difficulty,
            'duration_days': t.duration_days, 'available_slots': t.available_slots,
            'status': t.status, 'registered_count': registered
        })
    return jsonify(result), 200


@app.route('/api/staff/treks/<int:trek_id>', methods=['PUT'])
@jwt_required()
def staff_update_trek(trek_id):
    #path for staff to change slots or set an assigned trek Open or Closed
    if get_jwt().get('role') != 'staff':
        return jsonify({'error': 'Staff access required'}), 403

    current_user_id = int(get_jwt_identity())
    trek = Trek.query.get(trek_id)

    if not trek:
        return jsonify({'error': 'Trek not found'}), 404
    if trek.assigned_staff_id != current_user_id:
        return jsonify({'error': 'You can only manage treks assigned to you'}), 403

    data = request.get_json()
    #only Open or Closed here start and complete have their own routes
    if 'status' in data and data['status'] not in ['Open', 'Closed']:
        return jsonify({'error': 'Use Open or Closed here; start and complete have their own buttons'}), 400
    if trek.status in ['Started', 'Completed']:
        return jsonify({'error': 'A started or completed trek can no longer be changed here'}), 400

    if 'available_slots' in data:
        trek.available_slots = data['available_slots']
    if 'status' in data:
        trek.status = data['status']

    db.session.commit()
    cache.delete(TREKS_CACHE_KEY)

    return jsonify({'message': 'Trek updated successfully'}), 200


@app.route('/api/staff/treks/<int:trek_id>/participants', methods=['GET'])
@jwt_required()
def staff_trek_participants(trek_id):
    #path for staff to view who booked their trek
    if get_jwt().get('role') != 'staff':
        return jsonify({'error': 'Staff access required'}), 403

    current_user_id = int(get_jwt_identity())
    trek = Trek.query.get(trek_id)

    if not trek:
        return jsonify({'error': 'Trek not found'}), 404
    if trek.assigned_staff_id != current_user_id:
        return jsonify({'error': 'You can only view participants for treks assigned to you'}), 403

    bookings = Booking.query.filter_by(trek_id=trek_id, status='Booked').all()
    return jsonify([{'booking_id': b.id, 'user_name': b.user.name, 'user_email': b.user.email} for b in bookings]), 200


@app.route('/api/staff/treks/<int:trek_id>/start', methods=['POST'])
@jwt_required()
def staff_mark_started(trek_id):
    #path for staff to mark a trek as started
    if get_jwt().get('role') != 'staff':
        return jsonify({'error': 'Staff access required'}), 403

    current_user_id = int(get_jwt_identity())
    trek = Trek.query.get(trek_id)

    if not trek:
        return jsonify({'error': 'Trek not found'}), 404
    if trek.assigned_staff_id != current_user_id:
        return jsonify({'error': 'You can only manage treks assigned to you'}), 403
    if trek.status in ['Started', 'Completed']:
        return jsonify({'error': 'This trek has already started or finished'}), 400

    trek.status = 'Started'   #no longer Open so no new bookings can be made

    db.session.commit()
    cache.delete(TREKS_CACHE_KEY)

    return jsonify({'message': 'Trek marked as started'}), 200


@app.route('/api/staff/treks/<int:trek_id>/complete', methods=['POST'])
@jwt_required()
def staff_mark_complete(trek_id):
    #path for staff to mark a trek and its bookings as completed
    if get_jwt().get('role') != 'staff':
        return jsonify({'error': 'Staff access required'}), 403

    current_user_id = int(get_jwt_identity())
    trek = Trek.query.get(trek_id)

    if not trek:
        return jsonify({'error': 'Trek not found'}), 404
    if trek.assigned_staff_id != current_user_id:
        return jsonify({'error': 'You can only manage treks assigned to you'}), 403
    if trek.status == 'Completed':
        return jsonify({'error': 'This trek is already completed'}), 400

    trek.status = 'Completed'
    for b in Booking.query.filter_by(trek_id=trek_id, status='Booked').all():
        b.status = 'Completed'

    db.session.commit()
    cache.delete(TREKS_CACHE_KEY)

    return jsonify({'message': 'Trek marked as completed'}), 200


# TREKKER ROUTES

@cache.cached(timeout=config.CACHE_DEFAULT_TIMEOUT, key_prefix=TREKS_CACHE_KEY)
def get_open_treks():
    #helper that caches the list of Open treks under one shared key
    treks = Trek.query.filter_by(status='Open').all()
    return [{ 'id': t.id, 'name': t.name, 'location': t.location, 'difficulty': t.difficulty,
        'duration_days': t.duration_days, 'available_slots': t.available_slots } for t in treks]


@app.route('/api/user/treks', methods=['GET'])
@jwt_required()
def user_list_treks():
    #path for trekker to list Open treks with optional filters
    result = get_open_treks()
    difficulty = request.args.get('difficulty')
    location = request.args.get('location')
    max_duration = request.args.get('max_duration')

    if difficulty:
        result = [t for t in result if t['difficulty'] == difficulty]
    if location:
        result = [t for t in result if location in t['location']]
    if max_duration:
        result = [t for t in result if t['duration_days'] <= int(max_duration)]

    return jsonify(result), 200


@app.route('/api/user/treks/<int:trek_id>/book', methods=['POST'])
@jwt_required()
def user_book_trek(trek_id):
    #path for trekker to book a trek
    current_user_id = int(get_jwt_identity())
    trek = Trek.query.get(trek_id)

    if not trek:
        return jsonify({'error': 'Trek not found'}), 404
    if trek.status != 'Open':
        return jsonify({'error': 'This trek is not open for booking'}), 400
    if trek.available_slots <= 0:
        return jsonify({'error': 'No slots available - this trek is full'}), 400

    existing = Booking.query.filter_by(user_id=current_user_id, trek_id=trek_id, status='Booked').first()
    if existing:
        return jsonify({'error': 'You have already booked this trek'}), 409

    booking = Booking(user_id=current_user_id, trek_id=trek_id, status='Booked')
    trek.available_slots -= 1

    db.session.add(booking)
    db.session.commit()
    cache.delete(TREKS_CACHE_KEY)

    return jsonify({'message': 'Trek booked successfully', 'booking_id': booking.id}), 201


@app.route('/api/user/bookings', methods=['GET'])
@jwt_required()
def user_my_bookings():
    #path for trekker to view their own bookings
    current_user_id = int(get_jwt_identity())
    bookings = Booking.query.filter_by(user_id=current_user_id).all()

    return jsonify([{
        'id': b.id, 'trek_name': b.trek.name, 'trek_location': b.trek.location,
        'trek_status': b.trek.status,
        'trek_start_date': b.trek.start_date.isoformat(), 'trek_end_date': b.trek.end_date.isoformat(),
        'status': b.status,
        'payment_status': b.payment_status, 'booking_date': b.booking_date.isoformat() } for b in bookings]), 200


@app.route('/api/user/bookings/<int:booking_id>/cancel', methods=['POST'])
@jwt_required()
def user_cancel_booking(booking_id):
    #path for trekker to cancel their booking and give the slot back
    current_user_id = int(get_jwt_identity())
    booking = Booking.query.get(booking_id)

    if not booking:
        return jsonify({'error': 'Booking not found'}), 404
    if booking.user_id != current_user_id:
        return jsonify({'error': 'You can only cancel your own bookings'}), 403
    if booking.status != 'Booked':
        return jsonify({'error': 'Only an active booking can be cancelled'}), 400

    booking.status = 'Cancelled'
    booking.trek.available_slots += 1  #give the slot back

    db.session.commit()
    cache.delete(TREKS_CACHE_KEY)

    return jsonify({'message': 'Booking cancelled successfully'}), 200


@app.route('/api/user/export', methods=['POST'])
@jwt_required()
def user_export_history():
    #path for trekker to start the booking history CSV export
    current_user_id = int(get_jwt_identity())
    from tasks import export_booking_history
    export_booking_history.delay(current_user_id)
    return jsonify({'message': 'Your booking history is being generated and will be emailed to you shortly.'}), 200


# APP STARTUP

if __name__ == '__main__':
    with app.app_context():
        #create tables and seed the default admin
        db.create_all()
        if not User.query.filter_by(role='admin').first():
            admin = User(
                name='System Admin',
                email='admin@trekking.com',
                password=generate_password_hash('Admin@123'),
                role='admin'
            )
            db.session.add(admin)
            db.session.commit()

    app.run(debug=True, port=5000)