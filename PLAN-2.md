# AI Mesh Improvement Plan (PLAN-2)

This document outlines the technical and architectural improvements required to move the AI Mesh from a set of scripts to a robust, production-ready management system.

## 1. Robust Tunnel Lifecycle Management
**Current State**: `TunnelManager` uses `os.system("ssh -f -N ...")`, which is a "fire-and-forget" approach. It does not track PIDs or handle connection drops.
**Improvements**:
- Replace `os.system` calls with the `cloudmesh.ai.common.ssh.tunnel.Tunnel` class.
- Implement a heartbeat mechanism to verify tunnel health.
- Add automatic reconnection logic for unstable network environments.
- Track active tunnels in a state file or memory to allow precise `stop` operations.

## 2. Dynamic LiteLLM Config & Routing
**Current State**: `litellm_service.py` generates a static YAML file that requires container restarts to update.
**Improvements**:
- **Hot-Reload**: Implement a mechanism to trigger LiteLLM config reloads via API or signals.
- **Auto-Discovery**: Integrate `MeshProber` with `RouterManager` to automatically populate the `model_list` based on currently available and healthy servers.
- **Health-Aware Routing**: Implement a "Circuit Breaker" pattern. If a node is flagged as unhealthy by the prober, it should be automatically removed from the LiteLLM active backend list.

## 3. Unified Model Management CLI
**Current State**: Model management is split between `models.py` and various shell scripts.
**Improvements**: Create a dedicated `cmc mesh model` command group:
- `cmc mesh model download <model_id> <node>`: Trigger `huggingface-cli` via SSH on the remote node.
- `cmc mesh model list`: Display installed models on disk vs. loaded models in VRAM.
- `cmc mesh model load/unload <model_id> <node>`: Manage VRAM for GGUF/llama.cpp nodes.

## 4. Observability & Centralized Logging
**Current State**: Mixed use of `print`, `logging`, and `console.error`. No easy way to view remote logs.
**Improvements**:
- **Standardized Logging**: Force all modules to use the `cloudmesh` contextual logger for consistent trace IDs.
- **Remote Log Streaming**: Add `cmc mesh logs <node>` to stream remote Docker logs (`docker logs -f`) to the local console.
- **Cluster Dashboard**: Enhance `cmc mesh status` to include more telemetry (VRAM usage, response latency from the prober).

## 5. Configuration Validation & Safety
**Current State**: Basic schema check in `MeshConfig`, but complex `servers` structures are not validated.
**Improvements**:
- **Strict Validation**: Implement a validation layer (e.g., using Pydantic or a custom schema validator) for the `servers` configuration to catch type errors (e.g., string vs int ports) at startup.
- **Defaulting Logic**: Improve the fallback logic for missing configuration keys to prevent `KeyError` during runtime.

## 6. Integration of Standalone Scripts
**Current State**: `deploy_cluster.py` and `cluster-mgr.py` exist as separate entities.
**Improvements**:
- Fully migrate `deploy_cluster.py` logic into `MeshManager.deploy()`.
- Expose deployment as a first-class CLI command: `cmc mesh deploy`.
- Ensure the `deploy` command handles state tracking (checking if a node actually needs a redeploy).
