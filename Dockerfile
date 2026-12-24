FROM python:3.12-slim

ENV PYTHONDONTWRITTENBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd --system app && \
    useradd --system --gid app --create-home app

COPY --chown=app:app app/ ./app/
COPY --chown=app:app migrations/ ./migrations/
COPY --chown=app:app docker/ ./docker/

RUN mkdir -p /app/instance && \
    chown -R app:app /app

USER app

EXPOSE 5000

ENTRYPOINT [ "/app/docker/entrypoint.sh" ]

CMD ["gunicorn", "--bind=0.0.0.0:5000", "--workers=2", "--access-logfile=-", "--error-logfile=-", "app:create_app()"]
