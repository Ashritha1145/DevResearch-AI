FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y curl zstd ca-certificates && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL https://ollama.com/install.sh | sh

COPY backend/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir $(grep '^torch==' requirements.txt) --index-url https://download.pytorch.org/whl/cpu

RUN pip install --no-cache-dir -r requirements.txt

COPY backend /app
COPY start.sh /start.sh

ENV OLLAMA_HOST=127.0.0.1:11434

EXPOSE 7860

CMD ["sh", "/start.sh"]
ENV DEVRESEARCH_CLOUD=1
