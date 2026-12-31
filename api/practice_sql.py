import sys

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from db import engine
from models import Batch, Supplier

name = sys.argv[1]  # python3 practice_sql.py "KEMSA"

with engine.connect() as conn:
    bound = text(  # :name is a placeholder; the value travels apart
        'SELECT b.batch_no FROM batches b'
        ' JOIN suppliers s ON s.id = b.supplier_id'
        ' WHERE s.name = :name ORDER BY b.batch_no')
    print('bound:', conn.scalars(bound, {'name': name}).all())

with Session(engine) as session:  # the ORM binds every value
    stmt = (select(Batch.batch_no).join(Batch.supplier)
            .where(Supplier.name == name).order_by(Batch.batch_no))
    print('orm:  ', session.scalars(stmt).all())
