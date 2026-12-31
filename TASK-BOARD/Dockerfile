FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=5000 \
    TASKBOARD_DATABASE=/app/instance/taskboard.db

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && mkdir -p /app/instance

COPY app.py .
COPY templates ./templates
COPY static ./static

EXPOSE 5000

CMD ["python", "app.py"]