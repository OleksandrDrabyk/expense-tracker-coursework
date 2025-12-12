
FROM python:3.10-slim


WORKDIR /app

# Встановлення системних залежностей
RUN apt-get update && apt-get install -y gcc default-libmysqlclient-dev pkg-config && rm -rf /var/lib/apt/lists/*


COPY . /app

# Встановлюємо Python-бібліотеки
RUN pip install --no-cache-dir fastapi uvicorn pymysql pydantic cryptography python-multipart requests

# Запускаємо сервер на порту 8000, доступний для всіх (0.0.0.0)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]