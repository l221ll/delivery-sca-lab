import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_create_courier_missing_param():
    # Нет courier_type
    response = client.post("/couriers/create", data={
        "courier_id": '1',
        "regions": "1,2",
        "working_hours": "09:00-18:00"
    })
    assert response.status_code == 422

def test_create_courier_single_region():
    response = client.post("/couriers/create", data={
        "courier_id": '16',
        "courier_type": "foot",
        "regions": "5",
        "working_hours": "09:00-18:00"
    })
    assert response.status_code in (200, 303)

def test_create_courier_wrong_type():
    response = client.post("/couriers/create", data={
        "courier_id": "abc",
        "courier_type": "foot",
        "regions": "1,2",
        "working_hours": "09:00-18:00"
    })
    assert response.status_code == 422

def test_create_order_palindrome_region():
    response = client.post("/orders/create", data={
        "weight": '2.5',
        "region": '121',
        "delivery_hours": "10:00-12:00"
    })
    assert response.status_code in (200, 303)

def test_create_order_missing_weight():
    response = client.post("/orders/create", data={
        "region": '1',
        "delivery_hours": "10:00-12:00"
    })
    assert response.status_code == 422

def test_create_order_wrong_weight_type():
    response = client.post("/orders/create", data={
        "weight": "heavy",
        "region": '1',
        "delivery_hours": "10:00-12:00"
    })
    assert response.status_code == 422

def test_create_order_single_delivery_hour():
    response = client.post("/orders/create", data={
        "weight": '1.0',
        "region": '2',
        "delivery_hours": "09:00-10:00"
    }),
    assert response.status_code in (200, 303)