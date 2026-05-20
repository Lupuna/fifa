FROM python:3.12-slim

COPY pyproject.toml poetry.lock /app/
COPY src /app/src

WORKDIR /app

ENV PYTHONPATH=/app/src

RUN pip install --no-cache-dir poetry==1.8.3 \
 && poetry config virtualenvs.create false \
 && poetry install --no-root --no-interaction --no-ansi --only main

WORKDIR /app/src

EXPOSE 8000
