# AI Mesh User Manual

This manual provides a comprehensive guide on how to use the Cloudmesh AI Mesh cluster. It covers the full lifecycle from initial setup to advanced model management and monitoring.

---

## Getting Started

### 1. Initial Setup
Before starting, ensure you have SSH access to your compute nodes (WHITE and SPARK).

```bash
# Initialize the cluster configuration and environment
cmc mesh init
```
*This command will guide you through setting up your .env file and config.yaml, and verify connectivity to your nodes.*

### 2. Deploying the Infrastructure
Once configured, deploy the necessary containers (LiteLLM, vLLM, Ollama) to the nodes.

```bash
# Deploy the cluster configuration to all nodes
cmc mesh deploy
```

### 3. Establishing Connectivity
The AI Mesh uses SSH tunnels to allow your local laptop to communicate with remote GPU services as if they were local.

```bash
# Start tunnels for all configured hosts
cmc mesh tunnel start

# Verify tunnel status
cmc mesh tunnel status
```

---

## Configuration Guide

The AI Mesh is configured via a YAML file located at ~/.config/cloudmesh/ai/mesh/config.yaml.

### 1. Server Configuration
Each server in the mesh is defined under the servers section.

#### Local Nodes (SSH Enabled)
Used for nodes like WHITE and SPARK.
```yaml
cloudmesh:
  ai:
    mesh:
      servers:
        white:
          host: "white.cluster.local"
          server: "vllm"
          model: "deepseek-coder-33b"
          enabled: true
          ssh: true
          port:
            remote: 8800
            local: 8800
          auth_key: "~/.ssh/vllm_key"
```

#### Cloud Providers (External)
Used for services like Jetstream or OpenAI. Note that ssh is set to false and the host is a full URL.
```yaml
cloudmesh:
  ai:
    mesh:
      servers:
        jetstream:
          host: "https://jetstream-proxy.cloud.local"
          server: "openai"
          model: "jetstream-ultra"
          enabled: true
          ssh: false
          port: 443
          auth_key: "\${JETSTREAM_API_KEY}"
```

#### Field Explanations:
- **host**: The SSH hostname/IP (for local) or the full HTTPS URL (for cloud).
- **server**: The type of inference server (vllm, ollama, or openai for cloud proxies).
- **model**: The primary model associated with this node.
- **enabled**: Boolean to include/exclude the node from the LiteLLM router.
- **ssh**: If true, an SSH tunnel is established. If false, the system connects directly to the host.
- **port**:
    - remote: The port the server is listening on inside the remote node.
    - local: The port opened on your laptop (ignored if ssh: false).
- **auth_key**: API key or path to a key file. For cloud providers, use the \${VAR_NAME} syntax to load the key from your environment variables.

### 2. Router Configuration
Defines how the LiteLLM gateway behaves.

```yaml
cloudmesh:
  ai:
    mesh:
      router:
        host: "localhost"
        proxy: 4000
        service: "litellm"
```
- **proxy**: The local port where the LiteLLM gateway runs (default: 4000).
- **service**: The gateway provider (currently supports litellm).

### 3. General Settings
```yaml
cloudmesh:
  ai:
    mesh:
      default: "white"
      logging:
        level: "INFO"
        log_dir: "/var/log/cloudmesh/ai/mesh"
```
- **default**: The default node used when no host is specified in commands.

---

## Daily Operations

### 1. Monitoring Cluster Health
Stay informed about your GPU resources and system status.

```bash
# Check real-time GPU utilization across the cluster
cmc mesh status

# Run a full diagnostic check (VPN, SSH, Quota, Service Health)
cmc mesh health

# Audit host-level drivers and CUDA versions
cmc mesh audit
```

### 2. Using the AI Gateway (LiteLLM)
All applications connect to the cluster via a single OpenAI-compatible endpoint.
**Endpoint**: http://localhost:4000/v1

You can use this with VSCode extensions (like Continue.dev) or via the AI Agent.

```bash
# Start the local AI agent to interact with the cluster
python src/cloudmesh/ai/mesh/agent.py
```

---

## Model Management

### 1. Discovering Models
See what models are available across the mesh.

```bash
# List all models across all nodes and their current status
cmc mesh model list
```

### 2. Adding New Models
Download models directly to a specific node without manual SSH.

```bash
# Download a model from HuggingFace to the WHITE node
cmc mesh model download deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct white
```

### 3. Memory Management
Optimize VRAM usage on fallback nodes.

```bash
# Load a specific model into memory on the SPARK node
cmc mesh model load qwen2.5-coder-32b spark

# Unload a model to free up space
cmc mesh model unload qwen2.5-coder-32b spark
```

---

## Advanced Troubleshooting

### 1. End-to-End Testing
If you encounter issues, run the smoke test to find the breaking point in the chain.

```bash
# Test the entire path: Laptop -> Gateway -> Tunnel -> Node -> Model
cmc mesh test
```

### 2. Log Analysis
Stream logs from remote containers directly to your local terminal.

```bash
# Stream vLLM logs from the WHITE node
cmc mesh logs white
```

### 3. Configuration Overrides
Change cluster settings on the fly.

```bash
# Set the primary inference server
cmc mesh config inference.server white

# Set the default host for mesh operations
cmc mesh set white
```

---

---

## Appendix: Complete Integrated Configuration

Below is a complete example of a `config.yaml` that integrates local compute nodes and cloud-based LLM proxies.

```yaml
cloudmesh:
  ai:
    mesh:
      # General Settings
      default: "white"

      # Router (LiteLLM Gateway) Configuration
      router:
        host: "localhost"
        proxy: 4000
        service: "litellm"

      # Server Definitions
      servers:
        # Primary GPU Node
        white:
          host: "white.cluster.local"
          server: "vllm"
          model: "deepseek-coder-33b"
          enabled: true
          ssh: true
          port:
            remote: 8800
            local: 8800
          auth_key: "~/.ssh/vllm_key"

        # Fallback CPU/GPU Node
        spark:
          host: "spark.cluster.local"
          server: "ollama"
          model: "llama3"
          enabled: true
          ssh: true
          port:
            remote: 11434
            local: 11435
          auth_key: null

        # Cloud-based LLM via Proxy
        jetstream:
          host: "https://jetstream-proxy.cloud.local"
          server: "openai"
          model: "jetstream-ultra"
          enabled: true
          ssh: false
          port: 443
          auth_key: "\${JETSTREAM_API_KEY}"

      # Logging Settings
      logging:
        level: "INFO"
        log_dir: "/var/log/cloudmesh/ai/mesh"
```


## Architecture Summary

| Component | Responsibility | Access Point |
| :--- | :--- | :--- |
| **WHITE Node** | Primary GPU Compute (vLLM) | Port 4000 (via Gateway) |
| **SPARK Node** | Fallback Compute (Ollama/llama.cpp) | Port 4000 (via Gateway) |
| **Cloud Proxy** | External LLM (Jetstream/OpenAI) | Port 4000 (via Gateway) |
| **LiteLLM** | API Gateway & Model Routing | http://localhost:4000 |
| **CM-AI Mesh** | Control Plane & Orchestration | cmc mesh ... |
