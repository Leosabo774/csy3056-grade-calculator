FROM python:3.11-slim

RUN useradd -m appuser
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY tests/ ./tests/

RUN chown -R appuser:appuser /app
USER appuser

CMD ["python", "-c", "import logging; logging.basicConfig(level=logging.INFO); from src.component import calculate_module_result; print(calculate_module_result(75, 68))"]
