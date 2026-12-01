FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8051

CMD ["gunicorn", "--bind", "0.0.0.0:8051", "--workers", "1", "app1.app:server"]
