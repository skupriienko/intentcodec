"""Quickstart example for intentcodec."""

from intentcodec import (
    bind_entity_uri,
    decode_neural_frame,
    encode_neural_frame,
    verify_dere_binding,
)

frame = encode_neural_frame("deploy service-api to prod-cluster", default_agent="deployer")
decoded = decode_neural_frame(frame.compact_wire)
assert decoded.action == frame.action  # noqa: S101

reg = {"target": bind_entity_uri("prod-cluster", "urn:cluster:prod-eu-1")}
res = verify_dere_binding({"target": "urn:cluster:prod-eu-1"}, reg, required_slots=["target"])
assert res.valid is True  # noqa: S101
print("intentcodec quickstart OK:", frame.compact_wire)
