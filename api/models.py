"""Dawa Ledger: Python classes mapped onto the Week 1 tables."""
from datetime import date
from decimal import Decimal

from sqlalchemy import (CheckConstraint, ForeignKey, Identity, Index,
                        Numeric, Text, UniqueConstraint, false, text)
from sqlalchemy.orm import (DeclarativeBase, Mapped, mapped_column,
                            registry, relationship)
from werkzeug.security import (check_password_hash,
                               generate_password_hash)


class Base(DeclarativeBase):
    # str columns are text, as in the Week 1 tables
    registry = registry(type_annotation_map={str: Text})


class Medicine(Base):
    __tablename__ = 'medicines'
    __table_args__ = (
        CheckConstraint('unit_price >= 0', name='price_not_negative'),
        CheckConstraint('reorder_level >= 0',
                        name='reorder_not_negative'),
        Index('medicines_search_idx', 'name', 'code',
              postgresql_using='gin',
              postgresql_ops={'name': 'gin_trgm_ops',
                              'code': 'gin_trgm_ops'}),
    )

    id: Mapped[int] = mapped_column(
        Identity(always=True), primary_key=True)
    code: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    notes: Mapped[str | None]
    form: Mapped[str]
    strength: Mapped[str | None]  # water for injection has none
    unit_price: Mapped[Decimal] = mapped_column(Numeric(8, 2))
    reorder_level: Mapped[int]
    needs_fridge: Mapped[bool] = mapped_column(
        default=False, server_default=false())
    note: Mapped[str | None]  # staff's own words, shown as text

    batches: Mapped[list['Batch']] = relationship(
        back_populates='medicine', order_by='Batch.expires_on')

    def __repr__(self) -> str:
        return f'<Medicine {self.code} {self.name}>'


class Supplier(Base):
    __tablename__ = 'suppliers'

    id: Mapped[int] = mapped_column(
        Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    town: Mapped[str]
    phone: Mapped[str | None]
    website: Mapped[str | None]  # typed by staff: check before linking

    batches: Mapped[list['Batch']] = relationship(
        back_populates='supplier',
        order_by='Batch.expires_on, Batch.batch_no')


class Batch(Base):
    __tablename__ = 'batches'
    __table_args__ = (
        CheckConstraint('quantity >= 0', name='quantity_not_negative'),
        CheckConstraint('expires_on > received_on',
                        name='expiry_after_receipt'),
        # one medicine's batches, first expiry first
        Index('batches_medicine_expiry_idx',
              'medicine_id', 'expires_on', 'id'),
        # only batches with stock left: a small index
        Index('batches_in_stock_idx', 'expires_on', 'id',
              postgresql_where=text(
                  'quantity > 0 AND recalled IS false')),
    )

    id: Mapped[int] = mapped_column(
        Identity(always=True), primary_key=True)
    medicine_id: Mapped[int] = mapped_column(
        ForeignKey('medicines.id'))
    supplier_id: Mapped[int] = mapped_column(
        ForeignKey('suppliers.id'))
    batch_no: Mapped[str]
    received_on: Mapped[date]
    expires_on: Mapped[date]
    quantity: Mapped[int]
    recalled: Mapped[bool] = mapped_column(
        default=False, server_default=false())
    photo: Mapped[str | None]  # a file name made by the API

    medicine: Mapped['Medicine'] = relationship(
        back_populates='batches')
    supplier: Mapped['Supplier'] = relationship(
        back_populates='batches')

    def __repr__(self) -> str:
        return f'<Batch {self.batch_no} qty {self.quantity}>'

    @property
    def photo_url(self) -> str | None:  # where the browser finds it
        return f'/api/files/{self.photo}' if self.photo else None


class Patient(Base):
    __tablename__ = 'patients'

    id: Mapped[int] = mapped_column(
        Identity(always=True), primary_key=True)
    hospital_no: Mapped[str] = mapped_column(unique=True)
    full_name: Mapped[str]
    born_on: Mapped[date]
    phone: Mapped[str | None]

    prescriptions: Mapped[list['Prescription']] = relationship(
        back_populates='patient')

    def __repr__(self) -> str:
        return f'<Patient {self.hospital_no} {self.full_name}>'


class Prescription(Base):
    __tablename__ = 'prescriptions'

    id: Mapped[int] = mapped_column(
        Identity(always=True), primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        ForeignKey('patients.id'))
    prescribed_on: Mapped[date]
    clinic: Mapped[str]

    patient: Mapped['Patient'] = relationship(
        back_populates='prescriptions')
    items: Mapped[list['PrescriptionItem']] = relationship(
        back_populates='prescription')
    # read only: the medicines, without the quantities
    medicines: Mapped[list['Medicine']] = relationship(
        secondary='prescription_items', viewonly=True)

    def __repr__(self) -> str:
        return f'<Prescription {self.id} {self.clinic}>'


class PrescriptionItem(Base):
    __tablename__ = 'prescription_items'
    __table_args__ = (
        CheckConstraint('quantity > 0',
                        name='prescription_items_quantity_check'),
    )

    prescription_id: Mapped[int] = mapped_column(
        ForeignKey('prescriptions.id'), primary_key=True)
    medicine_id: Mapped[int] = mapped_column(
        ForeignKey('medicines.id'), primary_key=True)
    quantity: Mapped[int]

    prescription: Mapped['Prescription'] = relationship(
        back_populates='items')
    medicine: Mapped['Medicine'] = relationship()

    def __repr__(self) -> str:
        return f'<Item medicine {self.medicine_id} x {self.quantity}>'


class Dispensing(Base):
    __tablename__ = 'dispensings'
    __table_args__ = (
        CheckConstraint('quantity > 0',
                        name='dispensings_quantity_check'),
        Index('dispensings_medicine_day_idx',
              'medicine_id', 'dispensed_on'),
        Index('dispensings_day_id_idx', 'dispensed_on', 'id'),
    )

    id: Mapped[int] = mapped_column(
        Identity(always=True), primary_key=True)
    medicine_id: Mapped[int] = mapped_column(
        ForeignKey('medicines.id'))
    dispensed_on: Mapped[date]
    quantity: Mapped[int]

    medicine: Mapped['Medicine'] = relationship()


class User(Base):
    __tablename__ = 'users'
    __table_args__ = (
        CheckConstraint("role IN ('pharmacist', 'technician')",
                        name='users_role_check'),
    )

    id: Mapped[int] = mapped_column(
        Identity(always=True), primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    full_name: Mapped[str]
    role: Mapped[str]
    password_hash: Mapped[str]  # never the password itself

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class SentReminder(Base):
    """One reminder email sent to one staff member on one day."""
    __tablename__ = 'sent_reminders'
    __table_args__ = (
        UniqueConstraint('user_id', 'kind', 'sent_on',
                         name='sent_reminders_once_a_day'),
    )

    id: Mapped[int] = mapped_column(
        Identity(always=True), primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey('users.id', ondelete='CASCADE'))
    kind: Mapped[str]  # 'expiring' today; other reminders later
    sent_on: Mapped[date]


class StoredFile(Base):
    __tablename__ = 'stored_file'

    name: Mapped[str] = mapped_column(primary_key=True)  # uuid name
    content_type: Mapped[str]
    data: Mapped[bytes]  # BYTEA in PostgreSQL
