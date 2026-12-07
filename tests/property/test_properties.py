"""Property-based invariant tests for Neural Tongue roundtrips and wire escaping."""

from __future__ import annotations

from neural_intent_dere_codec import decode_neural_frame, encode_neural_frame


def test_property_roundtrip_preserves_core_slots() -> None:
    directives = (
        "deploy service_a using helm in prod_cluster",
        "patch auth_module with regression_test",
        "audit ledger_db for compliance without downtime",
    )
    for d in directives:
        f = encode_neural_frame(d)
        rt = decode_neural_frame(f.compact_wire)
        assert rt.agent == f.agent
        assert rt.action == f.action
        assert rt.patient == f.patient
        assert rt.instrument == f.instrument
        assert rt.locative == f.locative
        assert rt.goal == f.goal
        assert rt.constraint == f.constraint


def test_property_wire_escaping_handles_pipes_and_equals() -> None:
    f = encode_neural_frame("query a=1|2 in store")
    rt = decode_neural_frame(f.compact_wire)
    assert rt.patient == "a=1|2"
    assert rt.locative == "store"


def test_property_frame_digest_deterministic() -> None:
    f1 = encode_neural_frame("verify contract_pdf in vault")
    f2 = encode_neural_frame("verify contract_pdf in vault")
    assert f1.frame_digest == f2.frame_digest
    assert len(f1.frame_digest) == 64
