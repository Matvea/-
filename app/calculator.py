from decimal import Decimal

from sqlalchemy.orm import Session

from app.models import Currency, ExchangeRate


def get_exchange_rate(
    db: Session,
    from_code: str,
    to_code: str
):
    base_currency = (
        db.query(Currency)
        .filter(Currency.code == from_code.upper())
        .first()
    )

    target_currency = (
        db.query(Currency)
        .filter(Currency.code == to_code.upper())
        .first()
    )

    if not base_currency or not target_currency:
        return None

    direct_rate = (
        db.query(ExchangeRate)
        .filter(
            ExchangeRate.base_currency_id == base_currency.id,
            ExchangeRate.target_currency_id == target_currency.id
        )
        .first()
    )

    if direct_rate:
        return Decimal(direct_rate.rate)

    reverse_rate = (
        db.query(ExchangeRate)
        .filter(
            ExchangeRate.base_currency_id == target_currency.id,
            ExchangeRate.target_currency_id == base_currency.id
        )
        .first()
    )

    if reverse_rate:
        return Decimal("1") / Decimal(reverse_rate.rate)

    if from_code.upper() != "USD" and to_code.upper() != "USD":

        rate_to_usd = get_exchange_rate(
            db,
            from_code,
            "USD"
        )

        rate_from_usd = get_exchange_rate(
            db,
            "USD",
            to_code
        )

        if rate_to_usd and rate_from_usd:
            return rate_to_usd * rate_from_usd

    return None


def convert_currency(
    db: Session,
    from_code: str,
    to_code: str,
    amount: Decimal
):
    rate = get_exchange_rate(
        db,
        from_code,
        to_code
    )

    if not rate:
        return None

    converted_amount = amount * rate

    return {
        "from_currency": from_code,
        "to_currency": to_code,
        "amount": amount,
        "converted_amount": converted_amount,
        "rate": rate
    }