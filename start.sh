#!/bin/sh
set -e

ollama serve &

attempt=0
until curl -fsS http://127.0.0.1:11434/api/tags; do
    attempt=$((attempt + 1))
    if [ "$attempt" -ge 60 ]; then exit 1; fi
    sleep 2
done

ollama pull qwen2.5-coder:1.5b

exec python -m uvicorn app.main:app --host 0.0.0.0 --port 7860
