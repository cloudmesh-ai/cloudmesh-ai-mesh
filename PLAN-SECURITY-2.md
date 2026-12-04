# AI Mesh Security Audit - Part 2 (PLAN-SECURITY-2)

This document addresses the security implications of using identifiers and cryptographic salts within configuration files and the strategy for mitigating those risks.

## 1. Identifier and Salt Exposure Analysis

### 1.1 The "Team ID" Risk
The use of UUIDs (e.g., `team_id: "87ef1c4d-..."`) in configuration files presents two primary risk levels:

- **Low Risk (Metadata)**: If the ID is purely for telemetry, labeling, or organization, it is not a direct secret.
- **High Risk (Authentication/Authorization)**: If the ID is used as a token or a "shared secret" to access resources, it is a critical security vulnerability. Even if it is not a password, leaking a valid ID allows attackers to target specific team resources via IDOR (Insecure Direct Object Reference) attacks.

### 1.2 The "Salt Key" Risk (CRITICAL)
Cryptographic salts (e.g., `LITELLM_SALT_KEY`) are used to protect stored secrets and sign tokens.
- **Risk**: Hardcoding a salt key allows an attacker to forge authentication tokens, decrypt stored secrets, and bypass security mechanisms.
- **Impact**: Complete compromise of the LiteLLM Proxy\s internal security model.

### 1.3 Information Leakage
Hardcoding internal IDs or salts in version-controlled files leaks information about the infrastructure\s internal organization and exists as a permanent record in the Git history.

---

## 2. Remediation Strategy

To align with the "Zero Secrets in Git" policy established in `PLAN-SECURITY`, all identifiers and cryptographic secrets must be treated as secrets.

### 2.1 Environment Variable Migration
All `team_id`, `SALT_KEY`, and API keys must be moved from `config.yaml` and `.env` files that are committed to Git.

**Incorrect (Insecure):**
```yaml
LITELLM_SALT_KEY: "10d2c4425149ece5732..."
team_id: "87ef1c4d-0a3b-4a66-a2f0-5e5102e61e9e"
```

**Correct (Secure):**
```yaml
LITELLM_SALT_KEY: "${LITELLM_SALT_KEY}"
team_id: "${TEAM_ID}"
```

### 2.2 Implementation Steps
1. **Update `.env`**: Add the actual UUID and SALT_KEY to the local `.env` file.
2. **Update Config**: Replace the hardcoded values with the `${VAR_NAME}` syntax in `config.yaml`, `docker-compose.yml`, and shell scripts.
3. **Update Resolver**: Ensure the `MeshConfig` or `MeshConfigManager` logic (implemented in `PLAN-2`) handles the substitution of these values at runtime from `os.environ`.

---

## 3. Summary of Secret Handling Policy

To maintain a secure posture, the AI Mesh follows these rules:

| Data Type | Storage Location | Git Status | Access Method |
| :--- | :--- | :--- | :--- |
| **API Keys** | `.env` / Secret Store | Ignored | `os.environ` |
| **Auth Tokens** | `.env` / Secret Store | Ignored | `os.environ` |
| **Team IDs** | `.env` / Secret Store | Ignored | `os.environ` |
| **Salt Keys** | `.env` / Secret Store | Ignored | `os.environ` |
| **File Paths** | `config.yaml` | Committed | Path Resolution |
| **Server Specs** | `config.yaml` | Committed | Direct Read |
