from quizforge.validate import has_errors
from scripts.showcase import main, scenarios


def test_demo_routes_and_validation():
    rows = []
    for label, client, quiz, issues in scenarios():
        prompts = client.prompts if client else []
        assert all("关系数据库" not in p for p in prompts)
        answers = [q.answer for q in quiz.questions]
        rows.append((len(prompts), answers, has_errors(issues), bool(issues)))
    assert rows == [
        (0, [["A"], [], [], []], False, True),
        (2, [["A"], ["B"], ["C"], []], False, True),
        (3, [["A"], ["B"], ["C"], ["Z"]], True, True),
        (3, [["A"], ["B"], ["C"], ["A"]], False, False),
        (3, [["A"], ["B"], ["C"], ["D"]], False, False),
    ]


def test_demo_export(tmp_path, monkeypatch):
    from scripts import showcase

    (tmp_path / "examples").mkdir()
    sample = showcase.ROOT / "examples/demo.txt"
    (tmp_path / "examples/demo.txt").write_bytes(sample.read_bytes())
    monkeypatch.setattr(showcase, "ROOT", tmp_path)
    main()
    html = (tmp_path / "dist/demo.html").read_text(encoding="utf-8")
    assert "先进先出" in html and "字节" in html


def test_english_demo_matches_python_pipeline():
    import json
    from scripts.demo_data import generate, OUTPUT

    data = generate()
    assert json.loads(OUTPUT.read_text(encoding="utf-8")) == data
    assert [r["calls"] for r in data["runs"]] == [0, 1, 2, 3, 3, 3]
    assert data["runs"][3]["answers"] == list("ABCD")
    assert data["runs"][4]["status"] == "Blocked"
    assert data["runs"][5]["status"] == "Passed"


def test_live_report_offline():
    from types import SimpleNamespace
    from scripts.evaluate import evaluate
    from scripts.showcase import SimulatedClient

    client = SimulatedClient(3, "A")
    report = evaluate(client)
    assert report["exact_matches"] == 2
    assert report["source_answer_preserved"] and not report["blocked"]
    assert report["input_tokens"] is None
    client = SimulatedClient(3)
    for _ in range(3):
        usage = SimpleNamespace(prompt_tokens=10, completion_tokens=5)
        client._record_usage(SimpleNamespace(usage=usage), "prompt_tokens", "completion_tokens")
    report = evaluate(client)
    assert report["exact_matches"] == 3
    assert report["input_tokens"] == 30 and report["output_tokens"] == 15
