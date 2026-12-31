"""Dawa Ledger: python3 measure.py URL ... times each request
and counts the SQL statements it sends."""
import sys
import time

from flask_jwt_extended import create_access_token
from sqlalchemy import event, select
from sqlalchemy.engine import Engine

from app import create_app, db
from models import User

statements: list[str] = []


@event.listens_for(Engine, 'before_cursor_execute')
def remember(conn, cursor, statement, parameters, context, many):
    statements.append(statement)


app = create_app()
with app.app_context():  # sign in as the first staff member
    user = db.session.scalar(select(User).order_by(User.id))
    if user is None:
        sys.exit('No staff yet: run add_staff.py on this database.')
    token = create_access_token(identity=str(user.id))
client = app.test_client()
client.environ_base['HTTP_AUTHORIZATION'] = f'Bearer {token}'

for url in sys.argv[1:]:
    for attempt in range(3):  # report the third: caches are warm
        statements.clear()
        start = time.perf_counter()
        response = client.get(url)
        ms = (time.perf_counter() - start) * 1000
    print(f'{response.status_code} {ms:5.1f} ms '
          f'{len(statements):2} queries  {url}')
