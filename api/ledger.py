"""Dawa Ledger: stock changes. Each takes a session and commits."""
from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from models import (Batch, Dispensing, Medicine, Patient,
                    Prescription, PrescriptionItem, Supplier)


class NotFound(LookupError):
    """No row with that code or number: the API answers 404."""


class OutOfStock(Exception):
    """Not enough usable stock: the API answers 409."""


class UnknownData(LookupError):
    """Valid input names a row that does not exist: 422."""


def find_medicine(session: Session, code: str) -> Medicine:
    stmt = select(Medicine).where(Medicine.code == code)
    med = session.scalar(stmt)  # the first match, or None
    if med is None:
        raise NotFound(f'No medicine with code {code}')
    return med


def named_medicine(session: Session, code: str) -> Medicine:
    """A medicine named in a filter or a body: 422 if unknown."""
    try:
        return find_medicine(session, code)
    except NotFound as e:  # the URL is fine; the data is not
        raise UnknownData(str(e)) from None


def find_patient(session: Session, hospital_no: str) -> Patient:
    stmt = select(Patient).where(Patient.hospital_no == hospital_no)
    patient = session.scalar(stmt)
    if patient is None:
        raise NotFound(f'No patient with number {hospital_no}')
    return patient


def find_batch(session: Session, batch_no: str) -> Batch:
    batch = session.scalar(
        select(Batch).where(Batch.batch_no == batch_no))
    if batch is None:
        raise NotFound(f'No batch numbered {batch_no}')
    return batch


def add_medicine(session: Session, code: str, name: str,
                 form: str, strength: str | None,
                 unit_price: Decimal, reorder_level: int) -> Medicine:
    med = Medicine(code=code, name=name, form=form,
                   strength=strength, unit_price=unit_price,
                   reorder_level=reorder_level)
    session.add(med)
    session.commit()
    return med


def set_price(session: Session, code: str,
              unit_price: Decimal) -> Medicine:
    med = find_medicine(session, code)
    med.unit_price = unit_price
    session.commit()
    return med


def receive_batch(session: Session, code: str, batch_no: str,
                  supplier_id: int, received_on: date,
                  expires_on: date, quantity: int) -> Batch:
    med = find_medicine(session, code)
    batch = Batch(supplier_id=supplier_id,
                  batch_no=batch_no, received_on=received_on,
                  expires_on=expires_on, quantity=quantity)
    med.batches.append(batch)
    session.commit()
    return batch


def remove_medicine(session: Session, code: str) -> None:
    med = find_medicine(session, code)
    if med.batches:
        raise ValueError(f'{code} has {len(med.batches)} batches'
                         ' on record, so it stays on the list')
    session.delete(med)
    session.commit()


def write_prescription(session: Session, hospital_no: str,
                       clinic: str, prescribed_on: date,
                       items: dict[str, int]) -> Prescription:
    rx = Prescription(patient=find_patient(session, hospital_no),
                      clinic=clinic, prescribed_on=prescribed_on)
    session.add(rx)  # items appended to rx are saved with it
    for code, quantity in items.items():
        rx.items.append(PrescriptionItem(
            medicine=find_medicine(session, code),
            quantity=quantity))
    session.commit()
    return rx


def suppliers_with_stock(session: Session) -> list[Supplier]:
    stmt = (
        select(Supplier)
        .options(selectinload(Supplier.batches)
                 .joinedload(Batch.medicine))
        .order_by(Supplier.name)
    )
    return list(session.scalars(stmt))


def dispense(session: Session, code: str, quantity: int,
             dispensed_on: date) -> list[dict]:
    med = find_medicine(session, code)
    stmt = (
        select(Batch)
        .where(Batch.medicine_id == med.id, Batch.quantity > 0,
               Batch.recalled.is_(False),
               Batch.expires_on > dispensed_on)
        .order_by(Batch.expires_on, Batch.id)  # first expiry, first out
        .with_for_update()  # lock these rows until the commit
    )
    batches = session.scalars(stmt).all()
    usable = sum(b.quantity for b in batches)
    if usable < quantity:
        raise OutOfStock(f'Only {usable} usable for {code}')
    taken, left = [], quantity
    for b in batches:
        take = min(left, b.quantity)
        b.quantity -= take
        taken.append({'batch_no': b.batch_no, 'quantity': take})
        left -= take
        if left == 0:
            break
    session.add(Dispensing(medicine=med, quantity=quantity,
                           dispensed_on=dispensed_on))
    session.commit()
    return taken
