from sqlalchemy.orm import DeclarativeBase
from datetime import time
from typing import List
from sqlalchemy import ForeignKey, String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base

class CourierWorkingHours(Base):
    __tablename__ = 'courier_working_hours'

    id: Mapped[int] = mapped_column(primary_key=True)
    courier_id: Mapped[int] = mapped_column(ForeignKey("couriers.id"))
    start_time: Mapped[time] = mapped_column()
    end_time: Mapped[time] = mapped_column()

    # Связь
    courier: Mapped["Courier"] = relationship(back_populates="working_hours")