# The chat server's image (docs/architecture/chat_server.md), with the rules
# index built in: give the index as the build context named "index":
#
#   docker build --build-context index=build/index -t labyrinthe-chat chat/
#
# It runs as a non-root user on a read-only root filesystem.
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS build
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

FROM python:3.12-slim-bookworm
ENV PATH=/app/.venv/bin:$PATH PYTHONPATH=/app/src PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    INDEX_DIR=/srv/index PORT=8000 METRICS_PORT=9090
COPY --from=build /app/.venv /app/.venv
COPY src/ /app/src/
COPY --from=index . /srv/index/
USER 65532:65532
EXPOSE 8000 9090
ENTRYPOINT ["python", "-m", "labyrinthe_chat.app"]
# EDITION: the index's edition (v26.12.1); COMMIT: the server code's commit;
# INDEX_COMMIT: the commit the index was built from (its release's).
ARG EDITION=unknown COMMIT=unknown INDEX_COMMIT=unknown
LABEL org.opencontainers.image.title="labyrinthe-chat" \
      org.opencontainers.image.source="https://github.com/christiffer/labyrinthe_books" \
      org.opencontainers.image.licenses="GPL-3.0-or-later" \
      org.opencontainers.image.version="$EDITION" \
      org.opencontainers.image.revision="$COMMIT" \
      com.christiffer.labyrinthe.index.edition="$EDITION" \
      com.christiffer.labyrinthe.index.revision="$INDEX_COMMIT"
