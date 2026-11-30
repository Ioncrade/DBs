FROM ghcr.io/astral-sh/uv:0.11.14 AS uv

FROM python:3.14-slim-bookworm AS runtime

COPY --from=uv /uv /uvx /usr/local/bin/

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:$PATH"

RUN groupadd --system --gid 10001 app \
    && useradd --system \
        --uid 10001 \
        --gid app \
        --home-dir /app \
        app

WORKDIR /app

COPY pyproject.toml uv.lock ./

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync \
        --frozen \
        --no-dev \
        --no-install-project

COPY --chown=app:app main.py ./
COPY --chown=app:app database ./database
COPY --chown=app:app dependencies ./dependencies
COPY --chown=app:app models ./models
COPY --chown=app:app routes ./routes
COPY --chown=app:app schemas ./schemas
COPY --chown=app:app security ./security
COPY --chown=app:app services ./services
COPY --chown=app:app worker ./worker

RUN python -m compileall -q \
    main.py \
    database \
    dependencies \
    models \
    routes \
    schemas \
    security \
    services \
    worker

USER app

EXPOSE 8000

HEALTHCHECK \
    --interval=30s \
    --timeout=5s \
    --start-period=20s \
    --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3).read()"]

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
