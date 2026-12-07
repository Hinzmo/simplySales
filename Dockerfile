FROM python:3.12-slim 
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY  .  .
EXPOSE 8000
CMD ["sh", "-c", "flask --app 'app:create_app()' db upgrade && gunicorn 'app:create_app()' --bind 0.0.0.0:${PORT:-8000}"]
