"""Dawa Ledger tests: POST /api/medicines/<code>/dispense."""
from datetime import date

from sqlalchemy import func, select

from models import Batch, Dispensing
from tests.factories import make_batch, make_medicine

URL = '/api/medicines/ALU-20/dispense'


def stock_of(session, batch_no: str) -> int:
    stmt = select(Batch.quantity).where(Batch.batch_no == batch_no)
    return session.scalar(stmt)  # a column: read fresh every time


def alu20(session) -> None:
    med = make_medicine(session, code='ALU-20')
    make_batch(session, med, batch_no='AL2701', quantity=1800,
               expires_on=date(2028, 1, 31))
    make_batch(session, med, batch_no='AL2609', quantity=240,
               expires_on=date(2027, 9, 30))


def test_first_expiry_first_out(client, session):
    alu20(session)
    response = client.post(URL, json={'quantity': 300,
                                      'dispensed_on': '2027-03-15'})
    assert response.status_code == 201
    assert response.json['batches'] == [
        {'batch_no': 'AL2609', 'quantity': 240},
        {'batch_no': 'AL2701', 'quantity': 60}]
    assert stock_of(session, 'AL2609') == 0
    assert stock_of(session, 'AL2701') == 1740


def test_short_stock_changes_nothing(client, session):
    alu20(session)
    response = client.post(URL, json={'quantity': 5000,
                                      'dispensed_on': '2027-03-15'})
    assert response.status_code == 409
    assert response.json == {'error': 'Only 2040 usable for ALU-20'}
    assert stock_of(session, 'AL2609') == 240
    assert stock_of(session, 'AL2701') == 1800
    dispensings = select(func.count()).select_from(Dispensing)
    assert session.scalar(dispensings) == 0
