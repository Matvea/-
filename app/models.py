from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    ForeignKey
)
from sqlalchemy.orm import relationship

from app.database import Base


class Currency(Base):
    __tablename__ = "currencies"

    id = Column(Integer, primary_key=True, index=True)

    code = Column(String(3), unique=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    sign = Column(String(10), nullable=False)

    base_rates = relationship(
        "ExchangeRate",
        foreign_keys="ExchangeRate.base_currency_id",
        back_populates="base_currency"
    )

    target_rates = relationship(
        "ExchangeRate",
        foreign_keys="ExchangeRate.target_currency_id",
        back_populates="target_currency"
    )


class ExchangeRate(Base):
    __tablename__ = "exchange_rates"

    id = Column(Integer, primary_key=True, index=True)

    base_currency_id = Column(
        Integer,
        ForeignKey("currencies.id"),
        nullable=False
    )

    target_currency_id = Column(
        Integer,
        ForeignKey("currencies.id"),
        nullable=False
    )

    rate = Column(
        Numeric(10, 4),
        nullable=False
    )

    base_currency = relationship(
        "Currency",
        foreign_keys=[base_currency_id],
        back_populates="base_rates"
    )

    target_currency = relationship(
        "Currency",
        foreign_keys=[target_currency_id],
        back_populates="target_rates"
    )