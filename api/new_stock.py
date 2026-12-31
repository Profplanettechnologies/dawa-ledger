"""Dawa Ledger, 15 March 2027: a new medicine and its first batch."""
from datetime import date
from decimal import Decimal

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from db import engine
from ledger import add_medicine, receive_batch, set_price

with Session(engine) as session:
    try:
        ntf = add_medicine(session, 'NTF-100', 'Nitrofurantoin',
                           'capsule', '100 mg', Decimal('9.00'), 100)
    except IntegrityError:
        session.rollback()
        print('NTF-100 is already on the list, so it is skipped.')
    else:
        print('Added', ntf, 'with id', ntf.id)
        batch = receive_batch(session, 'NTF-100', 'NT2703', 3,
                              date(2027, 3, 15), date(2029, 2, 28),
                              500)  # supplier 3 is Tiva Medical
        print('Received', batch, 'with id', batch.id)

    inhaler = set_price(session, 'SAL-INH', Decimal('380.00'))
    print(inhaler, 'now costs KSh', inhaler.unit_price)
