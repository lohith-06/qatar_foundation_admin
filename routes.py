import re
from flask import Blueprint, jsonify, request, current_app, render_template
from flask_login import login_user, logout_user, login_required, current_user
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, Admin, Opportunity

bp = Blueprint('main', __name__)
EMAIL_RE = re.compile(r'^[^\s@]+@[^\s@]+\.[^\s@]+$')


def wants_json():
    return request.is_json or request.path.startswith('/api/')


def json_error(message, status=400):
    return jsonify({'status': 'error', 'message': message}), status


def get_payload():
    return request.get_json(silent=True) or request.form.to_dict()


def pick(data, *keys, default=None):
    for key in keys:
        if key in data and data.get(key) not in (None, ''):
            return data.get(key)
    return default


def validate_opportunity_payload(data):
    name = pick(data, 'name', 'title', 'opportunity_name')
    duration = pick(data, 'duration')
    start_date = pick(data, 'start_date', 'startDate')
    description = pick(data, 'description')
    skills = pick(data, 'skills')
    category = pick(data, 'category')
    future_opportunities = pick(data, 'future_opportunities', 'futureOpportunities', default='')
    max_applicants = pick(data, 'max_applicants', 'maxApplicants')

    required = {
        'name': name,
        'duration': duration,
        'start_date': start_date,
        'description': description,
        'skills': skills,
        'category': category,
        'max_applicants': max_applicants,
    }
    for field, value in required.items():
        if value in (None, ''):
            return None, f'{field} is required'

    if category not in current_app.config['OPPORTUNITY_CATEGORIES']:
        return None, f"category must be one of: {', '.join(current_app.config['OPPORTUNITY_CATEGORIES'])}"

    try:
        max_applicants = int(max_applicants)
        if max_applicants <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return None, 'max_applicants must be a positive integer'

    normalized = {
        'name': str(name).strip(),
        'duration': str(duration).strip(),
        'start_date': str(start_date).strip(),
        'description': str(description).strip(),
        'skills': str(skills).strip(),
        'category': str(category).strip(),
        'future_opportunities': str(future_opportunities).strip(),
        'max_applicants': max_applicants,
    }
    return normalized, None


@bp.route('/')
def home():
    return render_template('index.html')


@bp.route('/login', methods=['GET'])
def login_page():
    return render_template('login.html')


@bp.route('/dashboard', methods=['GET'])
@login_required
def dashboard_page():
    return render_template('dashboard.html')


@bp.route('/api/signup', methods=['POST'])
@bp.route('/signup', methods=['POST'])
def signup():
    data = get_payload()
    full_name = pick(data, 'full_name', 'name', 'fullName')
    email = pick(data, 'email')
    password = pick(data, 'password')
    confirm_password = pick(data, 'confirm_password', 'confirmPassword')

    if not all([full_name, email, password, confirm_password]):
        return json_error('All fields are required')
    if not EMAIL_RE.match(email):
        return json_error('Please enter a valid email address')
    if len(password) < 8:
        return json_error('Password must be at least 8 characters long')
    if password != confirm_password:
        return json_error('Passwords do not match')
    if Admin.query.filter_by(email=email.lower().strip()).first():
        return json_error('Email is already registered', 409)

    admin = Admin(
        full_name=full_name.strip(),
        email=email.lower().strip(),
        password_hash=generate_password_hash(password)
    )
    db.session.add(admin)
    db.session.commit()

    return jsonify({
        'status': 'success',
        'message': 'Account created successfully',
        'admin': {
            'id': admin.id,
            'full_name': admin.full_name,
            'email': admin.email,
        }
    }), 201


@bp.route('/api/login', methods=['POST'])
@bp.route('/login', methods=['POST'])
def login():
    data = get_payload()
    email = pick(data, 'email')
    password = pick(data, 'password')
    remember = pick(data, 'remember', 'remember_me', default=False)
    remember = str(remember).lower() in ('true', '1', 'yes', 'on') if not isinstance(remember, bool) else remember

    if not email or not password:
        return json_error('Email and password are required')

    admin = Admin.query.filter_by(email=email.lower().strip()).first()
    if not admin or not check_password_hash(admin.password_hash, password):
        return jsonify({'status': 'error', 'message': 'Invalid email or password'}), 401

    login_user(admin, remember=remember)
    if remember:
        from flask import session
        session.permanent = True

    return jsonify({
        'status': 'success',
        'message': 'Login successful',
        'admin': {
            'id': admin.id,
            'full_name': admin.full_name,
            'email': admin.email,
        }
    }), 200


