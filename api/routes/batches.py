"""Dawa Ledger API: /api/batches."""
from flask import Blueprint, request
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app import db
from guards import role_required, staff_only
from ledger import find_batch, named_medicine
from models import Batch, Supplier
from paging import page_of
from schemas import BatchOut, BatchQuery
from uploads import save_photo

bp = Blueprint('batches', __name__, url_prefix='/api/batches')
bp.before_request(staff_only)  # every route here needs a token


def batch_json(batch: Batch) -> dict:
    return BatchOut.model_validate(batch).model_dump(mode='json')


@bp.get('')
def list_batches():
    query = BatchQuery.model_validate(request.args.to_dict())
    stmt = (
        select(Batch)
        .options(joinedload(Batch.medicine),
                 joinedload(Batch.supplier))
        .where(Batch.recalled.is_(query.recalled))
        .order_by(Batch.expires_on, Batch.id)
    )
    if query.medicine:
        med = named_medicine(db.session, query.medicine)
        stmt = stmt.where(Batch.medicine_id == med.id)
    if query.supplier:  # bound as a value, % and _ as plain letters
        stmt = stmt.join(Batch.supplier).where(
            Supplier.name.icontains(query.supplier, autoescape=True))
    if query.expires_before:
        stmt = stmt.where(Batch.expires_on < query.expires_before)
    if query.in_stock:
        stmt = stmt.where(Batch.quantity > 0)
    return page_of(stmt, query, lambda row: batch_json(row.Batch))


@bp.post('/<batch_no>/photo')
@role_required('pharmacist')
def upload_photo(batch_no: str):
    batch = find_batch(db.session, batch_no)  # 404 before saving
    batch.photo = save_photo(request.files.get('photo'))
    db.session.commit()
    return batch_json(batch)
