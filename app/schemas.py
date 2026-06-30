from decimal import Decimal
from pydantic import BaseModel


class CurrencyCreate(BaseModel):
    code: str
    full_name: str
    sign: str


class CurrencyResponse(CurrencyCreate):
    id: int

    class Config:
        from_attributes = True


class ExchangeRateCreate(BaseModel):
    base_currency_code: str
    target_currency_code: str
    rate: Decimal


class ExchangeRateUpdate(BaseModel):
    rate: Decimal


class ExchangeRateResponse(BaseModel):
    id: int
    rate: Decimal

    class Config:
        from_attributes = True


class ExchangeRequest(BaseModel):
    from_currency: str
    to_currency: str
    amount: Decimal


class ExchangeResponse(BaseModel):
    from_currency: str
    to_currency: str
    amount: Decimal
    converted_amount: Decimal
    rate: Decimal