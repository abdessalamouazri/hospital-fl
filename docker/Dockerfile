# One image for SuperLink and every hospital SuperNode.
FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONUTF8=1 HOSPITAL_FL_ROOT=/app

# CPU-only torch keeps the image small (~1 GB instead of ~5 GB).
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

COPY pyproject.toml config.yaml README.md ./
COPY hospital_fl ./hospital_fl
RUN pip install --no-cache-dir -e .

# Raw data and reports are mounted per container, never baked into the image.
RUN mkdir -p data/raw reports
