# Образ сервісу бронювання аудиторій.

FROM python:3.12-slim

WORKDIR /app

# Конфігурація лише зі змінних оточення, .env в образ не копіюється.
# PYTHONPATH: код лежить у src/app і як пакет не встановлюється.
# APP_HOST=0.0.0.0: інакше сервіс недосяжний ззовні контейнера.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Залежності окремим шаром до коду: зміна src/ не перевстановлює пакети.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Процес працює від непривілейованого користувача, не від root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Та сама точка входу, що й у make run: хост і порт беруться з оточення.
EXPOSE 8000
CMD ["python", "-m", "app"]