#!/bin/bash

set -a
source ./env
set +a

# Record the start time in seconds
start_time=$(date +%s)

echo "Sending request to qwen3-coder..."
echo "---------------------------------"

curl -s -X POST http://localhost:4000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY" \
  -d '{
    "model": "qwen3-coder",
    "messages": [
      {
        "role": "user",
        "content": "Hey, write a quick python hello world script."
      }
    ]
  }' | jq

# Record the end time
end_time=$(date +%s)

# Calculate total execution time
elapsed=$((end_time - start_time))

echo "---------------------------------"
echo "Total Time Elapsed: $elapsed seconds"
