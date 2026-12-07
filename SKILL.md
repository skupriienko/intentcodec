---
name: neural-intent-dere-codec
description: Encode/decode Fillmore case-grammar Neural Tongue semantic frames and verify de re vs de dicto entity/URI bindings.
---

# neural-intent-dere-codec

Zero-dependency Python 3.11+ OSS Apache-2.0 codec for symbolic agent intent and referential binding verification.

## CLI Commands

- `neural-intent-dere-codec encode --directive <STR>`
- `neural-intent-dere-codec decode --frame-str <STR>`
- `neural-intent-dere-codec verify-dere --tool-call-json <PATH> --registry-json <PATH>`
- `neural-intent-dere-codec check-license [--token <TOKEN>]`

## MCP Server (`neural-intent-dere-codec-mcp`)

Protocol: MCP `2026-07-28` stdio JSON-RPC 2.0 (4 MiB frame guard).
Tools: `encode_neural_frame`, `decode_neural_frame`, `verify_dere_binding`, `bind_entity_uri`.
