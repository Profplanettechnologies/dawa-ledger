"""Dawa Ledger tests: rows with sensible defaults, changed per test."""
from datetime import date
from decimal import Decimal
from itertools import count

from models import Batch, Dispensing, Medicine, Supplier, User

numbers = count(1)  # 1, 2, 3, ... so codes never clash


def make_medicine(session, **fields) -> Medicine:
    n = next(numbers)
    values = {'code': f'TST-{n}', 'name': f'Test medicine {n}',
              'form': 'tablet', 'strength': '500 mg',
              'unit_price': Decimal('5.00'), 'reorder_level': 100}
    values.update(fields)  # the test's own values win
    med = Medicine(**values)
    session.add(med)
    session.flush()  # the INSERT runs now: the row has an id
    return med


def make_batch(session, medicine: Medicine, **fields) -> Batch:
    n = next(numbers)
    values = {'batch_no': f'TB{n}', 'quantity': 100,
              'received_on': date(2027, 1, 10),
              'expires_on': date(2028, 1, 31),
              'supplier': Supplier(name=f'Supplier {n}', town='Mwingi')}
    values.update(fields)
    batch = Batch(medicine=medicine, **values)
    session.add(batch)
    session.flush()
    return batch


def make_user(session, **fields) -> User:
    n = next(numbers)
    values = {'email': f'staff{n}@dawa.example',
              'full_name': f'Staff member {n}', 'role': 'pharmacist'}
    values.update(fields)
    user = User(**values)
    user.set_password('Mwingi-test-2026')  # a real hash: login works
    session.add(user)
    session.flush()
    return user


def make_dispensing(session, medicine: Medicine,
                    **fields) -> Dispensing:
    values = {'dispensed_on': date(2027, 3, 1), 'quantity': 10}
    values.update(fields)
    row = Dispensing(medicine=medicine, **values)
    session.add(row)
    session.flush()
    return row
