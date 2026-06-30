from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import crud, schemas
from app.calculator import convert_currency
from app.auth import verify_admin

router = APIRouter()

@router.get("/currencies")
def get_currencies(db: Session = Depends(get_db)):
    return crud.get_all_currencies(db)

@router.post("/currencies")
def create_currency(
    currency: schemas.CurrencyCreate,
    db: Session = Depends(get_db),
    _: str = Depends(verify_admin)
):   
    existing_currency = crud.get_currency_by_code(
        db,
        currency.code
    )

    if existing_currency:
        raise HTTPException(
            status_code=400,
            detail="Currency already exists"
        )

    return crud.create_currency(
        db,
        currency
    )


@router.get("/currencies/{code}")
def get_currency(
    code: str,
    db: Session = Depends(get_db)
):
    currency = crud.get_currency_by_code(
        db,
        code
    )

    if not currency:
        raise HTTPException(
            status_code=404,
            detail="Currency not found"
        )

    return currency

@router.get("/exchangeRates")
def get_exchange_rates(
    db: Session = Depends(get_db)
):
    return crud.get_all_exchange_rates(db)


@router.post("/exchangeRates")
def create_exchange_rate(
    exchange_rate: schemas.ExchangeRateCreate,
    db: Session = Depends(get_db),
    _: str = Depends(verify_admin)
):
    base_currency = crud.get_currency_by_code(
        db,
        exchange_rate.base_currency_code
    )

    if not base_currency:
        raise HTTPException(
            status_code=404,
            detail="Base currency not found"
        )

    target_currency = crud.get_currency_by_code(
        db,
        exchange_rate.target_currency_code
    )

    if not target_currency:
        raise HTTPException(
            status_code=404,
            detail="Target currency not found"
        )

    existing_rate = crud.get_exchange_rate_by_pair(
        db,
        base_currency.id,
        target_currency.id
    )

    if existing_rate:
        raise HTTPException(
            status_code=400,
            detail="Exchange rate already exists"
        )

    return crud.create_exchange_rate(
        db,
        base_currency,
        target_currency,
        exchange_rate
    )

@router.get("/exchange")
def exchange_currency(
    from_currency: str,
    to_currency: str,
    amount: Decimal,
    db: Session = Depends(get_db)
):
    result = convert_currency(
        db,
        from_currency,
        to_currency,
        amount
    )

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Exchange rate not found"
        )

    return result

@router.get("/exchangeRates/{pair}")
def get_exchange_rate(
    pair: str,
    db: Session = Depends(get_db)
):
    if len(pair) != 6:
        raise HTTPException(
            status_code=400,
            detail="Currency pair must contain 6 letters"
        )

    base_code = pair[:3]
    target_code = pair[3:]

    base_currency = crud.get_currency_by_code(
        db,
        base_code
    )

    target_currency = crud.get_currency_by_code(
        db,
        target_code
    )

    if not base_currency or not target_currency:
        raise HTTPException(
            status_code=404,
            detail="Currency not found"
        )

    exchange_rate = crud.get_exchange_rate_by_pair(
        db,
        base_currency.id,
        target_currency.id
    )

    if not exchange_rate:
        raise HTTPException(
            status_code=404,
            detail="Exchange rate not found"
        )

    return exchange_rate

@router.patch("/exchangeRates/{pair}")
def update_exchange_rate(
    pair: str,
    exchange_rate_data: schemas.ExchangeRateUpdate,
    db: Session = Depends(get_db),
    _: str = Depends(verify_admin)
):
    if len(pair) != 6:
        raise HTTPException(
            status_code=400,
            detail="Currency pair must contain 6 letters"
        )

    base_code = pair[:3]
    target_code = pair[3:]

    base_currency = crud.get_currency_by_code(
        db,
        base_code
    )

    target_currency = crud.get_currency_by_code(
        db,
        target_code
    )

    if not base_currency or not target_currency:
        raise HTTPException(
            status_code=404,
            detail="Currency not found"
        )

    exchange_rate = crud.get_exchange_rate_by_pair(
        db,
        base_currency.id,
        target_currency.id
    )

    if not exchange_rate:
        raise HTTPException(
            status_code=404,
            detail="Exchange rate not found"
        )

    return crud.update_exchange_rate(
        db,
        exchange_rate,
        exchange_rate_data.rate
    )