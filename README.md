# neural-intent-dere-codec

Consolidated 2-Idea Symbolic Intent & Referential Binding Engine (OSS `Apache-2.0`):
1. **Neural Tongue (Fillmore Case-Grammar Codec)**: Encodes and decodes compact typed semantic frames (`AGENT`, `ACTION`, `PATIENT`, `INSTRUMENT`, `LOCATIVE`, `GOAL`, `CONSTRAINT`) from natural-language agent directives, measuring compression ratio and slot completeness.
2. **De Re Verifier**: Enforces *de re* rigid designation (verified ground-truth URI/UUID/hash bindings) vs *de dicto* descriptive references, blocking hallucinated identifier substitutions in tool calls.
3. **MCP 2026-07-28 Stdio Server**: `neural-intent-dere-codec-mcp` exposing 4 JSON-RPC 2.0 tools with a 4 MiB frame guard.

## Quick Start

```bash
PYTHONPATH=src pytest -W error
```
