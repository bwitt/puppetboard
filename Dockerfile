FROM python:3.15.2-alpine AS builder

ENV POETRY_VERSION=2.5.1 \
    POETRY_VIRTUALENVS_IN_PROJECT=true \
    POETRY_NO_INTERACTION=1 \
    POETRY_CACHE_DIR=/tmp/poetry-cache

RUN pip install --no-cache-dir "poetry==${POETRY_VERSION}"
WORKDIR /usr/src/app
COPY pyproject.toml poetry.lock ./
RUN poetry install --only main,docker --no-root
COPY . /usr/src/app
RUN poetry build -f wheel \
 && /usr/src/app/.venv/bin/pip install --no-cache-dir --no-deps dist/puppetboard-*.whl

FROM python:3.15.2-alpine

LABEL org.label-schema.maintainer="Voxpupuli Team <info@voxpupuli.org>" \
      org.label-schema.vendor="Voxpupuli" \
      org.label-schema.url="https://github.com/voxpupuli/puppetboard" \
      org.label-schema.license="Apache-2.0" \
      org.label-schema.vcs-url="https://github.com/voxpupuli/puppetboard" \
      org.label-schema.schema-version="1.0" \
      org.label-schema.dockerfile="/Dockerfile"

ENV PUPPETBOARD_PORT=80
ENV PUPPETBOARD_HOST=0.0.0.0
ENV PUPPETBOARD_STATUS_ENDPOINT=/status
ENV PUPPETBOARD_SETTINGS=docker_settings.py
ENV PATH="/usr/src/app/.venv/bin:${PATH}"
EXPOSE 80

HEALTHCHECK --interval=1m --timeout=5s --start-period=10s CMD python3 -c "import requests; import sys; rc = 0 if requests.get('http://localhost:${PUPPETBOARD_PORT}${PUPPETBOARD_URL_PREFIX:-}${PUPPETBOARD_STATUS_ENDPOINT}').ok else 255; sys.exit(rc)"

RUN apk upgrade --no-cache
RUN mkdir -p /usr/src/app/
WORKDIR /usr/src/app/
COPY . /usr/src/app
COPY --from=builder /usr/src/app/.venv /usr/src/app/.venv

COPY Dockerfile /

RUN addgroup -S appgroup && adduser -S appuser -G appgroup
USER appuser

CMD ["sh", "-c", "exec gunicorn -b ${PUPPETBOARD_HOST}:${PUPPETBOARD_PORT} --preload --workers=\"${PUPPETBOARD_WORKERS:-1}\" -e SCRIPT_NAME=\"${PUPPETBOARD_URL_PREFIX:-}\" --access-logfile=- puppetboard.app:app"]
