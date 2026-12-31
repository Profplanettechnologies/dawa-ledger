"""Dawa Ledger: the pharmacist's questions, asked in Python."""
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from db import engine
from models import Batch, Medicine

with Session(engine) as session:
    print('1. Medicine number 1:', session.get(Medicine, 1))

    print('2. Tablets under KSh 2, cheapest first')
    cheap = (
        select(Medicine)
        .where(Medicine.form == 'tablet', Medicine.unit_price < 2)
        .order_by(Medicine.unit_price, Medicine.code)
        .limit(3)
    )
    for med in session.scalars(cheap):
        print(med.code, med.name, med.unit_price)

    print('3. Stock expiring before 1 June 2027')
    expiring = (
        select(Batch)
        .where(Batch.expires_on < date(2027, 6, 1))
        .where(Batch.quantity > 0, Batch.recalled.is_(False))
        .order_by(Batch.expires_on, Batch.batch_no)
    )
    for batch in session.scalars(expiring):
        print(batch.batch_no, batch.expires_on, batch.quantity)

    print('4. Any salbutamol?')
    search = select(Medicine).where(Medicine.name.ilike('%salbu%'))
    print(session.scalars(search).all())

with Session(engine) as session:
    a = session.get(Medicine, 2)
    b = session.get(Medicine, 2)
    print(a is b)
