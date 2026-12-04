# AI Mesh Security Audit & Remediation Plan (PLAN-SECURITY)

This document outlines the security vulnerabilities identified in the AI Mesh codebase and the required steps to remediate them.

## 1. Critical Vulnerabilities

### 1.1 Remote Command Injection in AI Agent
- **Location**: `src/cloudmesh/ai/mesh/agent.py`
- **Vulnerability**: The `run <cmd>` functionality uses `subprocess.run(cmd, shell=True)`.
- **Risk**: **CRITICAL**. This allows any user of the agent to execute arbitrary shell commands on the host machine (Control Plane).
- **Remediation**:
    - Remove `shell=True`.
    - Use `shlex.split(cmd)` to convert the command string into a list of arguments.
    - Implement a whitelist of allowed binaries for the `run` command.

### 1.2 Shell Injection in Tunnel Manager
- **Location**: `src/cloudmesh/ai/mesh/tunnel_manager.py`
- **Vulnerability**: Use of `os.system(command)` with string-interpolated variables (`hostname`, `local_port`, `remote_port`).
- **Risk**: **HIGH**. Malicious configuration entries in `config.yaml` can lead to arbitrary command execution on the local machine.
- **Remediation**:
    - Completely remove `os.system`.
    - Implement the `cloudmesh.ai.common.ssh.tunnel.Tunnel` class as specified in `PLAN-2`.
    - Use `subprocess.run` with a list of arguments if manual SSH calls are required.

### 1.3 Remote Command Injection via SSH
- **Location**: `src/cloudmesh/ai/mesh/servers/base.py`
- **Vulnerability**: Construction of `curl` commands as strings passed to `ssh` via `subprocess.run`.
- **Risk**: **MEDIUM**. Crafting a malicious `auth_key` or `host` in the config could allow execution of arbitrary commands on the remote compute nodes (WHITE/SPARK).
- **Remediation**:
    - Sanitize all inputs used in remote command construction.
    - Use quoted arguments for the remote shell.

---

## 2. Secret Management & Data Privacy

### 2.1 Hardcoded Secrets
- **Status**: **RESOLVED**.
- **Action Taken**: All dummy keys removed from `gui/litellm_config.yaml`, `bin/start-claude`, and `.gitignore` updated to include `.env` and `.envrc`.
- **Ongoing Requirement**: Ensure no real API keys are committed to the repository.

### 2.2 Environment-Based Secret Resolution
- **Current Gap**: The system currently has basic resolution but lacks strict validation.
- **Remediation**:
    - Implement a strict resolver for `${VAR_NAME}` syntax.
    - Fail fast with a clear error if a required environment variable is missing at startup.

---

## 3. General Hardening Recommendations

### 3.1 Principle of Least Privilege
- **Action**: Ensure that the SSH keys used by the AI Mesh have restricted permissions on the remote nodes (e.g., limited to specific directories or commands via `authorized_keys` restrictions).

### 3.2 Input Validation
- **Action**: Implement a strict schema validator (e.g., Pydantic) for `config.yaml` to ensure that ports are integers and hostnames follow expected patterns, preventing "weird" strings from reaching the shell.

### 3.3 Dependency Scanning
- **Action**: Regularly run `pip audit` to check for vulnerabilities in third-party libraries (`litellm`, `sshtunnel`, etc.).
