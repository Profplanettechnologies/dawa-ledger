"""Dawa Ledger API: /api/auth, logging in."""
import hashlib

from flask import Blueprint, abort, request
from flask_jwt_extended import (create_access_token,
                                create_refresh_token, current_user,
                                jwt_required)
from sqlalchemy import select
from werkzeug.security import (check_password_hash,
                               generate_password_hash)

from app import db, limiter
from models import User
from schemas import LoginIn

bp = Blueprint('auth', __name__, url_prefix='/api/auth')
# checked for an unknown email
DUMMY_HASH = generate_password_hash('no account has this password')


def user_json(user: User) -> dict:
    return {'id': user.id, 'email': user.email,
            'full_name': user.full_name, 'role': user.role}


def tried_email() -> str:  # the account guessed at, as a fingerprint
    body = request.get_json(silent=True)
    email = body.get('email') if isinstance(body, dict) else None
    tidy = str(email or '').strip().lower()
    return hashlib.sha256(tidy.encode()).hexdigest()[:16]


@bp.post('/login')
@limiter.limit('5 per minute', key_func=tried_email,
               deduct_when=lambda res: res.status_code == 401,
               error_message='Too many wrong passwords. Wait a minute.')
def login():
    data = LoginIn.model_validate(request.get_json())
    user = db.session.scalar(
        select(User).where(User.email == data.email.lower()))
    if user is None:
        check_password_hash(DUMMY_HASH, data.password)  # as slow
    if user is None or not user.check_password(data.password):
        abort(401, 'Wrong email or password')  # never say which
    identity = str(user.id)  # the token's subject must be a string
    return {'access_token': create_access_token(identity),
            'refresh_token': create_refresh_token(identity),
            'user': user_json(user)}


@bp.post('/refresh')
@jwt_required(refresh=True)
def refresh():
    return {'access_token': create_access_token(str(current_user.id))}


@bp.get('/me')
@jwt_required()
def me():
    return user_json(current_user)
