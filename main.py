import datetime
from datetime import datetime as dt

from fastapi import FastAPI, Depends, HTTPException, Request, Form # type: ignore
from starlette.responses import HTMLResponse # type: ignore
from fastapi.responses import RedirectResponse # type: ignore
from fastapi.templating import Jinja2Templates # type: ignore
from fastapi.responses import HTMLResponse # type: ignore
from fastapi.staticfiles import StaticFiles # type: ignore

from data.courier_region import CourierRegion
from data.courier_working_hours import CourierWorkingHours

from db_session import SessionLocal
from sqlalchemy.orm import Session # type: ignore
from data.courier import Courier
from CRUD_methods import get_courier, get_all_courier
from db_session import init_db
from CRUD_methods import create_courier
from schema.schma import CourierCreate

from data.base import Base
from data.order import Order
from data.order_assignment import OrderAssignment
from db_session import engine
from CRUD_methods import update_order, update_courier

from schema.schma import OrderCreate, OrderResponse, CourierResponse
from CRUD_methods import create_order, get_order, get_all_orders, delete_order
from typing import List
Base.metadata.create_all(bind=engine)
init_db()

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# uvicorn main:app --reload
@app.get("/couriers/new", response_class=HTMLResponse)
def show_courier_form(request: Request):
    return templates.TemplateResponse("courier_site.html", {"request": request})

@app.post("/couriers/create")
def create_courier_from_form(
    courier_id: int = Form(...),
    courier_type: str = Form(...),
    regions: str = Form(...),
    working_hours: str = Form(...),
    db: Session = Depends(get_db)
):
    data = {
        "courier_id": courier_id,
        "courier_type": courier_type,
        "regions": [int(r.strip()) for r in regions.split(",")],
        "working_hours": [w.strip() for w in working_hours.split(",")]
    }
    create_courier(db, data)
    return RedirectResponse(url="/couriers/view", status_code=303)



@app.get("/couriers/", response_model=List[CourierResponse])
def read_all_courier(db: Session = Depends(get_db)):
    return get_all_courier(db)

@app.get("/couriers/view", response_class=HTMLResponse)
def view_couriers(request: Request, db: Session = Depends(get_db)):
    couriers = get_all_courier(db)
    orders_count = {c.id: get_courier_order_count(db, c.id) for c in couriers}
    return templates.TemplateResponse("couriers.html", {
        "request": request,
        "couriers": couriers,
        "orders_count": orders_count
    })

@app.post("/couriers/")
def add_courier(courier_data: CourierCreate, db: Session = Depends(get_db)):
    return create_courier(db, courier_data.dict())



#@app.post("/couriers/delete/{courier_id}")
def delete_courier(courier_id: int, db: Session = Depends(get_db)):
    courier = get_courier(db, courier_id)
    if courier:
        db.delete(courier)
        db.commit()
    return RedirectResponse(url="/couriers/view", status_code=303)

@app.get("/couriers/update/{courier_id}", response_class=HTMLResponse)
def show_edit_courier_form(request: Request, courier_id: int, db: Session = Depends(get_db)):
    courier = get_courier(db, courier_id)
    if not courier:
        raise HTTPException(status_code=404, detail="Courier not found")

    regions_str = ", ".join(str(r.region) for r in courier.regions)
    working_hours_str = ", ".join(f"{wh.start_time}-{wh.end_time}" for wh in courier.working_hours)

    return templates.TemplateResponse("edit_courier.html", {
        "request": request,
        "courier": courier,
        "regions_str": regions_str,
        "working_hours_str": working_hours_str
    })

@app.post("/couriers/update/{courier_id}")
def update_courier_form(
    courier_id: int,
    courier_type: str = Form(...),
    regions: str = Form(...),
    working_hours: str = Form(...),
    earnings: int = Form(...),
    db: Session = Depends(get_db)
):
    courier = update_courier(db, courier_id, courier_type, regions, working_hours, earnings)
    if not courier:
        raise HTTPException(status_code=404, detail="Courier not found")

    return RedirectResponse(url="/couriers/view", status_code=303)


# Он должен быть ниже
@app.get("/couriers/{courier_id}")
def read_courier(courier_id: int, db: Session = Depends(get_db)):
    return get_courier(db, courier_id)



@app.post("/orders/", response_model=OrderResponse)
def add_order(order_data: OrderCreate, db: Session = Depends(get_db)):
    return create_order(db, order_data.dict())

@app.get("/orders/view", response_class=HTMLResponse)
def view_orders(request: Request, db: Session = Depends(get_db)):
    orders = get_all_orders(db)
    return templates.TemplateResponse("orders.html", {"request": request, "orders": orders})

