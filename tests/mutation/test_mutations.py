"""Mutation-killing tests for de dicto rejection, unregistered URIs, and missing slots."""

from __future__ import annotations

from neural_intent_dere_codec import bind_entity_uri, verify_dere_binding


def test_mutation_de_dicto_description_rejected() -> None:
    reg = {"doc_1": bind_entity_uri("doc_1", "urn:uuid:11111111-1111-1111-1111-111111111111")}
    res = verify_dere_binding(
        tool_args={"document": "the latest invoice document"},
        registry=reg,
    )
    assert res.valid is False
    assert res.mode == "DE_DICTO_REJECTED"
    assert any(i.code == "DE_DICTO_DESCRIPTION" for i in res.issues)


def test_mutation_hallucinated_uri_rejected() -> None:
    reg = {"doc_1": bind_entity_uri("doc_1", "https://vault.example.com/doc_1")}
    res = verify_dere_binding(
        tool_args={"document": "https://vault.example.com/hallucinated_doc"},
        registry=reg,
    )
    assert res.valid is False
    assert any(i.code == "UNREGISTERED_URI" for i in res.issues)


def test_mutation_missing_required_slot_detected() -> None:
    reg = {"doc_1": bind_entity_uri("doc_1", "https://vault.example.com/doc_1")}
    res = verify_dere_binding(
        tool_args={"document": "doc_1"},
        registry=reg,
        required_slots=["document", "signer"],
    )
    assert res.valid is False
    assert any(i.code == "MISSING_REQUIRED_SLOT" and i.slot == "signer" for i in res.issues)
