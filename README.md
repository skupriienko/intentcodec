# Neural Intent & De Re Codec

Fillmore case-grammar symbolic intent codec and De Re vs. De Dicto entity/URI referential binding verifier.

[![CI](https://github.com/skupriienko/neural-intent-dere-codec/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/neural-intent-dere-codec/actions/workflows/ci.yml) [![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/) [![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-2ea44f.svg)](pyproject.toml) [![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-6f42c1.svg)](https://modelcontextprotocol.io/) [![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-ff69b4.svg)](https://skupriienko.github.io/#ai-lab)

## Why It Exists & First-Principles Architecture

Natural-language agent directives often conflate descriptive labels (*de dicto*) with canonical resource identifiers (*de re*), leading to wrong-target tool invocations. `neural-intent-dere-codec` encodes directives into compact Fillmore case-grammar wire frames and deterministically verifies every tool call's entity/URI bindings against an authoritative registry.

| Module | Responsibility |
| :--- | :--- |
| `engine.py` | Fillmore case-grammar encoder/decoder and *de re* URI/entity binding verifier |
| `models.py` | Typed models (`NeuralFrame`, `EntityBinding`, `DeReVerificationResult`, `BindingIssue`, `CASE_ROLES`) |
| `cli.py` | CLI with `encode`, `decode`, `verify-dere`, and `check-license` subcommands |
| `mcp_server.py` | Stdio JSON-RPC 2.0 MCP server (`2026-07-28`) exposing 4 codec & binding tools |
| `license_guard.py` | Apache-2.0 open-source license status helper |

## Installation

```bash
pip install "git+https://github.com/skupriienko/neural-intent-dere-codec.git"
```

## CLI Quickstart

```bash
python -m neural_intent_dere_codec.cli encode --directive "Deploy service alpha to staging" --agent deployer
python -m neural_intent_dere_codec.cli decode --frame-str "AGENT=deployer|ACTION=deploy|PATIENT=service_alpha"
python -m neural_intent_dere_codec.cli verify-dere --tool-call-json call.json --registry-json registry.json
python -m neural_intent_dere_codec.cli check-license
```

## Python API Quickstart

```python
from neural_intent_dere_codec import (
    encode_neural_frame,
    decode_neural_frame,
    bind_entity_uri,
    verify_dere_binding,
)

frame = encode_neural_frame("Archive old logs in bucket-a", agent="archiver")
binding = bind_entity_uri("bucket-a", "s3://prod-archive/bucket-a")
```

## MCP Server Configuration

`neural-intent-dere-codec` ships a zero-dependency stdio JSON-RPC 2.0 MCP server (`2026-07-28`) exposing: `encode_neural_frame`, `decode_neural_frame`, `bind_entity_uri`, `verify_dere_binding`.

```json
{
  "mcpServers": {
    "neural-intent-dere-codec": {
      "command": "neural-intent-dere-codec-mcp",
      "args": []
    }
  }
}
```

## License

Licensed under **Apache-2.0**. See [LICENSE](LICENSE) for full terms.
