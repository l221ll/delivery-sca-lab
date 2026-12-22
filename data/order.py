
from datetime import datetime
from typing import List, Optional
from sqlalchemy import ForeignKey, String, Integer, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base
# from .courier import Courier
#from .order_delivery_hours import OrderDeliveryHours

class Order(Base):
    __tablename__ = 'orders'

    id: Mapped[int] = mapped_column(primary_key=True)
    weight: Mapped[float] = mapped_column(Float)
    region: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(10), default='pending')  # 'pending'|'assigned'|'completed'
    courier_id: Mapped[Optional[int]] = mapped_column(ForeignKey("couriers.id"))
    assign_time: Mapped[Optional[datetime]] = mapped_column()
    complete_time: Mapped[Optional[datetime]] = mapped_column()

    # Связи
    delivery_hours: Mapped[List["OrderDeliveryHours"]] = relationship(
        "OrderDeliveryHours",
        back_populates="order",
        cascade="all, delete-orphan"
    )
    assignments: Mapped[List["OrderAssignment"]] = relationship(
        "OrderAssignment",
        back_populates="order",
        cascade="all, delete-orphan"
    )

    courier: Mapped[Optional["Courier"]] = relationship("Courier", back_populates="orders")

    def __repr__(self):
        return f"Order(id={self.id}, status={self.status})"