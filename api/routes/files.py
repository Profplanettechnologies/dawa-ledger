"""Dawa Ledger API: /api/files, the uploaded photos."""
from flask import Blueprint, current_app, send_from_directory

bp = Blueprint('files', __name__, url_prefix='/api/files')
# no staff_only: an <img> tag cannot send the Authorization header


@bp.get('/<name>')
def get_file(name: str):
    folder = current_app.config['UPLOAD_FOLDER']
    return send_from_directory(folder, name)  # 404 outside it
