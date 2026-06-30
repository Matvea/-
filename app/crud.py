from decimal import Decimal
from typing import List, Optional

from sqlalchemy.orm import Session

from app.models import Currency, ExchangeRate
from app.schemas import CurrencyCreate, ExchangeRateCreate


# ========== Валюты (Currencies) ==========

def get_all_currencies(db: Session) -> List[Currency]:
    """
    Получить список всех валют.
    """
    return db.query(Currency).order_by(Currency.code).all()


def get_currency_by_code(
    db: Session,
    code: str
) -> Optional[Currency]:
    """
    Найти валюту по её коду (USD, EUR и т.д.).
    """
    return (
        db.query(Currency)
        .filter(Currency.code == code.upper())
        .first()
    )


def create_currency(
    db: Session,
    currency_data: CurrencyCreate
) -> Currency:
    """
    Создать новую валюту.
    """
    db_currency = Currency(
        code=currency_data.code.upper(),
        full_name=currency_data.full_name,
        sign=currency_data.sign
    )

    db.add(db_currency)
    db.commit()
    db.refresh(db_currency)

    return db_currency
# ========== Курсы обмена (Exchange Rates) ==========

def get_all_exchange_rates(
    db: Session
) -> List[ExchangeRate]:
    """
    Получить все курсы обмена.
    """
    return db.query(ExchangeRate).all()


def get_exchange_rate_by_pair(
    db: Session,
    base_currency_id: int,
    target_currency_id: int
) -> Optional[ExchangeRate]:
    """
    Найти курс по паре валют.
    """
    return (
        db.query(ExchangeRate)
        .filter(
            ExchangeRate.base_currency_id == base_currency_id,
            ExchangeRate.target_currency_id == target_currency_id
        )
        .first()
    )


def create_exchange_rate(
    db: Session,
    base_currency: Currency,
    target_currency: Currency,
    exchange_rate_data: ExchangeRateCreate
) -> ExchangeRate:

    db_rate = ExchangeRate(
        base_currency_id=base_currency.id,
        target_currency_id=target_currency.id,
        rate=exchange_rate_data.rate
    )

    db.add(db_rate)
    db.commit()
    db.refresh(db_rate)

    return db_rate


def update_exchange_rate(
    db: Session,
    exchange_rate: ExchangeRate,
    new_rate: Decimal
) -> ExchangeRate:

    exchange_rate.rate = new_rate

    db.commit()
    db.refresh(exchange_rate)

    return exchange_rate

