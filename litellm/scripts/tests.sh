#!/bin/bash
set -e

# Load .env into this script's environment
set -a
source .env
set +a

echo "== Health =="
curl http://localhost:4000/health/liveliness
echo
curl -v http://localhost:4000/health/readiness

echo
echo "== Models =="
curl -v http://localhost:4000/v1/models \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY"

docker exec litellm cat /app/config.yaml

echo
echo "== Qwen3 =="
curl http://localhost:4000/v1/chat/completions \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3-coder",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: qwen3 works"
      }
    ],
    "max_tokens": 50
  }' | jq

echo
echo "== LiteLLM config =="

echo
echo "== GOOGLE =="
curl http://localhost:4000/v1/chat/completions \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma4-31b",
    "messages": [
      {
        "role": "user",
        "content": "Reply with exactly: gemma4 works"
      }
    ],
    "max_tokens": 50
  }' | jq

echo
echo "== LiteLLM config =="