@app.get("/orders/new", response_class=HTMLResponse)
def show_order_form(request: Request):
    return templates.TemplateResponse("order_site.html", {"request": request})

@app.post("/orders/create")
def create_order_from_form(
    weight: float = Form(...),
    region: int = Form(...),
    delivery_hours: str = Form(...),
    db: Session = Depends(get_db)
):
    data = {
        "weight": weight,
        "region": region,
        "delivery_hours": [h.strip() for h in delivery_hours.split(",")]
    }
    create_order(db, data)
    return RedirectResponse(url="/orders/view", status_code=303)


@app.get("/orders/update/{order_id}")
async def show_edit_order_form(request: Request, order_id: int, db: Session = Depends(get_db)):
    order = get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    delivery_hours_str = ", ".join(
        f"{wh.start_time}-{wh.end_time}"
        for wh in order.delivery_hours
    )

    return templates.TemplateResponse(
        "edit_order.html",
        {
            "request": request,
            "order": order,
            "delivery_hours_str": delivery_hours_str
        }
    )
@app.post("/orders/update/{order_id}")
def update_order_form(
    order_id: int,
    weight: float = Form(...),
    region: int = Form(...),
    delivery_hours: str = Form(...),
    status: str = Form(...),
    db: Session = Depends(get_db)
):
    #delivery_hours_list = [h.strip() for h in delivery_hours.split(",")]
    
    order = update_order(db, order_id, weight, region, delivery_hours, status)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return RedirectResponse(url="/orders/view", status_code=303)


#@app.post("/orders/delete/{order_id}")
def delete_order_from_site(order_id: int, db: Session = Depends(get_db)):
    order = get_order(db, order_id)
    if order:
        db.delete(order)
        db.commit()
    return RedirectResponse(url="/orders/view", status_code=303)


@app.get("/orders/{order_id}", response_model=OrderResponse)
def read_order(order_id: int, db: Session = Depends(get_db)):
    order = get_order(db, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.get("/orders/", response_model=List[OrderResponse])
def list_orders(db: Session = Depends(get_db)):
    return get_all_orders(db)

#@app.delete("/orders/{order_id}", response_model=OrderResponse)
def remove_order(order_id: int, db: Session = Depends(get_db)):
    order = delete_order(db, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.get("/assign", response_class=HTMLResponse)
def show_assign_form(request: Request, db: Session = Depends(get_db)):
    couriers = get_all_courier(db)
    orders = db.query(Order).filter(Order.status == "pending").all()
    return templates.TemplateResponse("assign_order.html", {
        "request": request,
        "couriers": couriers,
        "orders": orders
    })
WEIGHT_LIMITS = {
    "foot": 10,
    "bike": 15,
    "car": 50
}


@app.post("/assign", response_class=HTMLResponse)
def assign_order(
        request: Request,
        courier_id: int = Form(...),
        order_id: int = Form(...),
        db: Session = Depends(get_db)
):
    couriers = get_all_courier(db)
    orders = db.query(Order).filter(Order.status == "pending").all()

    order = get_order(db, order_id)
    courier = get_courier(db, courier_id)

    if not order or not courier:
        return templates.TemplateResponse("assign_order.html", {
            "request": request,
            "couriers": couriers,
            "orders": orders,
            "error": "Курьер или заказ не найден"
        })

    if order.status != "pending":
        return templates.TemplateResponse("assign_order.html", {
            "request": request,
            "couriers": couriers,
            "orders": orders,
            "error": "Заказ уже назначен"
        })

    if order.weight > WEIGHT_LIMITS.get(courier.type, 0):
        return templates.TemplateResponse("assign_order.html", {
            "request": request,
            "couriers": couriers,
            "orders": orders,
            "error": f"Вес заказа превышает лимит для курьера ({WEIGHT_LIMITS[courier.type]} кг)"
        })

    if order.region not in [r.region for r in courier.regions]:
        return templates.TemplateResponse("assign_order.html", {
            "request": request,
            "couriers": couriers,
            "orders": orders,
            "error": "Курьер не работает в этом регионе"
        })

    order.status = "assigned"
    order.courier_id = courier.id
    order.assign_time = dt.now()

    assignment = OrderAssignment(
        order_id=order.id,
        courier_id=courier.id,
        assign_time=order.assign_time
    )

    db.add(assignment)
    db.commit()

    return RedirectResponse(url="/orders/view", status_code=303)

def get_courier_order_count(db: Session, courier_id: int) -> int:
    return db.query(OrderAssignment).filter(OrderAssignment.courier_id == courier_id).count()