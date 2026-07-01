# Руководство по развёртыванию Currency Exchange API

## Требования к серверу
- ОС: Ubuntu 20.04+ / Debian 11+ (или Windows Server 2019+)
- Python 3.9+
- 1 GB RAM (минимум), 2 GB RAM (рекомендуется)
- 10 GB свободного дискового пространства

## Вариант 1: Локальный запуск (разработка)
1. **Клонирование репозитория**
    ```bash
    git clone https://github.com/yourusername/currency-exchange.git
    cd currency-exchange
2. Создание виртуального окружения
    python -m venv venv
    source venv/bin/activate # Linux/Mac
    # venv\Scripts\activate # Windows
3. Установка зависимостей
    pip install -r requirements.txt
4. Запуск приложения
    uvicorn app.main:app --reload
5. Проверка
    Откройте браузер: http://127.0.0.1:8000/docs