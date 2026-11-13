from hospital_fl.report.json_writer import JsonReport, read_events
from hospital_fl.report.observer import EventBus


def test_bus_routes_to_named_and_wildcard_listeners():
    seen = []
    bus = EventBus()
    bus.subscribe("a", lambda e, p: seen.append(("named", e, p)))
    bus.subscribe("*", lambda e, p: seen.append(("any", e, p)))
    bus.publish("a", x=1)
    bus.publish("b", y=2)
    assert seen == [("named", "a", {"x": 1}), ("any", "a", {"x": 1}),
                    ("any", "b", {"y": 2})]


def test_json_report_persists_every_event(tmp_path):
    report = JsonReport(tmp_path / "r.jsonl")
    report("start", {"k": 1})
    report("end", {"k": 2})
    data = read_events(tmp_path / "r.jsonl")
    assert [d["event"] for d in data] == ["start", "end"]
    assert all("time" in d for d in data)


def test_json_report_appends_across_processes(tmp_path):
    JsonReport(tmp_path / "r.jsonl", run_id=7)("first", {})
    JsonReport(tmp_path / "r.jsonl", run_id=7)("second", {})   # new process
    data = read_events(tmp_path / "r.jsonl")
    assert [d["event"] for d in data] == ["first", "second"]
    assert {d["run_id"] for d in data} == {7}
