from app import crud, schemas

from .conftest import TestingSessionLocal


def test_create_currency():
    db = TestingSessionLocal()

    currency = schemas.CurrencyCreate(
        code="USD",
        full_name="US Dollar",
        sign="$"
    )

    result = crud.create_currency(
        db,
        currency
    )

    assert result.code == "USD"
    assert result.full_name == "US Dollar"
    assert result.sign == "$"

    db.close()


def test_get_currency_by_code():
    db = TestingSessionLocal()

    currency = schemas.CurrencyCreate(
        code="EUR",
        full_name="Euro",
        sign="€"
    )

    crud.create_currency(
        db,
        currency
    )

    result = crud.get_currency_by_code(
        db,
        "EUR"
    )

    assert result is not None
    assert result.code == "EUR"

    db.close()


def test_get_all_currencies():
    db = TestingSessionLocal()

    crud.create_currency(
        db,
        schemas.CurrencyCreate(
            code="USD",
            full_name="US Dollar",
            sign="$"
        )
    )

    crud.create_currency(
        db,
        schemas.CurrencyCreate(
            code="EUR",
            full_name="Euro",
            sign="€"
        )
    )

    currencies = crud.get_all_currencies(db)

    assert len(currencies) == 2

    db.close()

from decimal import Decimal
from app.models import Currency


def test_create_exchange_rate():
    db = TestingSessionLocal()

    usd = Currency(
        code="USD",
        full_name="US Dollar",
        sign="$"
    )

    rub = Currency(
        code="RUB",
        full_name="Russian Ruble",
        sign="₽"
    )

    db.add_all([usd, rub])
    db.commit()

    db.refresh(usd)
    db.refresh(rub)

    exchange_rate = schemas.ExchangeRateCreate(
        base_currency_code="USD",
        target_currency_code="RUB",
        rate=Decimal("90.5")
    )

    result = crud.create_exchange_rate(
        db,
        usd,
        rub,
        exchange_rate
    )

    assert result.rate == Decimal("90.5")

    db.close()


def test_get_exchange_rate_by_pair():
    db = TestingSessionLocal()

    usd = Currency(code="USD", full_name="US Dollar", sign="$")
    rub = Currency(code="RUB", full_name="Russian Ruble", sign="₽")

    db.add_all([usd, rub])
    db.commit()

    db.refresh(usd)
    db.refresh(rub)

    exchange_rate = schemas.ExchangeRateCreate(
        base_currency_code="USD",
        target_currency_code="RUB",
        rate=Decimal("90.5")
    )

    crud.create_exchange_rate(
        db,
        usd,
        rub,
        exchange_rate
    )

    result = crud.get_exchange_rate_by_pair(
        db,
        usd.id,
        rub.id
    )

    assert result is not None
    assert result.rate == Decimal("90.5")

    db.close()


def test_get_all_exchange_rates():
    db = TestingSessionLocal()

    usd = Currency(code="USD", full_name="US Dollar", sign="$")
    rub = Currency(code="RUB", full_name="Russian Ruble", sign="₽")

    db.add_all([usd, rub])
    db.commit()

    db.refresh(usd)
    db.refresh(rub)

    crud.create_exchange_rate(
        db,
        usd,
        rub,
        schemas.ExchangeRateCreate(
            base_currency_code="USD",
            target_currency_code="RUB",
            rate=Decimal("90.5")
        )
    )

    rates = crud.get_all_exchange_rates(db)

    assert len(rates) == 1

    db.close()

def test_update_exchange_rate():
    db = TestingSessionLocal()

    usd = Currency(
        code="USD",
        full_name="US Dollar",
        sign="$"
    )

    rub = Currency(
        code="RUB",
        full_name="Russian Ruble",
        sign="₽"
    )

    db.add_all([usd, rub])
    db.commit()

    db.refresh(usd)
    db.refresh(rub)

    exchange_rate = crud.create_exchange_rate(
        db,
        usd,
        rub,
        schemas.ExchangeRateCreate(
            base_currency_code="USD",
            target_currency_code="RUB",
            rate=Decimal("90.5")
        )
    )

    updated = crud.update_exchange_rate(
        db,
        exchange_rate,
        Decimal("95.0")
    )

    assert updated.rate == Decimal("95.0")

    db.close()


def test_get_unknown_currency():
    db = TestingSessionLocal()

    result = crud.get_currency_by_code(
        db,
        "AAA"
    )

    assert result is None

    db.close()


def test_get_unknown_exchange_rate():
    db = TestingSessionLocal()

    usd = Currency(
        code="USD",
        full_name="US Dollar",
        sign="$"
    )

    rub = Currency(
        code="RUB",
        full_name="Russian Ruble",
        sign="₽"
    )

    db.add_all([usd, rub])
    db.commit()

    db.refresh(usd)
    db.refresh(rub)

    result = crud.get_exchange_rate_by_pair(
        db,
        usd.id,
        rub.id
    )

    assert result is None

    db.close()