"""Practice: how a session saves changes."""
from decimal import Decimal

from sqlalchemy.orm import Session

from db import engine
from models import Medicine

with Session(engine) as session:
    syrup = session.get(Medicine, 3)
    syrup.unit_price = Decimal('90.00')
    session.commit()
    print(session.dirty)           # changed, not yet saved

with Session(engine) as session:
    print(session.get(Medicine, 3).unit_price)
