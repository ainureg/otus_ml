FROM python:3.12-slim

WORKDIR /app

COPY requirements-api.txt ./
RUN python -m pip install --no-cache-dir -r requirements-api.txt

COPY app.py docs_ui.py train_dummy.py ./
COPY templates/ ./templates/
COPY static/swagger-ui/ ./static/swagger-ui/
RUN python train_dummy.py

EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
