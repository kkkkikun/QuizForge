"""把超星风格「作业详情」导出文本转成 QuizForge Quiz JSON。

用法（仓库根目录）：
    uv run python scripts/import_homework_txt.py data/maogai-01.txt \\
        --title "毛概·导论测试题" -o data/maogai-01.json
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

QUESTION_RE = re.compile(
    r"^\s*(\d+)\.\s*\((单选题|多选题|判断题)\)\s*"
    r"(?:\(\s*(?:√|×|对|错|✓|✗)\s*\)\s*)?"
    r"(?:\[\d+(?:\.\d+)?分\]\s*)?(.*)$"
)
SECTION_RE = re.compile(r"^\s*[一二三四五六七八九十]+\.\s*(单选题|多选题|判断题)")
OPTION_RE = re.compile(r"^\s*([A-D])\.\s*(.*)$")
ANSWER_RE = re.compile(r"我的答案[:：].*?正确答案[:：]\s*(.*)$")


def _normalize_answer(cur: dict) -> list[str]:
    raw = cur["answer_raw"].strip().rstrip(";；").strip()
    code = re.split(r"[:：]", raw, 1)[0].strip()
    options = cur["options"]
    if cur["section"] == "判断题":
        if code in options:
            return [code]
        alias = {"√": "对", "×": "错", "正确": "对", "错误": "错"}
        code = alias.get(code, code)
        for letter, text in options.items():
            if text.strip() == code:
                return [letter]
        raise ValueError(f"第 {cur['num']} 题判断题答案无法匹配选项: {raw!r}")
    if not re.fullmatch(r"[A-D]+", code):
        raise ValueError(f"第 {cur['num']} 题答案格式非法: {raw!r}")
    letters = sorted(set(code))
    if cur["section"] == "单选题" and len(letters) != 1:
        raise ValueError(f"第 {cur['num']} 题单选题答案不唯一: {raw!r}")
    if not set(letters) <= set(options):
        raise ValueError(f"第 {cur['num']} 题答案 {letters} 不在选项 {sorted(options)} 中")
    return letters


def parse_homework_text(text: str, title: str = "", source_file: str = "") -> dict:
    questions: list[dict] = []
    cur: dict | None = None

    def finish() -> None:
        nonlocal cur
        if cur is None:
            return
        if not cur["stem"]:
            raise ValueError(f"第 {cur['num']} 题题干为空")
        if len(cur["options"]) < 2:
            raise ValueError(f"第 {cur['num']} 题选项不足: {sorted(cur['options'])}")
        if not cur["answer_raw"]:
            raise ValueError(f"第 {cur['num']} 题缺少正确答案")
        questions.append({
            "id": len(questions) + 1,
            "type": "multiple" if cur["section"] == "多选题" else "single",
            "section": cur["section"],
            "stem": cur["stem"].strip(),
            "options": cur["options"],
            "answer": _normalize_answer(cur),
            "accepted": [],
            "tolerant": False,
            "low_confidence": False,
            "note": None,
            "source": "rule",
        })
        cur = None

    for line in text.splitlines():
        m = QUESTION_RE.match(line)
        if m:
            finish()
            cur = {
                "num": int(m.group(1)),
                "section": m.group(2),
                "stem": m.group(3).strip(),
                "options": {},
                "option": None,
                "answer_raw": None,
            }
            continue
        if SECTION_RE.match(line):
            finish()
            continue
        if cur is None:
            continue
        if cur["answer_raw"] is None:
            am = ANSWER_RE.match(line.strip())
            if am:
                cur["answer_raw"] = am.group(1)
                continue
        t = line.strip()
        if not t or cur["answer_raw"] is not None:
            continue
        om = OPTION_RE.match(t)
        if om:
            cur["option"] = om.group(1)
            cur["options"][cur["option"]] = om.group(2).strip()
        elif cur["option"] is None:
            cur["stem"] += t
        else:
            cur["options"][cur["option"]] += t
    finish()

    return {
        "title": title or "作业题库",
        "source_file": source_file,
        "questions": questions,
        "ignored_summary": {},
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="「作业详情」导出文本 → QuizForge Quiz JSON")
    p.add_argument("source", help="导出文本路径 (.txt)")
    p.add_argument("--title", required=True, help="题库标题")
    p.add_argument("-o", "--output", help="输出 JSON 路径（默认 data/<源文件名>.json）")
    args = p.parse_args(argv)

    src = Path(args.source)
    out = Path(args.output) if args.output else ROOT / "data" / f"{src.stem}.json"
    quiz = parse_homework_text(
        src.read_text(encoding="utf-8-sig"), title=args.title, source_file=src.name
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(quiz, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    counts: dict[str, int] = {}
    for q in quiz["questions"]:
        counts[q["section"]] = counts.get(q["section"], 0) + 1
    summary = " / ".join(f"{k} {v}" for k, v in counts.items())
    print(f"✅ {out}：共 {len(quiz['questions'])} 题（{summary}）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