@bp.route('/api/logout', methods=['POST', 'GET'])
@bp.route('/logout', methods=['POST', 'GET'])
@login_required
def logout():
    logout_user()
    return jsonify({'status': 'success', 'message': 'Logged out successfully'}), 200


@bp.route('/api/forgot-password', methods=['POST'])
@bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = get_payload()
    email = pick(data, 'email')
    if email:
        admin = Admin.query.filter_by(email=email.lower().strip()).first()
        if admin:
            serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
            token = serializer.dumps(admin.email, salt=current_app.config['RESET_TOKEN_SALT'])
            reset_link = request.host_url.rstrip('/') + f'/reset-password/{token}'
            print(f'[PASSWORD RESET] {admin.email} -> {reset_link}')

    return jsonify({
        'status': 'success',
        'message': 'If the email exists, a password reset link has been generated.'
    }), 200


@bp.route('/api/reset-password/<token>', methods=['POST'])
@bp.route('/reset-password/<token>', methods=['POST'])
def reset_password(token):
    data = get_payload()
    password = pick(data, 'password')
    confirm_password = pick(data, 'confirm_password', 'confirmPassword')

    if not password or not confirm_password:
        return json_error('Password and confirm password are required')
    if len(password) < 8:
        return json_error('Password must be at least 8 characters long')
    if password != confirm_password:
        return json_error('Passwords do not match')

    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    try:
        email = serializer.loads(token, salt=current_app.config['RESET_TOKEN_SALT'], max_age=3600)
    except SignatureExpired:
        return json_error('Reset link has expired', 400)
    except BadSignature:
        return json_error('Invalid reset link', 400)

    admin = Admin.query.filter_by(email=email).first()
    if not admin:
        return json_error('Invalid reset link', 400)

    admin.password_hash = generate_password_hash(password)
    db.session.commit()
    return jsonify({'status': 'success', 'message': 'Password reset successful'}), 200


@bp.route('/api/me', methods=['GET'])
@login_required
def me():
    return jsonify({
        'status': 'success',
        'admin': {
            'id': current_user.id,
            'full_name': current_user.full_name,
            'email': current_user.email,
        }
    }), 200


@bp.route('/api/opportunities', methods=['GET'])
@login_required
def get_opportunities():
    opportunities = Opportunity.query.filter_by(admin_id=current_user.id).order_by(Opportunity.created_at.desc()).all()
    return jsonify({'status': 'success', 'data': [op.to_dict() for op in opportunities]}), 200


@bp.route('/api/opportunities', methods=['POST'])
@login_required
def create_opportunity():
    data = get_payload()
    normalized, error = validate_opportunity_payload(data)
    if error:
        return json_error(error)

    opportunity = Opportunity(admin_id=current_user.id, **normalized)
    db.session.add(opportunity)
    db.session.commit()
    return jsonify({'status': 'success', 'message': 'Opportunity created successfully', 'data': opportunity.to_dict()}), 201


@bp.route('/api/opportunities/<int:opportunity_id>', methods=['GET'])
@login_required
def get_opportunity(opportunity_id):
    opportunity = Opportunity.query.filter_by(id=opportunity_id, admin_id=current_user.id).first()
    if not opportunity:
        return json_error('Opportunity not found', 404)
    return jsonify({'status': 'success', 'data': opportunity.to_dict()}), 200


@bp.route('/api/opportunities/<int:opportunity_id>/edit', methods=['PUT', 'POST'])
@bp.route('/api/opportunities/<int:opportunity_id>', methods=['PUT'])
@login_required
def update_opportunity(opportunity_id):
    opportunity = Opportunity.query.filter_by(id=opportunity_id, admin_id=current_user.id).first()
    if not opportunity:
        return json_error('Opportunity not found', 404)

    data = get_payload()
    normalized, error = validate_opportunity_payload(data)
    if error:
        return json_error(error)

    for key, value in normalized.items():
        setattr(opportunity, key, value)
    db.session.commit()
    return jsonify({'status': 'success', 'message': 'Opportunity updated successfully', 'data': opportunity.to_dict()}), 200


@bp.route('/api/opportunities/<int:opportunity_id>', methods=['DELETE'])
@login_required
def delete_opportunity(opportunity_id):
    opportunity = Opportunity.query.filter_by(id=opportunity_id, admin_id=current_user.id).first()
    if not opportunity:
        return json_error('Opportunity not found', 404)

    db.session.delete(opportunity)
    db.session.commit()
    return jsonify({'status': 'success', 'message': 'Opportunity deleted successfully'}), 200
