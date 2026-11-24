FROM python:3.12-slim

WORKDIR /app

# Installer les dépendances
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code et le modèle
COPY app/ ./app/

# Port utilisé par l'API
EXPOSE 5000

# Démarrer l'API avec Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app.main:app"]
