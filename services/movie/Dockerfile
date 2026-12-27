FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd --system app && \
    useradd --system --gid app --create-home app

COPY --chown=app:app app/ ./app/

USER app

EXPOSE 5001

CMD ["gunicorn", "--bind=0.0.0.0:5001", "--workers=2", "--access-logfile=-", "--error-logfile=-", "app:create_app()"]
