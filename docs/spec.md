# intentcodec Technical Specification

**Version:** `0.1.1`  
**License:** `Apache-2.0`  
**Package:** `intentcodec`

## 1. Problem & Scope

Stop LLM tool-call hallucinations and bloated natural-language agent directives: Fillmore case-grammar compact wire codec and rigid de re URI ground-truth binding verifier.

## 2. Module Architecture

- **`engine.py`**: Fillmore case-grammar encoder/decoder (`encode_neural_frame`, `decode_neural_frame`) and de re binding verifier (`bind_entity_uri`, `verify_dere_binding`).
- **`models.py`**: Typed models (`NeuralFrame`, `EntityBinding`, `BindingIssue`, `DeReVerificationResult`).
- **`cli.py` & `mcp_server.py`**: CLI (`encode`, `decode`, `verify-dere`, `check-license`) and MCP server.

## 3. CLI & MCP Interface

- **CLI binary:** `intentcodec` (subcommands: `encode`, `decode`, `verify-dere`, `check-license`)
- **MCP server:** `intentcodec-mcp` (stdio JSON-RPC 2.0, protocol `2026-07-28`)

## 4. Invariants

- Zero third-party runtime dependencies (`dependencies = []`).
- Deterministic outputs for identical inputs.
- Strict type checking (`mypy --strict`) and zero-warning test suite (`pytest -q`).
