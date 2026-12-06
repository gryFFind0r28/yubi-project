FROM python:3.11.10-slim
WORKDIR /app
COPY pyproject.toml .
COPY src ./src
COPY data ./data
RUN python -m pip install --no-cache-dir --no-deps .
RUN mkdir -p /app/reports
CMD ["python", "-m", "voiceguard", "--input", "data/sample_calls.json", "--output", "reports/audit.json"]
