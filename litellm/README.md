# LiteLLM Proxy Setup

This repository provides a Dockerized setup for [LiteLLM](https://github.com/BerriAI/litellm), including a PostgreSQL database for persistence and automation scripts for the Admin UI.

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Make
- Python 3 (if using UI automation)

### Configuration

1. Create a `.env` file in the root directory with the following variables:
   ```env
   LITELLM_MASTER_KEY=your_master_key
   LITELLM_SALT_KEY=your_salt_key
   UVA_VLLM_MASTER_KEY=your_vllm_key
   LITELLM_UI_USERNAME=admin
   LITELLM_UI_PASSWORD=your_password
   ```
2. Configure your models in `config.yaml`.

### Management Commands

Use the provided `Makefile` to manage the stack:

| Command | Description |
| :--- | :--- |
| `make start` | Start LiteLLM and PostgreSQL containers |
| `make stop` | Stop all containers |
| `make restart` | Force recreate and restart LiteLLM |
| `make status` | Show container status |
| `make logs` | Follow LiteLLM logs |
| `make health` | Check LiteLLM health status |
| `make models` | List registered models via API |
| `make ui` | Open the Admin UI in your browser |

## Automation

### UI Setup Script

The script `scripts/litellm-ui.py` automates the initial setup of the LiteLLM Admin UI, including creating a persistent admin user and enabling DB-backed login.

**To run it:**

```bash
pip install -r requirements.txt
python scripts/litellm-ui.py
```

## Testing

The project includes `scripts/tests.sh` for running health and functionality checks.

```bash
./scripts/tests.sh
```

## CMX VM Troubleshooting

If you use the **CMX** CLI (`cmx`) to manage virtual machines on OpenStack
clouds such as the Chameleon testbed, you might encounter this error when
launching a VM:

```bash
ERROR - CHI start failed for chameleon: Unable to verify whether VM <name> already exists: Instance None could not be found. (HTTP 404)
```

We have prepared a detailed troubleshooting guide that explains the cause,
provides step‑by‑step diagnostics, and even offers an optional code fix for
the `cmx` manager. See the full guide in
[CLOUDMESH_VM_TROUBLESHOOTING.md](CLOUDMESH_VM_TROUBLESHOOTING.md).
