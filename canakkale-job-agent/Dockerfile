# syntax=docker/dockerfile:1

# ---------------------------------------------------------------- 1. aşama: bağımlılıklar
FROM python:3.12-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:0.11.32 /uv /bin/uv

# Kurulacak ek paket grupları (virgülle): anthropic, openai, gemini, browser
ARG EXTRAS="anthropic"

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

# Önce yalnızca bağımlılıklar: kod değişince bu katman önbellekten gelir.
COPY pyproject.toml uv.lock README.md ./
RUN EXTRA_FLAGS=$(echo "$EXTRAS" | tr ',' '\n' | sed '/^$/d; s/^/--extra /' | tr '\n' ' ') && \
    uv sync --frozen --no-dev --no-install-project $EXTRA_FLAGS

COPY agent ./agent
RUN EXTRA_FLAGS=$(echo "$EXTRAS" | tr ',' '\n' | sed '/^$/d; s/^/--extra /' | tr '\n' ' ') && \
    uv sync --frozen --no-dev --no-editable $EXTRA_FLAGS

# ---------------------------------------------------------------- 2. aşama: çalışma imajı
FROM python:3.12-slim

# Playwright + Chromium kurulsun mu? (EXTRAS içinde "browser" da olmalı)
ARG INSTALL_BROWSER=false

ENV TZ=Europe/Istanbul \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH" \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

RUN apt-get update && \
    apt-get install -y --no-install-recommends tzdata sqlite3 && \
    ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone && \
    rm -rf /var/lib/apt/lists/* && \
    useradd --create-home --uid 1000 ajan

WORKDIR /app

COPY --from=builder /app/.venv /app/.venv
COPY alembic.ini ./
COPY migrations ./migrations
COPY prompts ./prompts
COPY profile.example.yaml ./

RUN if [ "$INSTALL_BROWSER" = "true" ]; then \
        python -m playwright install --with-deps chromium && \
        chown -R ajan:ajan /ms-playwright; \
    fi

RUN mkdir -p /app/data && chown ajan:ajan /app/data
USER ajan
VOLUME ["/app/data"]

# Başlarken veritabanını güncelle, sonra zamanlayıcıyla sürekli çalış.
CMD ["sh", "-c", "alembic upgrade head && python -m agent serve"]
