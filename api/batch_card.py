"""Dawa Ledger: one batch, its medicine, and that medicine's batches."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from db import engine
from models import Batch

with Session(engine) as session:
    stmt = select(Batch).where(Batch.batch_no == 'AL2609')
    batch = session.scalar(stmt)
    print(batch, 'of', batch.medicine.name)
    print('Supplied by', batch.supplier.name, 'of', batch.supplier.town)

    alu = batch.medicine
    print(alu, 'has', len(alu.batches), 'batches:')
    for b in alu.batches:
        print(' ', b.batch_no, 'expires', b.expires_on, 'qty', b.quantity)
