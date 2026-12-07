"""Unit tests for Neural Tongue codec and De Re referential binding verifier."""

from __future__ import annotations

from neural_intent_dere_codec import (
    bind_entity_uri,
    check_license,
    decode_neural_frame,
    encode_neural_frame,
    verify_dere_binding,
)


def test_encode_and_decode_neural_frame() -> None:
    frame = encode_neural_frame(
        "auditor: validate invoice_xml using schema_v2 in eu_vault for compliance without mutation"
    )
    assert frame.agent == "auditor"
    assert frame.action == "validate"
    assert frame.patient == "invoice_xml"
    assert frame.instrument == "schema_v2"
    assert frame.locative == "eu_vault"
    assert frame.goal == "compliance"
    assert frame.constraint == "mutation"
    assert frame.compression_ratio > 1.0

    decoded = decode_neural_frame(frame.compact_wire)
    assert decoded.agent == frame.agent
    assert decoded.action == frame.action
    assert decoded.patient == frame.patient
    assert decoded.frame_digest == frame.frame_digest


def test_bind_entity_uri_and_verify_dere() -> None:
    doc_uri = "urn:uuid:11111111-1111-1111-1111-111111111111"
    reg = {
        "invoice_doc": bind_entity_uri("invoice_doc", doc_uri),
        "schema_v2": bind_entity_uri("schema_v2", "https://schemas.example.com/v2.xsd"),
    }
    res = verify_dere_binding(
        tool_args={"document": "invoice_doc", "schema": "https://schemas.example.com/v2.xsd"},
        registry=reg,
    )
    assert res.valid is True
    assert res.mode == "DE_RE"
    assert res.verified_slots["document"] == doc_uri


def test_encode_implicit_verb_and_default_agent() -> None:
    frame = encode_neural_frame("deploy api_gateway to prod", default_agent="deployer")
    assert frame.agent == "deployer"
    assert frame.action == "deploy"
    assert frame.patient == "api_gateway"
    assert frame.goal == "prod"


def test_encode_leading_agent_without_colon() -> None:
    frame = encode_neural_frame("builder compile module_x with clang")
    assert frame.agent == "builder"
    assert frame.action == "compile"
    assert frame.patient == "module_x"
    assert frame.instrument == "clang"


def test_verify_dere_unbound_symbol_and_empty_slot() -> None:
    reg = {"doc_1": bind_entity_uri("doc_1", "https://vault.example.com/doc_1")}
    res = verify_dere_binding({"a": "unknown_sym", "b": "   "}, reg)
    assert res.valid is False
    codes = {i.code for i in res.issues}
    assert "UNBOUND_SYMBOL" in codes
    assert "EMPTY_SLOT_VALUE" in codes


def test_license_guard_oss_apache() -> None:
    status = check_license()
    assert status.authorized is True
    assert status.tier == "oss-apache-2.0"
