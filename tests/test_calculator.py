from decimal import Decimal

from app.calculator import convert_currency
from app.models import Currency, ExchangeRate

from .conftest import TestingSessionLocal


def test_convert_usd_to_rub():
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

    db.add(usd)
    db.add(rub)

    db.commit()

    db.refresh(usd)
    db.refresh(rub)

    rate = ExchangeRate(
        base_currency_id=usd.id,
        target_currency_id=rub.id,
        rate=Decimal("90.5")
    )

    db.add(rate)
    db.commit()

    result = convert_currency(
        db,
        "USD",
        "RUB",
        Decimal("100")
    )

    assert result["converted_amount"] == Decimal("9050.0")

    db.close()

def test_unknown_currency():
        
    db = TestingSessionLocal()

    result = convert_currency(
        db,
        "AAA",
        "BBB",
        Decimal("100")
    )

    assert result is None

    db.close()


def test_zero_amount():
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

    rate = ExchangeRate(
        base_currency_id=usd.id,
        target_currency_id=rub.id,
        rate=Decimal("90.5")
    )

    db.add(rate)
    db.commit()

    result = convert_currency(
        db,
        "USD",
        "RUB",
        Decimal("0")
    )

    assert result["converted_amount"] == Decimal("0.0")

    db.close()


def test_negative_amount():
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

    rate = ExchangeRate(
        base_currency_id=usd.id,
        target_currency_id=rub.id,
        rate=Decimal("90.5")
    )

    db.add(rate)
    db.commit()

    result = convert_currency(
        db,
        "USD",
        "RUB",
        Decimal("-10")
    )

    assert result["converted_amount"] == Decimal("-905.0")

    db.close()

def test_reverse_rate_rub_to_usd():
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

    db.add(
        ExchangeRate(
            base_currency_id=usd.id,
            target_currency_id=rub.id,
            rate=Decimal("100")
        )
    )

    db.commit()

    result = convert_currency(
        db,
        "RUB",
        "USD",
        Decimal("1000")
    )

    assert result["rate"] == Decimal("0.01")
    assert result["converted_amount"] == Decimal("10.00")

    db.close()


def test_cross_rate_eur_to_rub():
    db = TestingSessionLocal()

    usd = Currency(code="USD", full_name="US Dollar", sign="$")
    eur = Currency(code="EUR", full_name="Euro", sign="€")
    rub = Currency(code="RUB", full_name="Russian Ruble", sign="₽")

    db.add_all([usd, eur, rub])
    db.commit()

    db.refresh(usd)
    db.refresh(eur)
    db.refresh(rub)

    db.add_all([
        ExchangeRate(
            base_currency_id=eur.id,
            target_currency_id=usd.id,
            rate=Decimal("1.2")
        ),
        ExchangeRate(
            base_currency_id=usd.id,
            target_currency_id=rub.id,
            rate=Decimal("100")
        )
    ])

    db.commit()

    result = convert_currency(
        db,
        "EUR",
        "RUB",
        Decimal("10")
    )

    assert result["rate"] == Decimal("120.0")
    assert result["converted_amount"] == Decimal("1200.0")

    db.close()


def test_same_currency_without_rate():
    db = TestingSessionLocal()

    usd = Currency(
        code="USD",
        full_name="US Dollar",
        sign="$"
    )

    db.add(usd)
    db.commit()

    result = convert_currency(
        db,
        "USD",
        "USD",
        Decimal("100")
    )

    assert result is None

    db.close()


def test_unknown_exchange_rate():
    db = TestingSessionLocal()

    usd = Currency(
        code="USD",
        full_name="US Dollar",
        sign="$"
    )

    eur = Currency(
        code="EUR",
        full_name="Euro",
        sign="€"
    )

    db.add_all([usd, eur])
    db.commit()

    result = convert_currency(
        db,
        "USD",
        "EUR",
        Decimal("100")
    )

    assert result is None

    db.close()

def test_fractional_amount():
    db = TestingSessionLocal()

    usd = Currency(code="USD", full_name="US Dollar", sign="$")
    rub = Currency(code="RUB", full_name="Russian Ruble", sign="₽")

    db.add_all([usd, rub])
    db.commit()

    db.refresh(usd)
    db.refresh(rub)

    db.add(
        ExchangeRate(
            base_currency_id=usd.id,
            target_currency_id=rub.id,
            rate=Decimal("90")
        )
    )

    db.commit()

    result = convert_currency(
        db,
        "USD",
        "RUB",
        Decimal("1.5")
    )

    assert result["converted_amount"] == Decimal("135.0")

    db.close()

def test_large_amount():
    db = TestingSessionLocal()

    usd = Currency(code="USD", full_name="US Dollar", sign="$")
    rub = Currency(code="RUB", full_name="Russian Ruble", sign="₽")

    db.add_all([usd, rub])
    db.commit()

    db.refresh(usd)
    db.refresh(rub)

    db.add(
        ExchangeRate(
            base_currency_id=usd.id,
            target_currency_id=rub.id,
            rate=Decimal("90")
        )
    )

    db.commit()

    result = convert_currency(
        db,
        "USD",
        "RUB",
        Decimal("1000000")
    )

    assert result["converted_amount"] == Decimal("90000000")

    db.close()

def test_currency_code_case():
    db = TestingSessionLocal()

    usd = Currency(code="USD", full_name="US Dollar", sign="$")
    rub = Currency(code="RUB", full_name="Russian Ruble", sign="₽")

    db.add_all([usd, rub])
    db.commit()

    db.refresh(usd)
    db.refresh(rub)

    db.add(
        ExchangeRate(
            base_currency_id=usd.id,
            target_currency_id=rub.id,
            rate=Decimal("90")
        )
    )

    db.commit()

    result = convert_currency(
        db,
        "usd",
        "rub",
        Decimal("10")
    )

    assert result["converted_amount"] == Decimal("900")

    db.close()