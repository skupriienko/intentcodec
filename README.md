# intentcodec

[![CI](https://github.com/skupriienko/intentcodec/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/intentcodec/actions/workflows/ci.yml) ![Version v0.1.1](https://img.shields.io/badge/version-v0.1.1-blue.svg) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg) ![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-2ea44f.svg) ![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-6f42c1.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-ff69b4.svg)](https://skupriienko.github.io/#ai-lab)


`intentcodec` is a deterministic, zero-runtime-dependency local verification engine with CLI and stdio MCP interfaces.

## The Problem
Stop LLM tool-call hallucinations and bloated natural-language agent directives: Fillmore case-grammar compact wire codec and rigid de re URI ground-truth binding verifier.

## Installation

```bash
pip install -e .
```

## Quickstart

Run the verified quickstart script:

```bash
python examples/quickstart.py
intentcodec --help
```

```python
"""Quickstart example for intentcodec."""

from intentcodec import (
    bind_entity_uri,
    decode_neural_frame,
    encode_neural_frame,
    verify_dere_binding,
)

frame = encode_neural_frame("deploy service-api to prod-cluster", default_agent="deployer")
decoded = decode_neural_frame(frame.compact_wire)
assert decoded.action == frame.action

reg = {"target": bind_entity_uri("prod-cluster", "urn:cluster:prod-eu-1")}
res = verify_dere_binding({"target": "urn:cluster:prod-eu-1"}, reg, required_slots=["target"])
assert res.valid is True
print("intentcodec quickstart OK:", frame.compact_wire)
```

## Technical Architecture & Specialist Reference

See [docs/spec.md](docs/spec.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), and [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md) for the full specification.

## Competitive Comparison Matrix

| Capability | `intentcodec` | Raw JSON/Prose Prompts | Generic Parsers (spaCy) |
| :--- | :---: | :---: | :---: |
| Fillmore case-grammar compact wire codec | Yes | No | No |
| Rigid de re URI ground-truth binding | Yes | No | No |
| Zero-dep Python + MCP stdio server | Yes | N/A | No |

| Component | Responsibility |
| :--- | :--- |
| `engine.py` | Fillmore case-grammar encoder/decoder (`encode_neural_frame`, `decode_neural_frame`) and de re binding verifier (`bind_entity_uri`, `verify_dere_binding`). |
| `models.py` | Typed models (`NeuralFrame`, `EntityBinding`, `BindingIssue`, `DeReVerificationResult`). |
| `cli.py` & `mcp_server.py` | CLI (`encode`, `decode`, `verify-dere`, `check-license`) and MCP server. |

- **CLI subcommands:** `encode`, `decode`, `verify-dere`, `check-license`
- **MCP server:** `intentcodec-mcp` (stdio JSON-RPC 2.0)

## When NOT to Use

- You need a general-purpose natural language parser (spaCy/Stanza) or binary protobuf/msgpack serializer.
- Your agent tools do not use URI/resource bindings.
- You want semantic vector similarity rather than strict ground-truth registry verification.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/
