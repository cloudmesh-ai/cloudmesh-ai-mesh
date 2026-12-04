#!/bin/bash
echo "=========================================================="
echo "    LITELLM & CLAUDE DESKTOP CONFIG DIAGNOSTIC (MASKED)   "
echo "=========================================================="

echo -e "\n1. Checking Repository Config vs Home Config..."
if [ -f "config.yaml" ]; then
    echo "[FOUND] Local Git config.yaml exists."
else
    echo "[WARNING] No config.yaml in current directory."
fi

if [ -f ~/.config/litellm/config.yaml ]; then
    echo "[FOUND] A duplicate config.yaml exists at ~/.config/litellm/config.yaml"
    echo "--- Top 15 lines of Home Config (MASKED) ---"
    head -n 15 ~/.config/litellm/config.yaml | sed -E 's/(api_key|master_key):.*/\1: [REDACTED]/g'
else
    echo "[CLEAN] No duplicate config.yaml found in ~/.config/litellm/"
fi

echo -e "\n2. Inspecting Environment File (~/.config/litellm/env) [MASKED]..."
if [ -f ~/.config/litellm/env ]; then
    grep -E 'API_BASE|URL|MODEL|PORT|KEY' ~/.config/litellm/env | sed -E 's/=(.*)/=[REDACTED]/g' || echo "No routing variables found in env file."
else
    echo "[ERROR] Env file not found at ~/.config/litellm/env"
fi

echo -e "\n3. Checking Active Docker Volumes (What is actually mounted?)..."
if docker compose ps >/dev/null 2>&1; then
    docker compose config | grep -E -A 3 -B 1 'volumes:|config.yaml'
else
    echo "[ERROR] Docker containers do not appear to be running."
fi

echo -e "\n4. Fetching the EXACT config file inside the running Container [MASKED]..."
CONTAINER_ID=$(docker ps --filter "name=litellm" --format "{{.ID}}" | head -n 1)
if [ ! -z "$CONTAINER_ID" ]; then
    echo "Found LiteLLM Container: $CONTAINER_ID"
    CONTAINER_CONFIG_PATH=$(docker exec $CONTAINER_ID find / -name "config.yaml" 2>/dev/null | head -n 1)
    if [ ! -z "$CONTAINER_CONFIG_PATH" ]; then
        echo "Config path inside container: $CONTAINER_CONFIG_PATH"
        echo "--- Active Claude Routes inside Container (MASKED) ---"
        docker exec $CONTAINER_ID cat "$CONTAINER_CONFIG_PATH" | grep -A 5 -B 1 'claude-3-5' | sed -E 's/(api_key):.*/\1: [REDACTED]/g'
    else
        echo "[ERROR] Could not find config.yaml inside the container filesystem."
    fi
else
    echo "[ERROR] No running container named 'litellm' found."
fi

echo -e "\n5. Verifying Local Ports on Mac Host..."
echo "Checking if ports 17702 or 17704 are open on your Mac:"
lsof -i :17702 -i :17704 | grep LISTEN || echo "No local listeners found on 17702 or 17704 via lsof."

echo "=========================================================="
