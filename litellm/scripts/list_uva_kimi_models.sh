#!/usr/bin/env bash

# =============================================================================
# list_uva_kimi_models.sh
# =============================================================================
#
# A tiny helper script that queries the KIMI LiteLLM proxy for the list of
# available model identifiers.  It mirrors the logic used in the Python test
# ``tests/test_uva_kimi.py`` but is written in Bash for ad‑hoc use from the
# command line.
#
# Requirements
#   * ``curl`` – available on macOS and most Linux distributions.
#   * ``jq`` (optional) – pretty‑prints JSON and extracts the model IDs. If ``jq``
#     is missing, the script falls back to a short Python one‑liner using only the
#     standard library.
#   * The environment variable ``UVA_KIMI_KEY`` must be set to a valid API key.
#   * (Optional) ``UVA_KIMI_SKIP_SSL_VERIFY=1`` can be exported to skip TLS
#     verification, which is useful when the local CA bundle is incomplete.
#
# Usage example:
#   $ export UVA_KIMI_KEY=sk-xxxxxx
#   $ ./scripts/list_uva_kimi_models.sh
#   openai/Kimi K2.5
#   openai/other-model
#
# =============================================================================

set -euo pipefail

# -----------------------------------------------------------------------------
# Load environment variables from the user's Cloudmesh .env file, if it exists.
# This mirrors the behaviour of the Python test's ``conftest.py`` and allows the
# script to be run without manually exporting ``UVA_KIMI_KEY`` beforehand.
# -----------------------------------------------------------------------------
if [ -f "$HOME/.config/cloudmesh/.env" ]; then
  # ``set -a`` automatically exports all variables defined in the sourced file.
  # The .env file is simple ``KEY=VALUE`` lines, so sourcing is safe.
  set -a
  # shellcheck source=/dev/null
  . "$HOME/.config/cloudmesh/.env"
  set +a
fi

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------
API_URL="https://open-webui.rc.virginia.edu/api/v1/models"

# -----------------------------------------------------------------------------
# Validate environment
# -----------------------------------------------------------------------------
if [[ -z "${UVA_KIMI_KEY:-}" ]]; then
  echo "Error: UVA_KIMI_KEY environment variable is not set." >&2
  exit 1
fi

# -----------------------------------------------------------------------------
# Perform HTTP request – abort with a clear message if the request fails (e.g.,
# 401 Unauthorized). ``curl`` will return a non‑zero exit status on network
# errors or when ``--fail`` is used and the HTTP status is >=400.
# -----------------------------------------------------------------------------
curl_opts=("-sS" "-H" "Authorization: Bearer $UVA_KIMI_KEY")
if [[ "${UVA_KIMI_SKIP_SSL_VERIFY:-}" == "1" ]]; then
  # Insecure mode – useful when the host certificate cannot be verified.
  curl_opts+=("--insecure")
fi
# ``--fail`` makes curl exit with a non‑zero status on HTTP errors (4xx/5xx).
curl_opts+=("--fail")

if ! response=$(curl "${curl_opts[@]}" "$API_URL"); then
  echo "Error: Request to $API_URL failed. Verify that UVA_KIMI_KEY is correct and that you have network access." >&2
  exit 1
fi

# -----------------------------------------------------------------------------
# Parse and display model IDs – use jq if available and the response is valid JSON.
# Otherwise fall back to a short Python snippet that uses only the standard library.
# -----------------------------------------------------------------------------
if command -v jq >/dev/null 2>&1 && echo "$response" | jq . >/dev/null 2>&1; then
  # jq is present and the response is valid JSON.
  echo "$response" | jq -r '.data[].id // empty'
else
  # Fallback to Python (standard library only). The heredoc is unquoted so that
  # the Bash variable $response is expanded before Python sees it.
  python - <<PYEOF
import json, sys
resp = """$response"""
try:
    data = json.loads(resp)
except Exception as exc:
    sys.stderr.write(f"Failed to parse JSON response: {exc}\n")
    sys.exit(1)

ids = []
if isinstance(data, dict):
    if "data" in data and isinstance(data["data"], list):
        ids = [m.get("id", "") for m in data["data"] if isinstance(m, dict)]
    elif data.get("object") == "list" and isinstance(data.get("data"), list):
        ids = [m.get("id", "") for m in data["data"] if isinstance(m, dict)]
if not ids:
    sys.stderr.write("No model IDs found in response.\n")
    sys.exit(1)
for model_id in ids:
    if model_id:
        print(model_id)
PYEOF
fi
