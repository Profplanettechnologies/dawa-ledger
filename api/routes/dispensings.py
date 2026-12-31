"""Dawa Ledger API: /api/dispensings, newest first, paged by key."""
import json
from base64 import urlsafe_b64encode

from flask import Blueprint, request
from sqlalchemy import select, tuple_
from sqlalchemy.orm import selectinload

from app import db
from guards import staff_only
from models import Dispensing
from schemas import DispensingOut, DispensingQuery

bp = Blueprint('dispensings', __name__, url_prefix='/api/dispensings')
bp.before_request(staff_only)


def dispensing_json(row: Dispensing) -> dict:
    return DispensingOut.model_validate(row).model_dump(mode='json')


def cursor_after(row: Dispensing) -> str:
    """An opaque token meaning "the rows after this one"."""
    key = json.dumps([row.dispensed_on.isoformat(), row.id])
    return urlsafe_b64encode(key.encode()).decode()


@bp.get('')
def list_dispensings():
    query = DispensingQuery.model_validate(request.args.to_dict())
    stmt = (
        select(Dispensing)
        .options(selectinload(Dispensing.medicine))  # one IN query
        .order_by(Dispensing.dispensed_on.desc(),
                  Dispensing.id.desc())
        .limit(query.limit + 1)  # one extra: is there a next page?
    )
    if query.after:  # only rows older than the cursor's row
        stmt = stmt.where(
            tuple_(Dispensing.dispensed_on, Dispensing.id)
            < query.after)
    rows = db.session.scalars(stmt).all()
    page, more = rows[:query.limit], len(rows) > query.limit
    return {'items': [dispensing_json(row) for row in page],
            'next': cursor_after(page[-1]) if more else None}
