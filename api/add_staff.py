"""Add a staff member: python3 add_staff.py EMAIL ROLE FULL NAME"""
import sys
from getpass import getpass

from app import create_app, db
from models import User

email, role = sys.argv[1], sys.argv[2]
full_name = ' '.join(sys.argv[3:])
password = getpass(f'Password for {email}: ')  # typing is hidden
if len(password) < 12:
    sys.exit('Use at least 12 characters.')

user = User(email=email.lower(), role=role, full_name=full_name)
user.set_password(password)
app = create_app()
with app.app_context():
    db.session.add(user)
    db.session.commit()
    print(f'Added {user.full_name} ({user.role}), id {user.id}')
