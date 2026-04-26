# Базовый образ
FROM python:3.14-slim

# Установка зависимостей для psycopg2
RUN apt-get update && apt-get install -y \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Установка рабочей директории
WORKDIR /app

# Копируем файл с зависимостями проекта
COPY requirements.txt .

# Установка зависимостей
RUN pip install --no-cache-dir -r requirements.txt

# Копирование проекта
COPY . .

# Команда по умолчанию при запуске контейнера (запуск тестов)
CMD ["pytest", "-v"]

# Команда для сборки образа docker build -t имя:тег .
# docker build -t my-shows-api-tests:v1 .