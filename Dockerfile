# to complete: id prefer just passing the wheel only not the whole source code, but for now this is fine. we can optimize it later by only copying the wheel and not the whole source code
# will have to set up waittress or gunicorn
FROM python:3.14-slim

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# Install dependencies via uv using the lockfile
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

# Copy project source
COPY . .

# Build and install the wheel
RUN uv build --wheel && \
  uv pip install --system dist/*.whl

EXPOSE 5000

CMD ["uv", "run", "flask", "--app", "shoes_backend", "run", "--host", "0.0.0.0"]
