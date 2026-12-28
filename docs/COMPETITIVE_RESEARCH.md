# intentcodec — Competitive Research (2024–2026)

## Executive Summary

Tool-using LLM agents suffer from two recurring directive failures: **bloated natural-language instructions** that waste context tokens across multi-step loops, and **hallucinated `de dicto` entity names** (e.g., passing `"prod"` instead of the exact canonical resource URI `"urn:cluster:prod-eu-1"`). Existing approaches split into **token-level prompt compressors** (`microsoft/LLMLingua`, `CompactPrompt`, `TwoTrim`), **experimental LLM intermediate representations** (`mithatb/compact-llm-ir`), **full NLP parsers** (`spaCy`, `Stanza`), and **binary serializers** (`Protobuf`, `MessagePack`). `intentcodec` (`v0.1.2`) occupies the **deterministic Fillmore case-grammar wire codec + rigid `de re` URI ground-truth verifier** niche with zero runtime dependencies.

## Key Research & Ecosystem Findings (Cited)

1. **Prompt Compression Toolkits (`microsoft/LLMLingua`):** Uses a small language model to compute token importance and prune redundant tokens under a target budget, supporting structured `<llmlingua>` segmentation tags (<https://github.com/microsoft/LLMLingua>).
2. **Proxy-Based Context Compression (`overseek944/twotrim`):** Acts as middleware/SDK intercepting RAG context payloads and scoring semantic relevance before hitting commercial LLM APIs (<https://github.com/overseek944/twotrim>).
3. **Experimental LLM Intermediate Representations (`mithatb/compact-llm-ir`):** Explores model-agnostic, token-efficient task IRs sitting between LLMs and execution runtimes, highlighting the practical trade-offs of forcing models to emit terse IR syntax (<https://github.com/mithatb/compact-llm-ir>).
4. **Unified Compression Pipelines (`CompactPrompt`):** Combines dependency-driven phrase pruning, reversible n-gram encoding, and quantization to shrink LLM prompts and data (<https://github.com/chirindaopensource/compact_prompt_unified_pipeline_prompt_data_compression_LLM_workflows>).
5. **Linguistic Case Grammar (Fillmore) vs Raw Prose:** Representing directives explicitly as `(action, agent, target, ...)` case-role frames eliminates ambiguity about *who* acts on *what* before a tool executes.
6. **Rigid `De Re` Grounding vs `De Dicto` Descriptions:** Binding natural-language aliases strictly to canonical URNs/URIs in an authoritative registry prevents hallucinated or cross-region resource references before side effects occur.

## Competitor & Adjacent Ecosystem Profiles

### 1. `microsoft/LLMLingua` & `LongLLMLingua`
- **Stack:** Python / PyTorch / HuggingFace small language models (SLMs).
- **Strengths:** State-of-the-art token-level prompt compression for long RAG documents and verbose natural-language context windows.
- **Weaknesses:** Requires ML models/GPU for fast inference; lossy probabilistic pruning does not enforce Fillmore case-role structure or verify rigid `de re` URI bindings against a registry.

### 2. `mithatb/compact-llm-ir`
- **Stack:** Experimental open-source intermediate representation (LIR) specification and tooling.
- **Strengths:** Thoughtfully explores compact, model-agnostic IRs between LLMs and execution environments, publishing candid empirical trade-offs.
- **Weaknesses:** Research prototype focused on general task IR rather than a zero-dependency Python `de re` URI ground-truth binding verifier with an MCP server.

### 3. `spaCy` / `Stanza` (NLP Dependency Parsers)
- **Stack:** Python / Cython (`spaCy`) or PyTorch (`Stanza`).
- **Strengths:** Comprehensive tokenization, POS tagging, dependency parsing, lemmatization, and NER across broad natural language.
- **Weaknesses:** Heavy installation footprint and probabilistic model downloads; does not emit compact agent wire frames or verify authoritative URI registries.

### 4. `Protobuf` / `MessagePack` (Binary Serializers)
- **Stack:** Schema-compiled binary codecs (`protoc`) or compact binary JSON replacements.
- **Strengths:** Minimal byte size and high-speed serialization between compiled microservices.
- **Weaknesses:** Opaque binary payloads that cannot be read directly in LLM prompts or shell logs; no built-in natural-language-to-case-grammar encoder.

## Competitive Comparison Matrix (8 Dimensions)

| Dimension | `intentcodec` | `LLMLingua` | `compact-llm-ir` | `spaCy` / `Stanza` | `Protobuf` / `MsgPack` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Runtime Footprint** | Zero deps (Python 3.11+) | PyTorch + SLM | Lightweight IR | Cython / PyTorch | Codegen / C ext |
| **2. Fillmore Case-Grammar Frame** | Native (`NeuralFrame`) | None | Task IR only | Dep. parse only | Manual schema |
| **3. Rigid `De Re` URI Binding** | Native (`verify_dere_binding`) | None | None | None | None |
| **4. Human/LLM-Readable Wire** | Yes (`compact_wire`) | Yes (pruned text) | Yes (terse IR) | N/A | No (binary) |
| **5. Long RAG Doc Compression** | No (directives only) | Yes (gold standard) | Partial | No | Size only |
| **6. Full Linguistic Dep. Parsing** | No | No | No | Yes (gold standard) | No |
| **7. Sub-Millisecond Microservice Wire** | Python stdlib | No (SLM pass) | Partial | No (model pass) | Yes (native) |
| **8. Built-In Stdio MCP Server** | Native (`intentcodec-mcp`) | None | None | None | None |

## When Competitors Are Strictly Superior

- **Choose `microsoft/LLMLingua` / `LongLLMLingua`** when compressing multi-thousand-token RAG documents or long prose passages where semantic token pruning is needed.
- **Choose `spaCy` or `Stanza`** when you need broad natural-language dependency parsing, POS tagging, lemmatization, or NER over arbitrary prose.
- **Choose `Protobuf` or `MessagePack`** when you need compact, high-throughput binary wire serialization between compiled microservices.
- **Choose vector similarity search** when fuzzy semantic matching—not strict ground-truth URI verification—is desired.

## Architectural Deep-Dive: `De Re` vs `De Dicto` in Tool Calling

In philosophy of language, a **`de dicto`** reference describes an object by how a speaker thinks of it (e.g., `"the prod cluster"`), whereas a **`de re`** reference points rigidly to the actual entity (e.g., `"urn:cluster:prod-eu-1"`). LLM tool-calling bugs routinely occur when an agent emits a plausible-sounding `de dicto` string that does not match an authoritative resource—or silently targets the wrong region. `intentcodec` forces every required slot through `bind_entity_uri()` and `verify_dere_binding()` so execution proceeds only when every URI resolves cleanly inside the trusted registry.

## Threat Model & Non-Goals

- **In Scope:** Hallucinated resource aliases, missing required case-role slots, unbound entity references, and verbose directive bloat in structured agent handoffs.
- **Out of Scope:** Long-document RAG compression, arbitrary prose syntax parsing, binary microservice RPC, and probabilistic vector entity linking.

## Adoption & Integration Checklist

1. Install `intentcodec` (`pip install -e .`, zero runtime dependencies, Python `>=3.11`).
2. Run `python examples/quickstart.py` and `intentcodec --help` to confirm local execution.
3. Encode structured directives via `intentcodec encode` / `encode_neural_frame()` before multi-agent handoffs.
4. Build an authoritative `EntityBinding` registry mapping known aliases to canonical URIs/URNs.
5. Gate tool execution with `verify_dere_binding(..., required_slots=[...])` so unbound names fail closed.
6. Register `intentcodec-mcp` (`MCP 2026-07-28`) in your MCP client configuration.

## Frequently Asked Architectural Questions

- **Does `intentcodec` require an LLM or GPU?** No. Encoding, decoding, and `de re` verification are 100% deterministic pure-Python stdlib operations.
- **Can `intentcodec` replace `spaCy` or `Stanza`?** No. It targets concise structured agent directives and URI binding checks, not arbitrary linguistic parsing.
- **What happens if a required slot is missing?** `verify_dere_binding()` returns `DeReVerificationResult(valid=False, ...)` with explicit `BindingIssue` details.
- **Is `compact_wire` binary?** No. It is a human- and LLM-readable compact text representation designed for round-trip fidelity.
- **Which MCP entrypoint is included?** `intentcodec-mcp` serves deterministic encode/decode/verify tools over stdio JSON-RPC 2.0.

## Evidence Notes & Methodology

- Prompt-compression and IR comparisons draw directly from public GitHub repositories (`microsoft/LLMLingua`, `mithatb/compact-llm-ir`, `overseek944/twotrim`, `CompactPrompt`).
- Local API symbols and CLI subcommands match `src/intentcodec/` and `pyproject.toml` (`v0.1.2`).
- No speculative compression percentages or unverified benchmarks are claimed.

## Example Case-Grammar Transformation

- **Input Directive:** `"deploy service-api to prod-cluster"` (`default_agent="deployer"`)
- **Encoded `NeuralFrame`:** Captures `action`, `agent` (`deployer`), and target/patient slots in a concise `compact_wire` representation.
- **Round-Trip Verification:** `decode_neural_frame(frame.compact_wire).action == frame.action`.
- **`De Re` Binding Check:** `bind_entity_uri("prod-cluster", "urn:cluster:prod-eu-1")` followed by `verify_dere_binding({"target": "urn:cluster:prod-eu-1"}, reg, required_slots=["target"])` returns `valid = True`.
- **Fail-Closed Rejection:** Passing an unknown alias or omitting a required slot returns `valid = False` with explicit `BindingIssue` diagnostics.

## Research Limitations & Future Work

- **Complex Subordinate Clauses:** `intentcodec` targets concise operational directives rather than arbitrary literary or multi-sentence prose.
- **Multi-Language Support:** Fillmore case-role parsing patterns currently focus on English operational verbs and prepositions.
- **Dynamic Registry Sync:** Production orchestrators should refresh the `EntityBinding` registry from authoritative cloud/CMDB inventories before calling `verify_dere_binding()`.
- **Schema Evolution:** Versioning `compact_wire` formats ensures backward compatibility across heterogeneous agent fleets.

## Ecosystem Selection Summary

- **`microsoft/LLMLingua`**: Best for compressing long RAG documents and verbose natural-language context windows.
- **`mithatb/compact-llm-ir`**: Best reference for experimental compact LLM task intermediate representations.
- **`spaCy` / `Stanza`**: Best for broad linguistic dependency parsing, POS tagging, and NER.
- **`Protobuf` / `MessagePack`**: Best for compact binary microservice serialization.
- **`intentcodec`**: Best zero-dependency Python Fillmore wire codec + rigid `de re` URI ground-truth verifier with stdio MCP.

## Verified Primary Sources (2024–2026)

1. **`microsoft/LLMLingua`** (Prompt & context compression toolkit) — <https://github.com/microsoft/LLMLingua>
2. **`mithatb/compact-llm-ir`** (Experimental compact LLM intermediate representation) — <https://github.com/mithatb/compact-llm-ir>
3. **`overseek944/twotrim`** (Middleware context compression proxy) — <https://github.com/overseek944/twotrim>
4. **`CompactPrompt`** (Unified prompt and data compression pipeline) — <https://github.com/chirindaopensource/compact_prompt_unified_pipeline_prompt_data_compression_LLM_workflows>
5. **`spaCy`** (Industrial-strength NLP parsing library) — <https://spacy.io/>
6. **Protocol Buffers (`Protobuf`)** (Binary serialization comparison baseline) — <https://protobuf.dev/>

## Related Documentation

- [README.md](../README.md) — Overview, Quickstart, CLI, and MCP usage
- [ARCHITECTURE.md](ARCHITECTURE.md) — System topology, module breakdown, and AIAG-VDA FMEA
- [spec.md](spec.md) — Full technical specification
- [examples/quickstart.py](../examples/quickstart.py) — Runnable round-trip & `de re` binding example
- [pyproject.toml](../pyproject.toml) — Package metadata, CLI scripts, and quality checks
- [LICENSE](../LICENSE) — Apache-2.0 license terms
- [tests/](../tests/) — Unit and integration test suite (`pytest -q`)
- [src/intentcodec/engine.py](../src/intentcodec/engine.py) — Fillmore codec and `de re` binding verifier
