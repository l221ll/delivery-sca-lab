from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, time
class CourierCreate(BaseModel):
    courier_id: int
    courier_type: str
    regions: List[int]
    working_hours: List[str]
    earnings: Optional[int] = 0

class OrderCreate(BaseModel):
    weight: float
    region: int
    delivery_hours: List[str]

class OrderResponse(BaseModel):
    id: int
    weight: float
    region: int
    status: str
    courier_id: Optional[int]
    assign_time: Optional[datetime]
    complete_time: Optional[datetime]

    class Config:
        orm_mode = True

class RegionSchema(BaseModel):
    region: int

    class Config:
        orm_mode = True

class WorkingHourSchema(BaseModel):
    start_time: time
    end_time: time

    class Config:
        orm_mode = True

class CourierResponse(BaseModel):
    id: int
    type: str
    earnings: int
    regions: List[RegionSchema]
    working_hours: List[WorkingHourSchema]

    class Config:
        orm_mode = True