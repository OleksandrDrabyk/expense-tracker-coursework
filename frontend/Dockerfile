FROM python:3.10-slim

WORKDIR /app

# Системні бібліотеки (для matplotlib та інших)
RUN apt-get update && apt-get install -y gcc && rm -rf /var/lib/apt/lists/*

COPY . /app

# Встановлюємо бібліотеки фронтенду
RUN pip install --no-cache-dir streamlit requests pandas matplotlib

# Запускаємо Streamlit
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]