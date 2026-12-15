FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

WORKDIR /app

# Скопіювати опис залежностей і поставити їх окремим шаром, щоб
# зміна коду не перезбирала весь образ.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Конфігурація має приходити зі змінних оточення, а не з файлу .env,
# запакованого в образ.
COPY src/ ./src/

# Процес усередині образу не повинен працювати від root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Додати EXPOSE і CMD, який піднімає uvicorn на 0.0.0.0.
EXPOSE 8000
CMD ["python", "-m", "app"]
