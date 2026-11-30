import enum
from datetime import datetime
from sqlalchemy import String, Integer, ForeignKey, DateTime, Enum, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class Role(str, enum.Enum):
    admin = 'admin'
    manager = 'manager'
    staff = 'staff'

class TransferStatus(str, enum.Enum):
    pending = 'pending'
    in_transit = 'in_transit'
    received = 'received'

class Location(Base):
    __tablename__ = 'locations'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    address: Mapped[str | None] = mapped_column(String(255), nullable=True)

class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(150), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[Role] = mapped_column(Enum(Role), default=Role.staff)
    location_id: Mapped[int | None] = mapped_column(ForeignKey('locations.id'), nullable=True)

class Product(Base):
    __tablename__ = 'products'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150))
    sku: Mapped[str] = mapped_column(String(50), unique=True)
    unit: Mapped[str] = mapped_column(String(20), default='pcs')

class Stock(Base):
    __tablename__ = 'stock'
    __table_args__ = (UniqueConstraint('product_id', 'location_id'), CheckConstraint('quantity >= 0'))
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey('products.id'))
    location_id: Mapped[int] = mapped_column(ForeignKey('locations.id'))
    quantity: Mapped[int] = mapped_column(Integer, default=0)

class Transfer(Base):
    __tablename__ = 'transfers'
    id: Mapped[int] = mapped_column(primary_key=True)
    from_location_id: Mapped[int] = mapped_column(ForeignKey('locations.id'))
    to_location_id: Mapped[int] = mapped_column(ForeignKey('locations.id'))
    status: Mapped[TransferStatus] = mapped_column(Enum(TransferStatus), default=TransferStatus.pending)
    created_by_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    received_by_id: Mapped[int | None] = mapped_column(ForeignKey('users.id'), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    dispatched_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    received_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    items: Mapped[list['TransferItem']] = relationship(back_populates='transfer', cascade='all, delete-orphan')

class TransferItem(Base):
    __tablename__ = 'transfer_items'
    id: Mapped[int] = mapped_column(primary_key=True)
    transfer_id: Mapped[int] = mapped_column(ForeignKey('transfers.id'))
    product_id: Mapped[int] = mapped_column(ForeignKey('products.id'))
    quantity: Mapped[int] = mapped_column(Integer)
    transfer: Mapped['Transfer'] = relationship(back_populates='items')