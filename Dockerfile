FROM python:3.13-slim
WORKDIR /srv
RUN pip install --no-cache-dir "psycopg[binary]>=3.2,<4" "redis>=5,<7"
COPY app.py .
USER 10001
CMD ["python", "-u", "app.py"]
