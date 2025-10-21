FROM python:3.10-slim

WORKDIR /app

COPY ./requirements.txt /app/

RUN pip install --no-cache-dir -r requirements.txt

COPY ./app /app/app

# O comando de execução está no docker-compose.yml