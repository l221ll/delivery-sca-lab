from sqlalchemy.orm import DeclarativeBase
from datetime import time
from typing import List, TYPE_CHECKING
from sqlalchemy import ForeignKey, String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base
#from .order import Order
#from .courier_region import CourierRegion
#from .courier_working_hours import CourierWorkingHours
if TYPE_CHECKING:
    from .order import Order
class Courier(Base):
    __tablename__ = 'couriers'

    id: Mapped[int] = mapped_column(primary_key=True)  # Можно было бы сделать autoincrement=True, но это не обязательно
    type: Mapped[str] = mapped_column((String(10)))
    earnings: Mapped[int] = mapped_column(default=0)
    rating: Mapped[float] = mapped_column(default=0.0)

    regions: Mapped[List["CourierRegion"]] = relationship(
        "CourierRegion",
        back_populates='courier',
        cascade="all, delete-orphan"
    )

    working_hours: Mapped[List["CourierWorkingHours"]] = relationship(
        "CourierWorkingHours",
        back_populates='courier',
        cascade="all, delete-orphan"
    )

    orders: Mapped[List["Order"]] = relationship(
        "Order",
        back_populates="courier",
        cascade="all, delete-orphan"
    )
    assignments: Mapped[List["OrderAssignment"]] = relationship(
        "OrderAssignment",
        back_populates="courier",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"Courier(id={self.id}, type={self.type})"