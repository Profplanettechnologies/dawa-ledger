"""Dawa Ledger: a patient's prescriptions, with every item."""
from sqlalchemy.orm import Session

from db import engine
from ledger import find_patient

with Session(engine) as session:
    patient = find_patient(session, 'MW-1187')
    print(patient.full_name, 'born', patient.born_on)
    for rx in patient.prescriptions:
        print(f'{rx.prescribed_on} {rx.clinic}')
        for item in rx.items:
            med = item.medicine
            cost = item.quantity * med.unit_price
            print(f'  {item.quantity:>3} x {med.name} {med.form}'
                  f'  KSh {cost}')
        print('  Medicines only:', [m.code for m in rx.medicines])
