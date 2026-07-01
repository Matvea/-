"""
CRUD-операции для работы с БД.
Здесь только взаимодействие с базой данных, без бизнес-логики.
Бизнес-логика (конвертация) — в отдельном файле calculator.py.
"""

from decimal import Decimal
from typing import List, Optional

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Currency, ExchangeRate
from app.schemas import CurrencyCreate, ExchangeRateCreate


# ========== Валюты (Currencies) ==========
def get_all_currencies(db: Session, include_inactive: bool = False) -> List[Currency]:
    """
    Получить список всех валют.

    Args:
        db: Сессия БД
        include_inactive: Если True, возвращает все валюты (включая неактивные).
                          Если False, возвращает только активные.
    """
    query = db.query(Currency)

    if not include_inactive:
        query = query.filter(Currency.is_active == 1)

    return query.order_by(Currency.code).all()


def get_currency_by_code(
    db: Session, code: str, include_inactive: bool = False
) -> Optional[Currency]:
    """
    Найти валюту по её коду.

    Args:
        db: Сессия БД
        code: Код валюты (3 буквы)
        include_inactive: Если True, возвращает и неактивные валюты.
    """
    query = db.query(Currency).filter(Currency.code == code.upper())

    if not include_inactive:
        query = query.filter(Currency.is_active == 1)

    return query.first()


def deactivate_currency(db: Session, code: str) -> bool:
    """
    Деактивировать валюту (скрыть от API).

    Args:
        db: Сессия БД
        code: Код валюты

    Returns:
        bool: True, если валюта найдена и деактивирована.
    """
    currency = get_currency_by_code(db, code, include_inactive=True)

    if not currency:
        return False

    currency.is_active = 0
    db.commit()

    return True


def activate_currency(db: Session, code: str) -> bool:
    """
    Активировать валюту.
    """
    currency = get_currency_by_code(db, code, include_inactive=True)

    if not currency:
        return False

    currency.is_active = 1
    db.commit()

    return True


def get_currency_by_code(
    db: Session, code: str, include_inactive: bool = False
) -> Optional[Currency]:
    query = db.query(Currency).filter(Currency.code == code.upper())

    if not include_inactive:
        query = query.filter(Currency.is_active == 1)

    return query.first()


def create_currency(db: Session, currency_data: CurrencyCreate) -> Currency:
    """
    Создать новую валюту.
    Args:
    db: Сессия БД
    currency_data: Данные из POST-запроса (код, имя, символ)
    Returns:
    Currency: Созданная валюта (с присвоенным id)
    Raises:
    IntegrityError: Если валюта с таким кодом уже существует
    Example:
    new_currency = CurrencyCreate(code="GBP", full_name="British
    Pound", sign="£")
    created = create_currency(db, new_currency)
    print(created.id) # 4
    """
    # Преобразуем Pydantic-схему в SQLAlchemy-модель
    db_currency = Currency(
        code=currency_data.code.upper(),
        full_name=currency_data.full_name,
        sign=currency_data.sign,
    )

    db.add(db_currency)

    try:
        db.commit()
        # Пытаемся сохранить
        db.refresh(db_currency)  # Загружаем сгенерированный id из БД
    except IntegrityError:
        db.rollback()  # Откатываем изменения при ошибке
        raise

    # Пробрасываем исключение выше (для обработки в API)
    return db_currency


# ========== Курсы обмена (Exchange Rates) ==========


def get_all_exchange_rates(db: Session) -> List[ExchangeRate]:
    """
    Получить список всех курсов с подгруженными связанными валютами.
    Args:
        db: Сессия БД
    Returns:
        List[ExchangeRate]: Список курсов (каждый содержит base_currency и target_currency)
    Note:
        joinload() — это "жадная загрузка" (eager loading).
    Вместо N+1 запросов (сначала курсы, потом для каждого валюту) мы делаем один запрос с JOIN.
    """

    from sqlalchemy.orm import joinedload

    return (
        db.query(ExchangeRate)
        .options(
            joinedload(ExchangeRate.base_currency),
            joinedload(ExchangeRate.target_currency),
        )
        .all()
    )


def get_exchange_rate_by_pair(db, base_code, target_code):
    base = get_currency_by_code(db, base_code)
    target = get_currency_by_code(db, target_code)

    if not base or not target:
        return None

    return (
        db.query(ExchangeRate)
        .filter(
            ExchangeRate.base_currency_id == base.id,
            ExchangeRate.target_currency_id == target.id,
        )
        .first()
    )


def create_exchange_rate(db: Session, rate_data: ExchangeRateCreate) -> ExchangeRate:
    """
    Создать новый курс обмена.
    Args:
    db: Сессия БД
    rate_data: Данные из POST-запроса (коды валют и курс)
    Returns:
    ExchangeRate: Созданный курс
    Raises:
    ValueError: Если одна из валют не найдена
    IntegrityError: Если курс для такой пары уже существует
    """
    # Находим валюты по кодам
    base_currency = get_currency_by_code(db, rate_data.base_currency_code)
    target_currency = get_currency_by_code(db, rate_data.target_currency_code)
    if not base_currency:
        raise ValueError(f"Валюта {rate_data.base_currency_code} не найдена")
    if not target_currency:
        raise ValueError(f"Валюта {rate_data.target_currency_code} не найдена")
    # Создаём курс
    db_rate = ExchangeRate(
        base_currency_id=base_currency.id,
        target_currency_id=target_currency.id,
        rate=rate_data.rate,
    )

    db.add(db_rate)
    try:
        db.commit()
        db.refresh(db_rate)
        # Подгружаем связанные валюты для ответа
        db.refresh(db_rate, attribute_names=["base_currency", "target_currency"])
    except IntegrityError:
        db.rollback()
        raise

    return db_rate


def update_exchange_rate(
    db: Session, pair: str, new_rate: Decimal  # например "USDEUR"
) -> Optional[ExchangeRate]:
    """
    Обновить существующий курс.

    Args:
        db: Сессия БД
        pair: Строка из 6 символов (код1 + код2), например "USDEUR"
        new_rate: Новое значение курса
    Returns:
        Optional[ExchangeRate]: Обновлённый курс или None, если не найден
    """
    # Разбираем pair на два кода: первые 3 и последние 3 символа
    if len(pair) != 6:
        raise ValueError("Pair должен быть строкой из 6 символов (например, USDEUR)")

    base_code = pair[:3]
    # "USD"
    target_code = pair[3:]  # "EUR"
    # Находим курс
    rate = get_exchange_rate_by_pair(db, base_code, target_code)

    if not rate:
        return None
    # Обновляем курс
    rate.rate = new_rate
    db.commit()
    db.refresh(rate)
    return rate