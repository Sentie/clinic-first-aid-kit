FROM python:3-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY first_aid_kit/ ./first_aid_kit/
COPY main.py .

CMD ["python", "main.py"]