# intentcodec — Architecture

`intentcodec` (`v0.1.2`) is a zero-dependency Python `>=3.11` deterministic encoder/decoder and grounding verifier designed to stop LLM tool-call hallucinations and shrink bloated natural-language agent directives. It combines a **Fillmore case-grammar compact wire codec** (`encode_neural_frame` / `decode_neural_frame`) with a strict **`de re` URI ground-truth binding verifier** (`bind_entity_uri` / `verify_dere_binding`), exposed via CLI (`intentcodec`) and stdio MCP (`intentcodec-mcp`).

## System Topology & Dataflow

```text
+-------------------------------------------------------------------------+
|              Caller: Orchestrator / Agent / CI Gate                     |
|   `intentcodec encode | decode | verify-dere | check-license`           |
|   `intentcodec-mcp` (Stdio JSON-RPC 2.0 MCP server)                     |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                      src/intentcodec/models.py                          |
|   NeuralFrame, EntityBinding, BindingIssue, DeReVerificationResult      |
+------------------------------------+------------------------------------+
                                     |
        +----------------------------+----------------------------+
        |                                                         |
        v                                                         v
+----------------------------------+   +----------------------------------+
|  engine.py: Fillmore Wire Codec  |   |  engine.py: De Re URI Verifier   |
|  - encode_neural_frame(text,     |   |  - bind_entity_uri(alias, urn)   |
|    default_agent=...)            |   |  - verify_dere_binding(slots,    |
|  - decode_neural_frame(wire)     |   |    registry, required_slots=...) |
|  -> compact_wire round-trip      |   |  -> DeReVerificationResult       |
+----------------------------------+   +----------------------------------+
        |                                                         |
        +----------------------------+----------------------------+
                                     |
                                     v
             +-----------------------------------------------+
             |  cli.py (`intentcodec`) & mcp_server.py       |
             |  (4 CLI subcommands, zero runtime deps)       |
             +-----------------------------------------------+
```

## Module Breakdown

### 1. `src/intentcodec/models.py` — Typed Data Models
- **`NeuralFrame`**: Structured semantic frame capturing `action`, case-role slots (such as `agent`, target/patient), and serialized `compact_wire` representation.
- **`EntityBinding`**: Maps a human/LLM-facing alias (e.g., `"prod-cluster"`) to an authoritative canonical URI/URN (e.g., `"urn:cluster:prod-eu-1"`).
- **`BindingIssue`**: Structured diagnostic record identifying unbound, missing, or mismatched entity slots.
- **`DeReVerificationResult`**: Returns `valid: bool` alongside any `BindingIssue` diagnostics.

### 2. `src/intentcodec/engine.py` — Codec & Grounding Verifier
- **`encode_neural_frame(directive, default_agent=...)`**: Parses concise action directives into structured Fillmore case-grammar `NeuralFrame` objects with a compact wire string (`compact_wire`).
- **`decode_neural_frame(compact_wire)`**: Deterministically decodes `compact_wire` back into a `NeuralFrame`, preserving `action` and case-role slots on round-trip.
- **`bind_entity_uri(alias, canonical_uri)`**: Constructs an `EntityBinding` linking natural-language entity names to rigid `de re` canonical URIs/URNs.
- **`verify_dere_binding(slot_values, registry, required_slots=...)`**: Verifies that every required slot resolves strictly to an authoritative ground-truth URI in `registry`, rejecting hallucinated aliases, typos, or unbound references fail-closed.

### 3. `src/intentcodec/cli.py` and `src/intentcodec/mcp_server.py`
- **`intentcodec`**: CLI exposing 4 subcommands: `encode`, `decode`, `verify-dere`, and `check-license`.
- **`intentcodec-mcp`**: Zero-dependency stdio JSON-RPC 2.0 MCP server (`MCP 2026-07-28`) so AI agents can encode/decode intent frames and verify `de re` URI bindings directly.

