"""Dawa Ledger, 15 March 2027: usable stock value by supplier."""
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from db import engine
from ledger import suppliers_with_stock
from querylog import statements

TODAY = date(2027, 3, 15)

with Session(engine) as session:
    suppliers = suppliers_with_stock(session)

# the session is closed: only what was loaded can be read
for supplier in suppliers:
    usable = [b for b in supplier.batches
              if not b.recalled and b.expires_on > TODAY]
    total = sum((b.quantity * b.medicine.unit_price for b in usable),
                Decimal('0.00'))
    print(f'{supplier.name:25} usable {len(usable):>2}'
          f'  KSh {total:>9}')
    for b in usable[:2]:  # batches come in expiry order
        print(f'    next to expire: {b.batch_no} {b.medicine.code}'
              f' on {b.expires_on}')

print('Queries sent:', len(statements))
