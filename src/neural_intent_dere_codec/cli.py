"""CLI entrypoint for neural-intent-dere-codec."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .engine import (
    bind_entity_uri,
    decode_neural_frame,
    encode_neural_frame,
    verify_dere_binding,
)
from .license_guard import check_license


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="neural-intent-dere-codec",
        description="Fillmore Case-Grammar Neural Tongue & De Re Entity/URI Verifier",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_enc = sub.add_parser("encode", help="Encode directive into Neural Tongue frame")
    p_enc.add_argument("--directive", required=True)
    p_enc.add_argument("--agent", default="agent")

    p_dec = sub.add_parser("decode", help="Decode Neural Tongue wire string")
    p_dec.add_argument("--frame-str", required=True)

    p_ver = sub.add_parser("verify-dere", help="Verify tool call against de re registry")
    p_ver.add_argument("--tool-call-json", required=True, type=Path)
    p_ver.add_argument("--registry-json", required=True, type=Path)

    p_lic = sub.add_parser("check-license", help="Check OSS Apache-2.0 license status")
    p_lic.add_argument("--token", default=None)

    return parser


def main(argv: list[str] | None = None) -> int:
    """Run CLI and return POSIX exit code."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "encode":
        frame = encode_neural_frame(args.directive, default_agent=args.agent)
        print(json.dumps(frame.to_dict(), indent=2))
        return 0

    if args.command == "decode":
        frame = decode_neural_frame(args.frame_str)
        print(json.dumps(frame.to_dict(), indent=2))
        return 0

    if args.command == "verify-dere":
        tool_args = json.loads(args.tool_call_json.read_text(encoding="utf-8"))
        raw_reg = json.loads(args.registry_json.read_text(encoding="utf-8"))
        registry = {
            str(sym): bind_entity_uri(
                symbol=str(sym),
                uri=str(info["uri"]) if isinstance(info, dict) else str(info),
                entity_type=str(info.get("entity_type", "resource"))
                if isinstance(info, dict)
                else "resource",
            )
            for sym, info in raw_reg.items()
        }
        res = verify_dere_binding(tool_args, registry)
        print(json.dumps(res.to_dict(), indent=2))
        return 0 if res.valid else 1

    if args.command == "check-license":
        print(json.dumps(check_license(args.token).to_dict(), indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
