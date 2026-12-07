"""Fuzz tests for malformed wire strings, invalid URIs, and MCP 4 MiB frame guard."""

from __future__ import annotations

import json

import pytest

from neural_intent_dere_codec import (
    bind_entity_uri,
    decode_neural_frame,
    encode_neural_frame,
)
from neural_intent_dere_codec.mcp_server import MAX_FRAME_BYTES, handle_request


def test_fuzz_malformed_wires_and_directives_raise_value_error() -> None:
    for bad_wire in ("", "no_equals", "ZZ=unknown", "AG=a|AC=b"):
        with pytest.raises(ValueError):
            decode_neural_frame(bad_wire)

    with pytest.raises(ValueError):
        encode_neural_frame("   ")

    for bad_uri in ("not-a-uri", "https://", ""):
        with pytest.raises(ValueError):
            bind_entity_uri("sym", bad_uri)


def test_fuzz_mcp_frame_guard_and_bad_json() -> None:
    oversized = "n" * (MAX_FRAME_BYTES + 1)
    err = handle_request(oversized)
    assert err is not None
    assert err["error"]["code"] == -32000

    bad = handle_request("{bad")
    assert bad is not None
    assert bad["error"]["code"] == -32700

    bad_rpc = handle_request(json.dumps({"jsonrpc": "1.0", "id": 1, "method": "ping"}))
    assert bad_rpc is not None
    assert bad_rpc["error"]["code"] == -32600
