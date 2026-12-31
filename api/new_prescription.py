"""Dawa Ledger, 15 March 2027: a prescription for Joseph Kitheka."""
from datetime import date

from sqlalchemy.orm import Session

from db import engine
from ledger import write_prescription

with Session(engine) as session:
    rx = write_prescription(session, 'MW-0078', 'OPD',
                            date(2027, 3, 15),
                            {'AML-5': 30, 'HCT-25': 30})
    print('Saved', rx, 'for', rx.patient.full_name)
