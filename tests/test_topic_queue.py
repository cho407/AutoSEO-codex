from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins" / "autoseo" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import topic_queue as queue  # noqa: E402

DAY = date(2026, 9, 16)


def candidate(key, **changes):
    return {
        "id": key,
        "topic": "Rain garden",
        "intent": "Planting",
        "keyword": "rain garden plants",
        "question": "Which plants tolerate wet soil?",
        "value_add": "Compare three planting depths",
        "in_scope": True,
        "source_checked_on": "2026-09-15",
        "review_by": "2026-09-16",
        **changes,
    }


def payload(*rows):
    return {"schema_version": 1, "existing": [], "candidates": list(rows)}


def test_cli_matches_editor_keys_preserves_order_and_keeps_demand_unknown(tmp_path, capsys):
    data = payload(
        candidate("a", in_scope=False),
        candidate("b", keyword="different wording", source_checked_on=None),
        candidate("c", intent="Drainage"),
        candidate("d", topic="옥상", source_checked_on=DAY.isoformat()),
        candidate("e", topic="옥상", intent="Drainage"),
    )
    data["existing"] = [{"topic": "  ＲＡＩＮ　 garden ", "intent": "PLANTING "}]
    path = tmp_path / "queue.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    assert queue.main([str(path), "--as-of", DAY.isoformat()]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["as_of"] == DAY.isoformat()
    assert result["demand_status"] == "unknown"
    items = result["items"]
    assert [(row["id"], row["action"]) for row in items] == [
        ("a", "skip"),
        ("b", "review-existing"),
        ("c", "follow-up"),
        ("d", "new"),
        ("e", "follow-up"),
    ]
    assert all(row["reasons"] for row in items)
    assert "source-not-reviewed" in items[1]["reasons"]


def test_first_current_representative_can_follow_incomplete_duplicates():
    data = payload(
        candidate("out", in_scope=False),
        candidate("early", question="  "),
        candidate("old", review_by="2026-09-15"),
        candidate("ready", intent="ＰＬＡＮＴＩＮＧ"),
        candidate("later", value_add="Compare soil types"),
    )
    items = queue.build_queue(data, DAY)["items"]
    assert [row["action"] for row in items] == ["skip", "combine", "combine", "new", "combine"]
    for index in (1, 2, 4):
        assert items[index]["combine_with"] == "ready"
        assert "duplicate-topic-intent" in items[index]["reasons"]
    assert "missing-question" in items[1]["reasons"]
    assert "review-expired" in items[2]["reasons"]


def test_no_current_representative_keeps_duplicate_and_research_reasons():
    first = candidate("a", keyword="\t", value_add="　")
    del first["question"], first["source_checked_on"]
    data = payload(first, candidate("b", source_checked_on="2026-09-17", review_by=None))
    items = queue.build_queue(data, DAY)["items"]
    for row in items:
        assert row["action"] == "research"
        assert "duplicate-topic-intent" in row["reasons"]
        assert "combine_with" not in row
    assert {
        "missing-question",
        "missing-keyword",
        "missing-value-add",
        "source-not-reviewed",
    } <= set(items[0]["reasons"])
    assert {"future-source", "missing-review-by"} <= set(items[1]["reasons"])


def test_gaps_block_recommendations_individually_and_do_not_establish_a_topic():
    data = payload(
        candidate("a", keyword=""),
        candidate("b", intent="Water", source_checked_on=None),
        candidate("c", intent="Space", source_checked_on="2026-09-17", review_by="2026-09-19"),
        candidate("d", intent="Cost", review_by="2026-09-15"),
        candidate("e", intent="Light", review_by=None),
        candidate("f", intent="Design"),
        candidate("g", intent="Soil", value_add=" "),
    )
    items = queue.build_queue(data, DAY)["items"]
    assert [row["action"] for row in items] == ["research"] * 5 + ["new", "research"]


@pytest.mark.parametrize(
    "data",
    [
        {"schema_version": True, "existing": [], "candidates": []},
        {**payload(), "extra": 1},
        {**payload(), "existing": [{"topic": "a", "intent": "b", "extra": 1}]},
        {**payload(), "candidates": {}},
        payload(candidate("a", extra=1)),
        payload(candidate("a"), candidate("a")),
        payload(candidate(" ")),
        payload(candidate("a", topic="　")),
        payload(candidate("a", intent=[])),
        payload(candidate("a", keyword="x" * 501)),
        payload(candidate("a", value_add="＠")),
        payload(candidate("a", in_scope=1)),
        payload(candidate("a", question=42)),
        payload(candidate("a", review_by="2026-02-29")),
        payload(candidate("a", source_checked_on="20260915")),
    ],
)
def test_invalid_contract(data):
    with pytest.raises(ValueError):
        queue.build_queue(data, DAY)


def test_cli_fails_without_partial_output_or_echoing_input(tmp_path, capsys):
    path = tmp_path / "queue.json"
    for raw in (
        b'{"broken":',
        json.dumps(payload(candidate("a"))).encode().replace(b"plants", b"\xff"),
        b'{"schema_version":1,"existing":[],"candidates":[],"existing":[]}',
        json.dumps(payload(candidate("a", extra="private-text"))).encode(),
        b" " * queue.MAX_BYTES + json.dumps(payload()).encode(),
    ):
        path.write_bytes(raw)
        with pytest.raises(SystemExit) as error:
            queue.main([str(path)])
        assert error.value.code == 2
        captured = capsys.readouterr()
        assert not captured.out and "private-text" not in captured.err
    path.write_text(json.dumps(payload()), encoding="utf-8")
    with pytest.raises(SystemExit):
        queue.main([str(path), "--as-of", "2026-1-1"])
    capsys.readouterr()
    assert queue.main([str(path)]) == 0
    assert json.loads(capsys.readouterr().out)["as_of"] == date.today().isoformat()
