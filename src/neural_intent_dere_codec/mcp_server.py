"""MCP 2026-07-28 stdio JSON-RPC 2.0 server for neural-intent-dere-codec."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from . import __version__
from .engine import (
    bind_entity_uri,
    decode_neural_frame,
    encode_neural_frame,
    verify_dere_binding,
)

MCP_PROTOCOL_VERSION = "2026-07-28"
MAX_FRAME_BYTES = 4 * 1024 * 1024  # 4 MiB guard

TOOLS: list[dict[str, Any]] = [
    {
        "name": "encode_neural_frame",
        "description": "Encode a natural-language directive into a Fillmore case-grammar frame.",
        "inputSchema": {
            "type": "object",
            "properties": {"directive": {"type": "string"}, "default_agent": {"type": "string"}},
            "required": ["directive"],
        },
    },
    {
        "name": "decode_neural_frame",
        "description": "Decode a compact Neural Tongue wire string into a typed frame.",
        "inputSchema": {
            "type": "object",
            "properties": {"wire": {"type": "string"}},
            "required": ["wire"],
        },
    },
    {
        "name": "bind_entity_uri",
        "description": "Create and validate a ground-truth de re entity-to-URI binding.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string"},
                "uri": {"type": "string"},
                "entity_type": {"type": "string"},
                "sha256_pin": {"type": "string"},
            },
            "required": ["symbol", "uri"],
        },
    },
    {
        "name": "verify_dere_binding",
        "description": "Verify tool-call arguments against ground-truth de re entity bindings.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tool_args": {"type": "object"},
                "registry": {"type": "object"},
                "required_slots": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["tool_args", "registry"],
        },
    },
]


def _jsonrpc_error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _jsonrpc_result(req_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "encode_neural_frame":
        return encode_neural_frame(
            directive=str(args["directive"]),
            default_agent=str(args.get("default_agent", "agent")),
        ).to_dict()

    if name == "decode_neural_frame":
        return decode_neural_frame(str(args["wire"])).to_dict()

    if name == "bind_entity_uri":
        return bind_entity_uri(
            symbol=str(args["symbol"]),
            uri=str(args["uri"]),
            entity_type=str(args.get("entity_type", "resource")),
            sha256_pin=str(args.get("sha256_pin", "")),
        ).to_dict()

    if name == "verify_dere_binding":
        tool_args = args.get("tool_args")
        raw_reg = args.get("registry")
        if not isinstance(tool_args, dict) or not isinstance(raw_reg, dict):
            raise ValueError("'tool_args' and 'registry' must be objects")
        registry = {
            str(sym): bind_entity_uri(
                symbol=str(sym),
                uri=str(info["uri"]) if isinstance(info, dict) else str(info),
            )
            for sym, info in raw_reg.items()
        }
        req_slots = (
            [str(s) for s in args["required_slots"]]
            if isinstance(args.get("required_slots"), list)
            else None
        )
        return verify_dere_binding(tool_args, registry, required_slots=req_slots).to_dict()

    raise KeyError(f"Unknown tool: {name}")


def handle_request(raw_line: str) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 request line."""
    if len(raw_line.encode("utf-8")) > MAX_FRAME_BYTES:
        return _jsonrpc_error(None, -32000, "Frame exceeds 4 MiB limit")

    try:
        msg = json.loads(raw_line)
    except json.JSONDecodeError as exc:
        return _jsonrpc_error(None, -32700, f"Parse error: {exc}")

    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
        return _jsonrpc_error(None, -32600, "Invalid JSON-RPC 2.0 request")

    req_id = msg.get("id")
    method = msg.get("method")
    params = msg.get("params") or {}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return _jsonrpc_result(
            req_id,
            {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {
                    "name": "neural-intent-dere-codec-mcp",
                    "version": __version__,
                },
            },
        )

    if method == "ping":
        return _jsonrpc_result(req_id, {})

    if method == "tools/list":
        return _jsonrpc_result(req_id, {"tools": TOOLS})

    if method == "tools/call":
        if not isinstance(params, dict) or "name" not in params:
            return _jsonrpc_error(req_id, -32602, "Missing tool name")
        tool_name = str(params["name"])
        arguments = params.get("arguments") or {}
        if not isinstance(arguments, dict):
            return _jsonrpc_error(req_id, -32602, "Tool arguments must be an object")
        try:
            payload = _call_tool(tool_name, arguments)
        except KeyError as exc:
            return _jsonrpc_error(req_id, -32601, str(exc))
        except (ValueError, TypeError) as exc:
            return _jsonrpc_error(req_id, -32602, f"Invalid arguments: {exc}")
        return _jsonrpc_result(
            req_id,
            {
                "content": [{"type": "text", "text": json.dumps(payload)}],
                "structuredContent": payload,
                "isError": False,
            },
        )

    if req_id is None:
        return None
    return _jsonrpc_error(req_id, -32601, f"Method not found: {method}")


def serve_stdio(stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout) -> int:
    """Run MCP 2026-07-28 stdio loop until EOF."""
    while True:
        line = stdin.readline(MAX_FRAME_BYTES + 2)
        if not line:
            break
        stripped = line.rstrip("\r\n")
        if not stripped:
            continue
        response = handle_request(stripped)
        if response is not None:
            stdout.write(json.dumps(response) + "\n")
            stdout.flush()
    return 0


def main() -> int:
    """Entrypoint for neural-intent-dere-codec-mcp."""
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
