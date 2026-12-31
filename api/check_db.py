"""Dawa Ledger: can Python reach the database?"""
from sqlalchemy import text

from db import engine

with engine.connect() as conn:
    count = conn.execute(
        text('SELECT count(*) FROM medicines')).scalar_one()

print('Medicines on the shelf list:', count)
