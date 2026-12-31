"""Dawa Ledger API: /api/medicines."""
from flask import Blueprint, request
from sqlalchemy import Select, and_, func, or_, select

from app import db
from guards import role_required, staff_only
from ledger import add_medicine, dispense, find_medicine
from models import Batch, Medicine
from paging import page_of
from schemas import (DispenseIn, MedicineIn, MedicineOut,
                     MedicineQuery)

bp = Blueprint('medicines', __name__, url_prefix='/api/medicines')
bp.before_request(staff_only)  # every route here needs a token


def medicine_json(med: Medicine) -> dict:
    return MedicineOut.model_validate(med).model_dump(mode='json')


@bp.get('/<code>')
def get_medicine(code: str):
    return medicine_json(find_medicine(db.session, code))


@bp.post('')
@role_required('pharmacist')
def create_medicine():
    data = MedicineIn.model_validate(request.get_json())
    med = add_medicine(db.session, **data.model_dump())
    return medicine_json(med), 201


SORTS = {  # the only orders a client may ask for
    'name': (Medicine.name, Medicine.code),
    'code': (Medicine.code,),
    'price': (Medicine.unit_price, Medicine.code),
    '-price': (Medicine.unit_price.desc(), Medicine.code),
}


def medicine_rows(query: MedicineQuery) -> Select:
    """The list's select(): each medicine and its usable stock."""
    usable = func.coalesce(func.sum(Batch.quantity), 0).label('usable')
    stmt = (
        select(Medicine, usable)
        .outerjoin(Batch, and_(Batch.medicine_id == Medicine.id,
                               Batch.recalled.is_(False),
                               Batch.expires_on > query.as_of))
        .group_by(Medicine.id)
        .order_by(*SORTS[query.sort])
    )
    if query.form:
        stmt = stmt.where(Medicine.form == query.form)
    if query.q:  # % and _ are letters here, not wildcards
        stmt = stmt.where(or_(
            Medicine.name.icontains(query.q, autoescape=True),
            Medicine.code.icontains(query.q, autoescape=True)))
    if query.low_stock:
        stmt = stmt.having(usable < Medicine.reorder_level)
    return stmt


@bp.get('')
def list_medicines():
    query = MedicineQuery.model_validate(request.args.to_dict())
    return page_of(medicine_rows(query), query,
                   lambda row: medicine_json(row.Medicine)
                   | {'usable': row.usable})


@bp.post('/<code>/dispense')
@role_required('pharmacist', 'technician')
def dispense_medicine(code: str):
    data = DispenseIn.model_validate(request.get_json())
    taken = dispense(db.session, code, data.quantity, data.dispensed_on)
    return {'code': code, 'batches': taken}, 201
