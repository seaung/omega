FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p var/uploads var/exports var/logs

EXPOSE 9331

CMD ["uvicorn", "main:create_app", "--factory", "--host", "0.0.0.0", "--port", "9331"]
