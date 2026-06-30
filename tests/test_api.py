from app.database import Base
from .conftest import TestingSessionLocal

AUTH = ("Admin_1", "123456")


def test_root(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Currency Exchange API works!"
    }


def test_create_currency(client):
    response = client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "USD",
            "full_name": "US Dollar",
            "sign": "$"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["code"] == "USD"
    assert data["full_name"] == "US Dollar"


def test_get_currency(client):
    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "EUR",
            "full_name": "Euro",
            "sign": "€"
        }
    )

    response = client.get("/currencies/EUR")

    assert response.status_code == 200
    assert response.json()["code"] == "EUR"

def test_get_currencies(client):
    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "USD",
            "full_name": "US Dollar",
            "sign": "$"
        }
    )

    response = client.get("/currencies")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["code"] == "USD"

def test_create_duplicate_currency(client):
    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "USD",
            "full_name": "US Dollar",
            "sign": "$"
        }
    )

    response = client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "USD",
            "full_name": "US Dollar",
            "sign": "$"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Currency already exists"

def test_get_unknown_currency(client):
    response = client.get("/currencies/AAA")

    assert response.status_code == 404
    assert response.json()["detail"] == "Currency not found"

def test_create_exchange_rate(client):
    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "USD",
            "full_name": "US Dollar",
            "sign": "$"
        }
    )

    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "RUB",
            "full_name": "Russian Ruble",
            "sign": "₽"
        }
    )

    response = client.post(
        "/exchangeRates",
        auth=AUTH,
        json={
            "base_currency_code": "USD",
            "target_currency_code": "RUB",
            "rate": 90.5
        }
    )

    assert response.status_code == 200
    assert response.json()["rate"] == 90.5

def test_get_exchange_rates(client):
    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "USD",
            "full_name": "US Dollar",
            "sign": "$"
        }
    )

    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "RUB",
            "full_name": "Russian Ruble",
            "sign": "₽"
        }
    )

    client.post(
        "/exchangeRates",
        auth=AUTH,
        json={
            "base_currency_code": "USD",
            "target_currency_code": "RUB",
            "rate": 90.5
        }
    )

    response = client.get("/exchangeRates")

    assert response.status_code == 200
    assert len(response.json()) == 1

def test_get_exchange_rate_by_pair(client):
    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "USD",
            "full_name": "US Dollar",
            "sign": "$"
        }
    )

    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "RUB",
            "full_name": "Russian Ruble",
            "sign": "₽"
        }
    )

    client.post(
        "/exchangeRates",
        auth=AUTH,
        json={
            "base_currency_code": "USD",
            "target_currency_code": "RUB",
            "rate": 90.5
        }
    )

    response = client.get("/exchangeRates/USDRUB")

    assert response.status_code == 200
    assert response.json()["rate"] == 90.5

def test_patch_exchange_rate(client):
    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "USD",
            "full_name": "US Dollar",
            "sign": "$"
        }
    )

    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "RUB",
            "full_name": "Russian Ruble",
            "sign": "₽"
        }
    )

    client.post(
        "/exchangeRates",
        auth=AUTH,
        json={
            "base_currency_code": "USD",
            "target_currency_code": "RUB",
            "rate": 90.5
        }
    )

    response = client.patch(
        "/exchangeRates/USDRUB",
        auth=AUTH,
        json={
            "rate": 95.0
        }
    )

    assert response.status_code == 200
    assert response.json()["rate"] == 95.0

def test_get_updated_exchange_rate(client):
    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "USD",
            "full_name": "US Dollar",
            "sign": "$"
        }
    )

    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "RUB",
            "full_name": "Russian Ruble",
            "sign": "₽"
        }
    )

    client.post(
        "/exchangeRates",
        auth=AUTH,
        json={
            "base_currency_code": "USD",
            "target_currency_code": "RUB",
            "rate": 90.5
        }
    )

    client.patch(
        "/exchangeRates/USDRUB",
        auth=AUTH,
        json={
            "rate": 95.0
        }
    )

    response = client.get("/exchangeRates/USDRUB")

    assert response.status_code == 200
    assert response.json()["rate"] == 95.0

def test_get_unknown_exchange_rate(client):
    response = client.get("/exchangeRates/USDRUB")

    assert response.status_code == 404
    assert response.json()["detail"] == "Currency not found"

def test_invalid_pair_length(client):
    response = client.get("/exchangeRates/USD")

    assert response.status_code == 400
    assert response.json()["detail"] == "Currency pair must contain 6 letters"

def test_patch_unknown_exchange_rate(client):
    response = client.patch(
        "/exchangeRates/USDRUB",
        auth=AUTH,
        json={
            "rate": 100
        }
    )

    assert response.status_code == 404

def test_create_exchange_rate_without_currencies(client):
    response = client.post(
        "/exchangeRates",
        auth=AUTH,
        json={
            "base_currency_code": "USD",
            "target_currency_code": "RUB",
            "rate": 90.5
        }
    )

    assert response.status_code == 404

def test_exchange_usd_to_rub(client):
    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "USD",
            "full_name": "US Dollar",
            "sign": "$"
        }
    )

    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "RUB",
            "full_name": "Russian Ruble",
            "sign": "₽"
        }
    )

    client.post(
        "/exchangeRates",
        auth=AUTH,
        json={
            "base_currency_code": "USD",
            "target_currency_code": "RUB",
            "rate": 90
        }
    )

    response = client.get(
        "/exchange?from_currency=USD&to_currency=RUB&amount=10"
    )

    assert response.status_code == 200
    assert response.json()["converted_amount"] == 900

def test_exchange_rub_to_usd(client):
    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "USD",
            "full_name": "US Dollar",
            "sign": "$"
        }
    )

    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "RUB",
            "full_name": "Russian Ruble",
            "sign": "₽"
        }
    )

    client.post(
        "/exchangeRates",
        auth=AUTH,
        json={
            "base_currency_code": "USD",
            "target_currency_code": "RUB",
            "rate": 100
        }
    )

    response = client.get(
        "/exchange?from_currency=RUB&to_currency=USD&amount=1000"
    )

    assert response.status_code == 200
    assert response.json()["converted_amount"] == 10

def test_exchange_cross_rate(client):
    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "USD",
            "full_name": "US Dollar",
            "sign": "$"
        }
    )

    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "EUR",
            "full_name": "Euro",
            "sign": "€"
        }
    )

    client.post(
        "/currencies",
        auth=AUTH,
        json={
            "code": "RUB",
            "full_name": "Russian Ruble",
            "sign": "₽"
        }
    )

    client.post(
        "/exchangeRates",
        auth=AUTH,
        json={
            "base_currency_code": "EUR",
            "target_currency_code": "USD",
            "rate": 1.2
        }
    )

    client.post(
        "/exchangeRates",
        auth=AUTH,
        json={
            "base_currency_code": "USD",
            "target_currency_code": "RUB",
            "rate": 100
        }
    )

    response = client.get(
        "/exchange?from_currency=EUR&to_currency=RUB&amount=10"
    )

    assert response.status_code == 200
    assert response.json()["converted_amount"] == 1200

def test_exchange_without_rate(client):
    response = client.get(
        "/exchange?from_currency=USD&to_currency=RUB&amount=100"
    )

    assert response.status_code == 404