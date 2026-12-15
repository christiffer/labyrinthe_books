# The chat server's image (docs/architecture/chat_server.md), with the rules
# index built in: give the index as the build context named "index":
#
#   docker build --build-context index=build/index -t labyrinthe-chat chat/
#
# It runs as a non-root user on a read-only root filesystem.
# Base images pinned by digest; the tag each was taken from is in its comment.
# ghcr.io/astral-sh/uv:python3.12-bookworm-slim
FROM ghcr.io/astral-sh/uv@sha256:5d275ca5f0da33c3368ac8fbb85fafabad023b3b8a7cff39a94ac0baecfd9a50 AS build
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# python:3.12-slim-bookworm
FROM python@sha256:1475c4f5b6bcb7d35e57661d6f5d7429ec4041275633c15f2b49350ac898276d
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
# The server is GPL; the rules index in /index is © The Labyrinthe Club Ltd.,
# all rights reserved (COPYRIGHT.md).
LABEL org.opencontainers.image.title="labyrinthe-chat" \
      org.opencontainers.image.description="Labyrinthe rules in chat: a read-only MCP server over the rulebooks. The rulebooks are (c) The Labyrinthe Club Ltd., all rights reserved." \
      org.opencontainers.image.source="https://github.com/christiffer/labyrinthe_books" \
      org.opencontainers.image.licenses="GPL-3.0-or-later AND LicenseRef-Labyrinthe-Club-All-Rights-Reserved" \
      org.opencontainers.image.version="$EDITION" \
      org.opencontainers.image.revision="$COMMIT" \
      com.christiffer.labyrinthe.index.edition="$EDITION" \
      com.christiffer.labyrinthe.index.revision="$INDEX_COMMIT"
