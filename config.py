import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'change-this-in-production')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', f"sqlite:///{os.path.join(BASE_DIR, 'admin_portal.db')}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    REMEMBER_COOKIE_DURATION = timedelta(days=7)
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    RESET_TOKEN_SALT = 'password-reset-salt'
    OPPORTUNITY_CATEGORIES = [
        'Internship',
        'Training',
        'Workshop',
        'Volunteer',
        'Research',
        'Scholarship',
        'Employment',
        'Event',
        'Other',
    ]
