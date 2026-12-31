"""Dawa Ledger: stock held from each supplier, batch by batch."""
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from db import engine
from models import Batch, Supplier
from querylog import statements

with Session(engine) as session:
    stmt = (
        select(Supplier)
        .options(selectinload(Supplier.batches)
                 .joinedload(Batch.medicine))
        .order_by(Supplier.name)
    )
    for supplier in session.scalars(stmt):
        print(f'{supplier.name} ({supplier.town})')
        for batch in supplier.batches:
            value = batch.quantity * batch.medicine.unit_price
            print(f'  {batch.batch_no:8} {batch.medicine.code:8}'
                  f' {batch.quantity:>5}  KSh {value:>9}')

print('Queries sent:', len(statements))
