from datetime import datetime
from sqlalchemy import ForeignKey, Integer, DateTime, PrimaryKeyConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base

class OrderAssignment(Base):
    __tablename__ = "order_assignments"

    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"))
    courier_id: Mapped[int] = mapped_column(ForeignKey("couriers.id", ondelete="CASCADE"))
    assign_time: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    complete_time: Mapped[datetime | None] = mapped_column(default=None)

    __table_args__ = (
        PrimaryKeyConstraint("order_id", "courier_id"),
    )

    # Обратные связи (по желанию)
    order: Mapped["Order"] = relationship("Order", back_populates="assignments")
    courier: Mapped["Courier"] = relationship("Courier", back_populates="assignments")
