curl --location 'http://localhost:4000/v1/chat/completions' \
--header "Authorization: Bearer ${LITELLM_MASTER_KEY}" \
--header 'Content-Type: application/json' \
--data '{
  "model": "jetstream-llama4",
  "messages": [
    {
      "role": "user",
      "content": "Hello!"
    }
  ]
}' | jq
