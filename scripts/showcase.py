"""Offline walkthrough. Run from the checkout with python -m scripts.showcase."""
import json
from pathlib import Path

from quizforge.ingest import load
from quizforge.llm import LLMClient, LLMConfig
from quizforge.parse import parse_blocks
from quizforge.render import render_html
from quizforge.validate import has_errors, validate_quiz

ROOT = Path(__file__).resolve().parents[1]


class SimulatedClient(LLMClient):
    """Keep the production prompt, budget and JSON parser. Replace only the API."""

    def __init__(self, budget, last_answer="D"):
        super().__init__(LLMConfig(provider="openai", api_key="offline", max_calls=budget))
        self.prompts = []
        self.last_answer = last_answer

    def _complete(self, prompt):
        self.prompts.append(prompt)
        for keyword, answer in [("先进先出", "B"), ("聚合结果", "C"), ("字节", self.last_answer),
                                ("first in", "B"), ("aggregation", "C"), ("byte", self.last_answer)]:
            if keyword in prompt:
                return json.dumps({"is_question": True, "type": "single", "answer": [answer]})
        raise AssertionError("演示样本出现意外调用，请检查题目路由")


class RoutingProbe:
    """Count candidate requests without sending or changing any content."""

    def __init__(self):
        self.calls = 0

    def adjudicate(self, text):
        self.calls += 1
        return None


def baseline():
    print("纯规则基线（组题按子题统计）")
    print("题数  有答案  存疑  路由候选  文件")
    totals = [0, 0, 0, 0]
    for path in sorted((ROOT / "data").glob("*.docx")):
        quiz = parse_blocks(load(str(path)))
        items = [item for q in quiz.questions for item in (q.sub_questions or [q])]
        probe = RoutingProbe()
        parse_blocks(load(str(path)), llm=probe)
        counts = [
            len(items),
            sum(bool(q.answer) for q in items),
            sum(q.low_confidence for q in items),
            probe.calls,
        ]
        totals = [a + b for a, b in zip(totals, counts)]
        print(f"{counts[0]:4}  {counts[1]:6}  {counts[2]:4}  {counts[3]:8}  {path.name}")
    print(f"{totals[0]:4}  {totals[1]:6}  {totals[2]:4}  {totals[3]:8}  合计")


def scenarios():
    for label, client in [
        ("纯规则", None),
        ("预算 2", SimulatedClient(2)),
        ("越界答案", SimulatedClient(3, "Z")),
        ("合法但答错", SimulatedClient(3, "A")),
        ("正常补答", SimulatedClient(3)),
    ]:
        quiz = parse_blocks(load(str(ROOT / "examples/demo.txt")), llm=client)
        yield label, client, quiz, validate_quiz(quiz)


def main():
    baseline()
    print("\n离线模拟 · 无网络调用 · 人工答案 A B C D")
    print("场景 | 模拟调用 | 逐题答案 | 发布校验")
    for label, client, quiz, issues in scenarios():
        answers = " ".join("".join(q.answer) or "–" for q in quiz.questions)
        status = "拦截" if has_errors(issues) else "警告" if issues else "通过"
        print(f"{label} | {len(client.prompts) if client else 0} | {answers} | {status}")
        if label == "正常补答" and not has_errors(issues):
            output = ROOT / "dist/demo.html"
            output.parent.mkdir(exist_ok=True)
            output.write_text(render_html(quiz, shuffle=False), encoding="utf-8")
            print(f"\n打开 {output} 体验答题")


if __name__ == "__main__":
    main()
