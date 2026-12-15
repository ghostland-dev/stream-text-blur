# Docker image: the web demo and the API on one port (http://localhost:7860).
FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-eng libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 1000 user
WORKDIR /home/user/app
COPY --chown=user requirements.txt .
COPY --chown=user ai_model/requirements.txt ai_model/
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=user . .
USER user

ENV PORT=7860
EXPOSE 7860
CMD ["sh", "-c", "gunicorn -b 0.0.0.0:${PORT} -w 2 --timeout 120 app:app"]
