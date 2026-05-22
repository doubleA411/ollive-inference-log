FROM python:3.11-slim

WORKDIR /app

# Install dependencies first (layer caching — deps rarely change, code does)
COPY pyproject.toml .
RUN pip install --no-cache-dir -e .

# Copy source
COPY . .

# Default command — overridden per service in docker-compose.yml
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