### 4. `examples/quickstart.py` and `tests/`
- `examples/quickstart.py`: Demonstrates round-trip encoding/decoding (`"deploy service-api to prod-cluster"`) and `de re` URI verification against `"urn:cluster:prod-eu-1"`.
- `tests/`: Automated suite verified with `pytest -q`, `ruff` (`E`, `F`, `I`, `UP`, `B`, `SIM`), and `mypy --strict`.

## Design Invariants

- **Round-Trip Frame Fidelity:** `decode_neural_frame(encode_neural_frame(x).compact_wire).action == encode_neural_frame(x).action`.
- **Fail-Closed `De Re` Grounding:** Any missing `required_slots` entry or unknown URI/URN outside the authoritative registry returns `valid = False` with explicit `BindingIssue` records.
- **Zero Runtime Dependencies:** Pure Python `>=3.11` stdlib (`dependencies = []`)—no neural tokenizers, spaCy models, or protobuf codegen required.
- **Deterministic Offline Execution:** Identical directives and registries always produce identical wire frames and verification verdicts.
- **Strict Type Safety:** Verified with `mypy --strict` and PEP 561 `py.typed` marker.

## Verification & Quality Gates

- `pytest -q` (configured in `pyproject.toml`, `testpaths = ["tests"]`).
- `ruff check src tests` (line-length 100, Python 3.11 target).
- `mypy --strict src/intentcodec`.

## Failure Modes & Effects Analysis (AIAG-VDA FMEA)

| ID | Failure Mode | Potential Effect | Severity (1-10) | Mitigation |
| :--- | :--- | :--- | :---: | :--- |
| **FM-01** | LLM hallucinates resource name | Tool call targets wrong/nonexistent env | 10 | `verify_dere_binding()` rejects URIs absent from registry |
| **FM-02** | Missing required case-role slot | Ambiguous or destructive tool invocation | 9 | `required_slots` check returns `valid = False` |
| **FM-03** | Ambiguous `de dicto` alias (`"prod"`) | Wrong cluster selected across regions | 9 | Rigid `de re` binding maps alias -> exact `urn:cluster:...` |
| **FM-04** | Malformed `compact_wire` string | Silent partial decode | 8 | `decode_neural_frame()` parses strictly & deterministically |
| **FM-05** | Bloated prose directive across turns | Token waste & instruction drift | 6 | Compact Fillmore wire form reduces directive verbosity |
| **FM-06** | Expecting full natural-language syntax | Unparsed complex subordinate clauses | 6 | Explicit non-goal; use `spaCy`/`Stanza` for full NLP |

## Operational Boundaries

- **Best Fit:** Structured multi-agent command passing, pre-execution URI/URN grounding checks, and deterministic CI/MCP tool-call gating.
- **Not a Replacement For:** General-purpose natural-language parsers (`spaCy`/`Stanza`), binary serialization (`Protobuf`/`MessagePack`), or semantic vector similarity retrieval.

## CLI Subcommand Surface

| Subcommand | Purpose | Output |
| :--- | :--- | :--- |
| `encode` | Encode a natural-language directive into a Fillmore `NeuralFrame` & `compact_wire` | Compact wire / JSON |
| `decode` | Decode a `compact_wire` string back into a structured `NeuralFrame` | Structured frame / JSON |
| `verify-dere` | Verify slot bindings against an authoritative `de re` URI registry | `DeReVerificationResult` |
| `check-license` | Verify local license status | Status receipt |

## Python Package Entrypoints

- `intentcodec = "intentcodec.cli:main"` — CLI entrypoint (`pyproject.toml`).
- `intentcodec-mcp = "intentcodec.mcp_server:main"` — Stdio MCP server entrypoint (`pyproject.toml`).
- `intentcodec = ["py.typed"]` — PEP 561 typed package marker.
- `requires-python = ">=3.11"` with `dependencies = []`.

## Related Documentation

- [README.md](../README.md) — Overview, Quickstart, CLI, and MCP usage
- [spec.md](spec.md) — Full technical specification
- [COMPETITIVE_RESEARCH.md](COMPETITIVE_RESEARCH.md) — Ecosystem research, competitor profiles, and primary citations
