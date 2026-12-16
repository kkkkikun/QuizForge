"""Export small, reproducible English demo traces for the static site."""
import json

from quizforge.ingest import load
from quizforge.parse import parse_blocks
from quizforge.validate import has_errors, validate_quiz
from scripts.showcase import ROOT, SimulatedClient

OUTPUT = ROOT / "frontend/src/demo.json"
SAMPLE = ROOT / "examples/demo.en.txt"


def generate():
    original = parse_blocks(load(str(SAMPLE)))
    questions = [
        {"stem": q.stem, "options": q.options, "key": "".join(q.answer)}
        for q in original.questions
    ]
    runs = []
    for budget, reply in [(0, "D"), (1, "D"), (2, "D"), (3, "D"), (3, "Z"), (3, "A")]:
        client = SimulatedClient(budget, reply)
        quiz = parse_blocks(load(str(SAMPLE)), llm=client)
        issues = validate_quiz(quiz)
        runs.append({
            "calls": len(client.prompts),
            "answers": ["".join(q.answer) for q in quiz.questions],
            "status": "Blocked" if has_errors(issues) else "Warning" if issues else "Passed",
        })
    return {"source": SAMPLE.read_text(encoding="utf-8"), "questions": questions, "runs": runs}


if __name__ == "__main__":
    OUTPUT.write_text(json.dumps(generate(), indent=2) + "\n", encoding="utf-8")
