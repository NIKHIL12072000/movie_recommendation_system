FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY web ./web
COPY scripts ./scripts
RUN python scripts/setup_models.py
ENV CINESIGNAL_PUBLIC_DEMO=1
ENV REQUIRE_APP_PASSWORD=true
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
