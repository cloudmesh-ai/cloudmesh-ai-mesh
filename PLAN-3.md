# AI Mesh Operational Excellence Plan (PLAN-3)

This document focuses on the Developer Experience (DX), operational lifecycle, and the reliability of the local AI development cluster.

## 1. "One-Click" Bootstrapping (The `init` Flow)
**Current State**: Setup involves running multiple shell scripts and manually creating `.env` and config files.
**Improvements**: Create a `cmc mesh init` command to automate the onboarding process:
- **Prerequisite Check**: Verify Docker installation, SSH key availability, and Python version.
- **Guided Configuration**: Interactive prompts to collect environment variables (e.g., `LITELLM_MASTER_KEY`) and write them to `.env`.
- **Connectivity Validation**: Test SSH access to all defined nodes before starting the deployment.
- **Initial Deploy**: Trigger the first cluster deployment automatically after config is validated.

## 2. Environment Audit & Synchronization
**Current State**: Reliance on Docker assumes the host environment (Drivers, CUDA) is correct, but there is no verification.
**Improvements**:
- **System Audit**: Add `cmc mesh audit` to check remote host driver versions, CUDA toolkit versions, and available disk quota.
- **Compatibility Matrix**: Compare audit results against model requirements (e.g., "Model X requires CUDA 12.1; Node WHITE has 11.8") and issue warnings.
- **Host-Level Health**: Monitor host system metrics (Swap usage, Thermal throttling) that might affect inference performance.

## 3. Cluster-Wide Model Registry
**Current State**: Models are downloaded per node without a centralized tracking mechanism for versions.
**Improvements**:
- **Model Manifests**: Implement a `models.json` manifest on each node to track model versions, download dates, and quantization levels.
- **Global Model View**: Enhance `cmc mesh model list` to provide a cluster-wide table showing which models are present on which nodes.
- **Consistency Sync**: Add `cmc mesh model sync <model_id>` to ensure the same model version is deployed across primary (WHITE) and fallback (SPARK) nodes to prevent behavioral drift.

## 4. End-to-End (E2E) Integration Testing
**Current State**: Tests are fragmented (e.g., `tests.sh` for LiteLLM) and don't validate the entire request chain.
**Improvements**: Create a `cmc mesh test` command that performs a full "Smoke Test":
- **Chain Validation**: Laptop $\rightarrow$ LiteLLM $\rightarrow$ SSH Tunnel $\rightarrow$ Remote Node $\rightarrow$ Inference Server $\rightarrow$ Response.
- **Latency Benchmarking**: Measure and report the time-to-first-token (TTFT) for each backend.
- **Cluster Health Grade**: Assign a grade (A/B/C) based on how many backends are responding correctly and within latency thresholds.

## 5. Load-Aware Routing & Scheduling
**Current State**: LiteLLM routes requests based on availability, but not on actual resource load.
**Improvements**:
- **GPU Telemetry Integration**: Use `ai-hpc` to feed real-time GPU utilization and VRAM usage into the `RouterManager`.
- **Smart Routing**: Implement basic load-balancing logic:
    - If WHITE is $> 90\%$ utilized, divert non-critical or smaller tasks to SPARK.
    - Prioritize "Coding" models on the node with the most available VRAM.
- **Resource Alerts**: Notify the user via the CLI when a node is approaching memory limits.
