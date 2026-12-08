---
name: intentcodec
description: Encode/decode Fillmore case-grammar Neural Tongue semantic frames and verify de re vs de dicto entity/URI bindings.
---

# intentcodec

Zero-dependency Python 3.11+ OSS Apache-2.0 codec for symbolic agent intent and referential binding verification.

## CLI Commands

- `intentcodec encode --directive <STR>`
- `intentcodec decode --frame-str <STR>`
- `intentcodec verify-dere --tool-call-json <PATH> --registry-json <PATH>`
- `intentcodec check-license [--token <TOKEN>]`

## MCP Server (`intentcodec-mcp`)

Protocol: MCP `2026-07-28` stdio JSON-RPC 2.0 (4 MiB frame guard).
Tools: `encode_neural_frame`, `decode_neural_frame`, `verify_dere_binding`, `bind_entity_uri`.
