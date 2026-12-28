# Uygulamanın paket tarifi: hangi Python, hangi kütüphaneler, nasıl başlar.
FROM python:3.13-slim

WORKDIR /uygulama
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 FLASK_APP=wsgi

# Kütüphaneler koddan önce kurulur. Kod değişince Docker bu adımı tekrarlamaz.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY wsgi.py .
COPY app ./app

# Uygulama yönetici (root) yetkisiyle çalışmaz.
RUN useradd --no-create-home uygulama
USER uygulama

EXPOSE 8000

# Önce tablolar hazırlanır, sonra web sunucusu başlar.
CMD ["sh", "-c", "flask hazirla && exec gunicorn --bind 0.0.0.0:8000 --workers 2 --access-logfile - wsgi:app"]
