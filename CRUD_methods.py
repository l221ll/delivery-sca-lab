from fastapi import HTTPException # type: ignore
from sqlalchemy.orm import Session # type: ignore
from data.courier import Courier
from data.courier_working_hours import  CourierWorkingHours
from data.courier_region import CourierRegion
from datetime import datetime as dt
from typing import Dict, Any
from data.order import Order
from data.order_delivery_hours import OrderDeliveryHours
from data.order_assignment import OrderAssignment
import logging

def create_courier(db: Session, courier_data: Dict[str, Any]):

    courier_id = courier_data.get("courier_id")
    if courier_id is None:
        raise ValueError("Missing required field: courier_id")

    if db.query(Courier).filter(Courier.id == courier_data["courier_id"]).first():
        raise HTTPException(status_code=400, detail=f"Courier {courier_data['courier_id']} already exists")
    courier_params = {
        "id": courier_id,
        "type": courier_data.get("courier_type"),
        "earnings": courier_data.get("earnings", 0),
        "regions": [CourierRegion(region=region) for region in courier_data.get("regions", [])],
        "working_hours": [
            CourierWorkingHours(
                start_time=dt.strptime(wh.split("-")[0], "%H:%M").time(),
                end_time=dt.strptime(wh.split("-")[1], "%H:%M").time()
            )
            for wh in courier_data.get("working_hours", [])
            if "-" in wh
        ]
    }

    # Проверка обязательных полей
    if None in [courier_params["type"], courier_params["regions"], courier_params["working_hours"]]:
        raise ValueError("Missing required fields")

    db_courier = Courier(**courier_params)
    db.add(db_courier)
    db.commit()
    db.refresh(db_courier)
    return db_courier

def update_courier(db: Session, courier_id: int, courier_type: str, regions: str, working_hours: str, earnings: int):
    from data.courier import Courier
    from data.courier_region import CourierRegion
    from data.courier_working_hours import CourierWorkingHours

    courier = db.query(Courier).filter(Courier.id == courier_id).first()
    if not courier:
        return None

    courier.type = courier_type
    courier.earnings = earnings
    courier.regions.clear()
    courier.working_hours.clear()

    courier.regions = [CourierRegion(region=int(r.strip())) for r in regions.split(",")]
    courier.working_hours = [
        CourierWorkingHours(
            start_time=dt.strptime(t.split("-")[0].strip(), "%H:%M").time(),
            end_time=dt.strptime(t.split("-")[1].strip(), "%H:%M").time()
        )
        for t in working_hours.split(",")
    ]

    db.commit()
    return courier


def get_courier(db: Session, courier_id: int):
    return db.query(Courier).filter(Courier.id == courier_id).first()

def get_all_courier(db: Session):
    return db.query(Courier).all()

def create_order(db: Session, order_data: dict):
    order = Order(
        weight=order_data["weight"],
        region=order_data["region"],
        delivery_hours=[
            OrderDeliveryHours(
                start_time=dt.strptime(interval.split("-")[0], "%H:%M").time(),
                end_time=dt.strptime(interval.split("-")[1], "%H:%M").time()
            )
            for interval in order_data["delivery_hours"]
        ]
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order

def get_order(db: Session, order_id: int):
    return db.query(Order).filter(Order.id == order_id).first()

def get_all_orders(db: Session):
    return db.query(Order).all()

def delete_order(db: Session, order_id: int):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        return None
    db.delete(order)
    db.commit()
    return order


def update_order(db: Session, order_id: int, weight: float, region: int, delivery_hours: str, status: str):
    from data.order import Order
    from data.order_assignment import OrderAssignment
    from datetime import datetime
    
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        return None

    order.weight = weight
    order.region = region

    prev_status = order.status
    order.status = status

    order.delivery_hours.clear()

    for time_range in delivery_hours.split(","):
        time_range = time_range.strip()
        if "-" not in time_range:
            continue  # или обработка ошибки

        start, end = time_range.split("-")
        start = start.strip()
        end = end.strip()

        # Пробуем разные форматы времени
        try:
            start_time = datetime.strptime(start, "%H:%M").time()
            end_time = datetime.strptime(end, "%H:%M").time()
        except ValueError:
            try:
                start_time = datetime.strptime(start, "%H:%M:%S").time()
                end_time = datetime.strptime(end, "%H:%M:%S").time()
            except ValueError as e:
                raise ValueError(f"Invalid time format: {time_range}. Expected HH:MM or HH:MM:SS") from e

        order.delivery_hours.append(OrderDeliveryHours(
            start_time=start_time,
            end_time=end_time
        ))
    # Если статус изменился на completed - записываем complete_time в OrderAssignment
    if status == "completed":
        assignment = db.query(OrderAssignment).filter(
            OrderAssignment.order_id == order.id,
            OrderAssignment.courier_id == order.courier_id
        ).first()
        if assignment:
            assignment.complete_time = dt.utcnow()
            db.commit()
            # После этого можно пересчитать рейтинг курьера
            update_courier_rating(db, order.courier_id)

    db.commit()
    return order


def update_courier_rating(db: Session, courier_id: int | None):
    # Получить все завершённые назначения курьера
    assignments = db.query(OrderAssignment).filter(
        OrderAssignment.courier_id == courier_id,
        OrderAssignment.complete_time != None
    ).all()
    if not assignments:
        return

    # Формула рейтинга: чем быстрее, тем выше рейтинг
    scores = []
    for a in assignments:
        if a.complete_time and a.assign_time:
            duration = abs((a.complete_time - a.assign_time).total_seconds()) / 60
            score = 1000 / (duration + 1)
            scores.append(score)
    avg_rating = sum(scores) / len(scores) if scores else 0

    courier = db.query(Courier).filter(Courier.id == courier_id).first()
    if courier:
        courier.rating = round(avg_rating, 2)
        db.commit()

def get_courier_order_count(db: Session, courier_id: int) -> int:
    return db.query(OrderAssignment).filter(OrderAssignment.courier_id == courier_id).count()
