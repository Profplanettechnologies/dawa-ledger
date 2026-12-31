"""Dawa Ledger API: the shapes of what comes in and goes out."""
import json
from base64 import urlsafe_b64decode
from datetime import date
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import (BaseModel, BeforeValidator, ConfigDict,
                      Field)
from pydantic_core import PydanticCustomError


class In(BaseModel):
    model_config = ConfigDict(extra='forbid')  # unknown keys: 400


class Out(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # read objects


class MedicineIn(In):
    code: str = Field(pattern=r'^[A-Z0-9]+-[A-Z0-9]+$')
    name: str = Field(min_length=2)
    form: str = Field(min_length=2)
    strength: str | None = None
    unit_price: Decimal = Field(ge=0, max_digits=8, decimal_places=2)
    reorder_level: int = Field(ge=0, strict=True)  # never "100"


class MedicineOut(Out):
    code: str
    name: str
    form: str
    strength: str | None
    unit_price: Decimal
    reorder_level: int
    needs_fridge: bool
    note: str | None


class PageQuery(In):
    page: int = Field(1, ge=1)
    per_page: int = Field(20, ge=1, le=100)


class MedicineQuery(PageQuery):
    sort: Literal['name', 'code', 'price', '-price'] = 'name'
    q: str | None = Field(None, min_length=2)
    form: str | None = None
    low_stock: bool = False
    as_of: date = Field(default_factory=date.today)


class BatchQuery(PageQuery):
    medicine: str | None = None
    expires_before: date | None = None
    recalled: bool = False
    supplier: str | None = Field(None, min_length=2)  # part of a name
    in_stock: bool = False  # true: only batches with stock left


class MedicineBrief(Out):
    code: str
    name: str


class SupplierBrief(Out):
    name: str
    town: str
    website: str | None


class BatchOut(Out):
    batch_no: str
    medicine: MedicineBrief
    supplier: SupplierBrief
    received_on: date
    expires_on: date
    quantity: int
    recalled: bool
    photo_url: str | None


class DispenseIn(In):
    quantity: int = Field(gt=0, le=10_000, strict=True)
    dispensed_on: date = Field(default_factory=date.today)


class LoginIn(In):
    email: str = Field(min_length=3)
    password: str = Field(min_length=1)


def read_cursor(text: str) -> tuple[date, int]:
    """Turn ?after= back into (dispensed_on, id), or refuse it."""
    try:
        day, row_id = json.loads(urlsafe_b64decode(text))
        return date.fromisoformat(day), int(row_id)
    except (ValueError, TypeError):  # bad base64, JSON or shape
        raise PydanticCustomError(
            'cursor', 'Not a cursor from this list') from None


Cursor = Annotated[tuple[date, int], BeforeValidator(read_cursor)]


class DispensingQuery(In):
    after: Cursor | None = None  # "next" from the page before
    limit: int = Field(50, ge=1, le=100)


class DispensingOut(Out):
    id: int
    medicine: MedicineBrief
    dispensed_on: date
    quantity: int
