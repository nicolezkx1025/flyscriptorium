from examples.quickstart import run
import json

def test_demo_replays_real_engine_and_writes_consistent_artifacts(tmp_path):
    a = run(7, tmp_path / "a")
    b = run(7, tmp_path / "b")
    assert a["counts"] == b["counts"]
    assert a["winner"] == b["winner"]
    assert sum(a["counts"]) > 0
    assert len(a["counts"]) == 3
    assert a["synthetic_demo"] is True
    events = [json.loads(s) for s in (tmp_path/"a/events.jsonl").read_text().splitlines()]
    assert [e["t"] for e in events] == sorted(e["t"] for e in events)
    assert any(e["kind"] == "decision" for e in events)
