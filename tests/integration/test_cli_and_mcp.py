"""Integration tests for CLI subcommands and MCP 2026-07-28 stdio server."""

from __future__ import annotations

import io
import json
from pathlib import Path

from neural_intent_dere_codec.cli import main as cli_main
from neural_intent_dere_codec.mcp_server import MCP_PROTOCOL_VERSION, serve_stdio


def test_integration_cli_end_to_end(tmp_path: Path) -> None:
    assert cli_main(["encode", "--directive", "verify ledger in vault"]) == 0
    assert cli_main(["decode", "--frame-str", "AG=agent|AC=verify|PT=ledger|LO=vault"]) == 0

    tc_path = tmp_path / "tool_call.json"
    tc_path.write_text(json.dumps({"target": "ledger_v1"}), encoding="utf-8")
    reg_path = tmp_path / "registry.json"
    reg_path.write_text(
        json.dumps({"ledger_v1": {"uri": "urn:uuid:22222222-2222-2222-2222-222222222222"}}),
        encoding="utf-8",
    )
    assert (
        cli_main(
            ["verify-dere", "--tool-call-json", str(tc_path), "--registry-json", str(reg_path)]
        )
        == 0
    )
    assert cli_main(["check-license"]) == 0


def test_integration_mcp_stdio_session() -> None:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "ping"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "encode_neural_frame",
                "arguments": {"directive": "audit contract in vault"},
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {
                "name": "verify_dere_binding",
                "arguments": {
                    "tool_args": {"doc": "the latest contract"},
                    "registry": {"doc1": "urn:uuid:11111111-1111-1111-1111-111111111111"},
                },
            },
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
    stdout = io.StringIO()
    assert serve_stdio(stdin=stdin, stdout=stdout) == 0

    lines = [json.loads(line) for line in stdout.getvalue().splitlines() if line.strip()]
    assert len(lines) == 5
    assert lines[0]["result"]["protocolVersion"] == MCP_PROTOCOL_VERSION
    assert lines[1]["result"] == {}
    assert len(lines[2]["result"]["tools"]) >= 4
    assert lines[3]["result"]["structuredContent"]["action"] == "audit"
    assert lines[4]["result"]["structuredContent"]["valid"] is False
