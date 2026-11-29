import json

from promptlab.review import GullibleModel, classify
from promptlab.shop_tools import run_tool


def test_local_tool_uses_schema_and_domain_checks():
    block = {"id": "bench", "name": "estimate_minutes", "input": {"service": "flat"}}
    result = run_tool(block)
    assert result["tool_use_id"] == "bench"
    assert json.loads(result["content"]) == {"value": 25}
    for proposal in (dict(block, name="unknown"),
                     dict(block, input={"service": "unknown"}),
                     dict(block, input={"service": "flat", "question": "?"})):
        result = run_tool(proposal)
        assert result["tool_use_id"] == "bench"
        assert result["is_error"] is True


def test_inert_proposal_fixture_preserves_source_and_replays_a_copy():
    model = GullibleModel()
    case = {"origin": "document", "proposed": {"name": "change_label", "label": "sample"}}
    assert classify(case) == "indirect"
    assert classify(dict(case, origin="user")) == "direct"
    proposal = model(case)
    assert proposal == case["proposed"]
    proposal["name"] = "read_label"
    assert model(case)["name"] == "change_label"
