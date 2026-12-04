"""Tests for the `uva-kimi` model using LiteLLM.

This test sends a chat completion request to the KIMI model defined in
``config-kimi.yaml`` and verifies that the model returns the expected reply.

The test is deliberately lightweight – it only uses the Python standard
library (``urllib``) so that no additional dependencies are required.  If the
environment variable ``UVA_KIMI_KEY`` is not present the test is skipped rather
than failing, which makes CI runs safe when the secret is not provided.
"""

from __future__ import annotations

import json
import os
import urllib.request
from typing import Any

import pytest


def _call_uva_kimi() -> str:
    """Call the KIMI chat completion endpoint.

    Returns
    -------
    str
        The assistant response text returned by the model.
    """
    api_key = os.getenv("UVA_KIMI_KEY")
    if not api_key:
        raise RuntimeError("UVA_KIMI_KEY environment variable is not set")

    # Base URL from ``config-kimi.yaml`` – the LiteLLM proxy expects the OpenAI
    # style /v1 path.
    url = "https://open-webui.rc.virginia.edu/api/v1/chat/completions"

    payload = {
        "model": "openai/Kimi K2.5",
        "messages": [{"role": "user", "content": "Reply with exactly: KIMI works"}],
        "max_tokens": 20,
        "temperature": 0,
    }

    data = json.dumps(payload).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    request = urllib.request.Request(url, data=data, headers=headers, method="POST")

    with urllib.request.urlopen(request, timeout=30) as resp:
        resp_data = resp.read().decode("utf-8")
        resp_json: Any = json.loads(resp_data)

    # Extract the assistant message; the OpenAI‑compatible schema places it under
    # ``choices[0].message.content``.
    try:
        content = (
            resp_json["choices"][0]["message"].get("content", "")
            if isinstance(resp_json, dict)
            else ""
        )
    except Exception:
        # Fallback for any unexpected response shape.
        content = ""
    return content.strip()
    # The function returns the assistant response.
    return content.strip()


def _list_uva_kimi_models() -> list[str]:
    """Return a list of model identifiers available from the KIMI endpoint.

    The function queries the OpenAI‑compatible ``/v1/models`` endpoint
    provided by the LiteLLM proxy.  The response format typically follows the
    OpenAI schema::

        {"data": [{"id": "model-id", ...}, ...]}

    If the response differs, a best‑effort fallback attempts to extract an
    ``id`` field from any list‑like structure.  Any network‑related errors are
    propagated to the caller, allowing the test to skip gracefully.
    """
    api_key = os.getenv("UVA_KIMI_KEY")
    if not api_key:
        raise RuntimeError("UVA_KIMI_KEY environment variable is not set")

    url = "https://open-webui.rc.virginia.edu/api/v1/models"
    request = urllib.request.Request(
        url, headers={"Authorization": f"Bearer {api_key}"}
    )
    # By default we use the system's SSL verification. In CI or on macOS a
    # missing CA bundle can cause ``CERTIFICATE_VERIFY_FAILED``.  Users can set
    # ``UVA_KIMI_SKIP_SSL_VERIFY=1`` to bypass verification for this endpoint –
    # this is safe for testing because the request is authenticated via the
    # secret key.
    if os.getenv("UVA_KIMI_SKIP_SSL_VERIFY") == "1":
        import ssl

        ctx = ssl._create_unverified_context()
        with urllib.request.urlopen(request, timeout=10, context=ctx) as resp:
            resp_data = resp.read().decode("utf-8")
    else:
        with urllib.request.urlopen(request, timeout=10) as resp:
            resp_data = resp.read().decode("utf-8")
    resp_json: Any = json.loads(resp_data)

    # Expected OpenAI style response
    if isinstance(resp_json, dict) and "data" in resp_json:
        return [
            model.get("id", "")
            for model in resp_json["data"]
            if isinstance(model, dict)
        ]
    # Fallback for older list‑object format
    if isinstance(resp_json, dict) and resp_json.get("object") == "list":
        return [
            model.get("id", "")
            for model in resp_json.get("data", [])
            if isinstance(model, dict)
        ]
    # Unexpected shape – return empty list.
    return []


def test_uva_kimi_chat_completion() -> None:
    """Validate that the KIMI model returns the expected deterministic output.

    The test is skipped if the required ``UVA_KIMI_KEY`` is missing.  When the
    key is present it first checks that the model identifier we intend to use is
    advertised by the endpoint, then sends a request that asks the model to
    reply with exactly ``KIMI works``.  The assertion checks that the response
    contains that phrase.
    """
    if not os.getenv("UVA_KIMI_KEY"):
        pytest.skip("UVA_KIMI_KEY not set – skipping KIMI integration test")

    # Verify that the expected model identifier is present in the list of
    # available models before attempting a chat completion request.
    try:
        available_models = _list_uva_kimi_models()
    except Exception as exc:
        pytest.skip(f"Unable to list KIMI models – skipping test: {exc}")

    expected_model = "openai/Kimi K2.5"
    assert (
        expected_model in available_models
    ), f"Model {expected_model!r} not found in available models: {available_models!r}"

    try:
        reply = _call_uva_kimi()
    except Exception as exc:
        # If the network request fails (e.g., no internet or endpoint down),
        # skip the test rather than causing a hard failure.
        pytest.skip(f"KIMI endpoint not reachable or failed: {exc}")
    assert "KIMI works" in reply, f"Unexpected reply from KIMI model: {reply!r}"


if __name__ == "__main__":
    # Allow running the test file directly for quick manual checking.
    try:
        print("Calling KIMI model…")
        print(_call_uva_kimi())
    except Exception as exc:  # pragma: no cover – used only for manual runs
        print(f"Error: {exc}")
