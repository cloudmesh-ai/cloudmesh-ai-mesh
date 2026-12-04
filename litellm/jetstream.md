# Jetstream integartion

## Direct Integration Guide for Jetstream Cloud Inference (Without LiteLLM)

This guide details how to query the **Jetstream2 / IU Research Cloud** LLM inference endpoint directly using `curl`, Python (`requests`, `openai`), and JavaScript (`fetch`, `openai`), bypassing proxy tools like LiteLLM.

---

### 1. Prerequisites & Base Configuration

* **Base URL:** `https://llm.jetstream-cloud.org/api`
* **Supported Endpoint:** `/chat/completions` (OpenAI-compatible)
* **API Key:** Stored in your shell environment as `JETSTREAM_API_KEY`

```bash
	export JETSTREAM_API_KEY="your_actual_jetstream_api_key"  # pragma: allowlist secret
```

---

### 2. Using cURL

```bash
curl https://llm.jetstream-cloud.org/api/chat/completions \
  -H "Authorization: Bearer $JETSTREAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
        "model": "gemma-4-31b-it",
        "messages": [
          {
            "role": "user",
            "content": "What is the difference between SSH and SSL?"
          }
        ],
        "max_tokens": 128
      }' | jq
```

---

### 3. Python Implementations

#### Option A: Standard `requests` Library

```python
import os
import requests

api_key = os.getenv("JETSTREAM_API_KEY")
url = "https://llm.jetstream-cloud.org/api/chat/completions"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": "gemma-4-31b-it",
    "messages": [
        {"role": "user", "content": "What is the difference between SSH and SSL?"}
    ],
    "max_tokens": 128
}

response = requests.post(url, headers=headers, json=payload)
data = response.json()

print(data["choices"][0]["message"]["content"])
```

#### Option B: Official `openai` Python SDK

Because Jetstream's endpoint follows the OpenAI API specification, you can point the official `openai` SDK directly to Jetstream:

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url="https://llm.jetstream-cloud.org/api",
    api_key=os.getenv("JETSTREAM_API_KEY")
)

response = client.chat.completions.create(
    model="gemma-4-31b-it",
    messages=[
        {"role": "user", "content": "What is the difference between SSH and SSL?"}
    ],
    max_tokens=128
)

print(response.choices[0].message.content)
```

---

### 4. Node.js / JavaScript Implementations

#### Option A: Native `fetch`

```javascript
const apiKey = process.env.JETSTREAM_API_KEY;

async function getCompletion() {
  const response = await fetch("https://llm.jetstream-cloud.org/api/chat/completions", {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${apiKey}`,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      model: "gemma-4-31b-it",
      messages: [
        { role: "user", content: "What is the difference between SSH and SSL?" }
      ],
      max_tokens: 128
    })
  });

  const data = await response.json();
  console.log(data.choices[0].message.content);
}

getCompletion();
```

#### Option B: Official `openai` JS SDK

```javascript
import OpenAI from "openai";

const openai = new OpenAI({
  baseURL: "https://llm.jetstream-cloud.org/api",
  apiKey: process.env.JETSTREAM_API_KEY,
});

async function main() {
  const completion = await openai.chat.completions.create({
    model: "gemma-4-31b-it",
    messages: [
      { role: "user", content: "What is the difference between SSH and SSL?" }
    ],
    max_tokens: 128
  });

  console.log(completion.choices[0].message.content);
}

main();
```

---

### 5. Summary Matrix

| Approach | Extra Proxy Overhead? | Dependencies Needed | Key Configuration |
| :--- | :--- | :--- | :--- |
| **cURL** | No | None | Add `Authorization: Bearer $JETSTREAM_API_KEY` |
| **Python Requests / JS Fetch** | No | `requests` (Python only) | Target `https://llm.jetstream-cloud.org/api/chat/completions` |
| **OpenAI SDKs** | No | `openai` library | Override `base_url` / `baseURL` to `https://llm.jetstream-cloud.org/api` |


## LiteLLM Configuration Guide for Jetstream Cloud Inference

This guide documents how to configure and run a local [LiteLLM](https://github.com/BerriAI/litellm) proxy that forwards OpenAI-compatible requests to the **Jetstream2 / IU Research Cloud** LLM inference endpoint.

---

### 1. Prerequisites

- Python environment with `litellm` installed (`pip install litellm`)
- `curl` and `jq` installed for testing
- A valid Jetstream API Key stored in an environment variable (`JETSTREAM_API_KEY`)

---

### 2. Environment Setup

Set your environment variables in your terminal:

```bash
# Your Jetstream Cloud API Key
	export JETSTREAM_API_KEY="your_actual_jetstream_api_key"  # pragma: allowlist secret

# Secret master key for authenticating requests to your local LiteLLM proxy
	export LITELLM_MASTER_KEY="sk-my-master-key"  # pragma: allowlist secret
```

---

### 3. Configuration File (`config.yaml`)

Create a `config.yaml` file in your working directory.

Because LiteLLM automatically appends `/chat/completions` to `api_base`, set `api_base` to `https://llm.jetstream-cloud.org/api` and use the `openai/` provider prefix.

```yaml
model_list:
  - model_name: jetstream-gemma4
    litellm_params:
      model: openai/gemma-4-31b-it
      api_base: https://llm.jetstream-cloud.org/api
      api_key: os.environ/JETSTREAM_API_KEY

general_settings:
  master_key: os.environ/LITELLM_MASTER_KEY
  store_model_in_db: false
```

---

### 4. Starting the LiteLLM Proxy

Launch the LiteLLM proxy server referencing your configuration file:

```bash
litellm --config config.yaml --port 4000
```

---

### 5. Testing the Proxy

Use `curl` to send an OpenAI-style chat completion request to your local proxy:

```bash
curl http://localhost:4000/v1/chat/completions \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY" \
  -H "Content-Type: application/json" \
  -d '{
        "model": "jetstream-gemma4",
        "messages": [
          {
            "role": "user",
            "content": "What is the difference between SSH and SSL?"
          }
        ],
        "max_tokens": 128
      }' | jq
```

---

### Expected Output

```json
{
  "id": "chatcmpl-942e4b2996f7bef7",
  "created": 1792615245,
  "model": "jetstream-gemma4",
  "object": "chat.completion",
  "choices": [
    {
      "finish_reason": "length",
      "index": 0,
      "message": {
        "content": "At a high level, the simplest way to distinguish the two is by their primary purpose: **SSH is used to manage and control a computer remotely**, while **SSL is used to secure the data traveling between two computers** (usually a web browser and a server).\n\nHere is a detailed breakdown of the differences.\n\n---\n\n#### 1. SSH (Secure Shell)\nSSH is a **network protocol** that allows a user to securely log into another computer...",
        "role": "assistant"
      }
    }
  ],
  "usage": {
    "completion_tokens": 128,
    "prompt_tokens": 22,
    "total_tokens": 150
  }
}
```
