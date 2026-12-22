"""复习资料 docx（行内括号答案 + 粗体填空）→ QuizForge Quiz JSON。

支持两种复盘资料形态（自动识别）：
- 软件工程习题：题号 + 题干内嵌（A-D）答案 + A-D 选项行
- 编译原理复习资料：按章/题型分节，选择题/判断题行内括号答案，填空题粗体即答案

用法（仓库根目录）：
    uv run python scripts/import_review_docx.py data/软件工程习题一.docx \\
        --title "软件工程习题一" -o data/software.json
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩"
CHAPTER_RE = re.compile(r"^第\d+(?:-\d+)?章\b")
SECTION_RE = re.compile(r"^[一二三四五六七八九十]+、\s*(.+)$")
QUESTION_RE = re.compile(r"^\d+\s*[.．、]\s*(.*)$")
OPTION_RE = re.compile(r"^([A-D])\s*[.．、]\s*(.+)$")
CHOICE_ANS_RE = re.compile(r"[（(]\s*([A-D])\s*[)）]")
JUDGE_ANS_RE = re.compile(r"[（(]\s*([√×])\s*[)）]")


def _question(qid: int, qtype: str, section: str, stem: str,
              options: dict | None, answer: list[str]) -> dict:
    return {
        "id": qid,
        "type": qtype,
        "section": section,
        "stem": stem.strip(),
        "options": options,
        "answer": answer,
        "accepted": [],
        "tolerant": False,
        "low_confidence": False,
        "note": None,
        "source": "rule",
    }


def _segments(paragraph) -> list[tuple[str, bool]]:
    """段落 runs 合并为连续 (text, bold) 段。"""
    segs: list[tuple[str, bool]] = []
    for r in paragraph.runs:
        if not r.text:
            continue
        bold = bool(r.bold)
        if segs and segs[-1][1] == bold:
            segs[-1] = (segs[-1][0] + r.text, bold)
        else:
            segs.append((r.text, bold))
    return segs


def _collect_options(paragraphs, start: int) -> tuple[dict[str, str], int]:
    opts: dict[str, str] = {}
    j = start
    while j < len(paragraphs):
        t = paragraphs[j].text.strip()
        if not t:
            j += 1
            continue
        om = OPTION_RE.match(t)
        if not om:
            break
        opts.setdefault(om.group(1), om.group(2).strip())
        j += 1
    return opts, j


def _parse_compiler_paragraphs(paragraphs) -> list[dict]:
    questions: list[dict] = []
    chapter = ""
    kind: str | None = None
    i = 0
    while i < len(paragraphs):
        t = paragraphs[i].text.strip()
        if not t:
            i += 1
            continue
        if CHAPTER_RE.match(t):
            chapter, kind = t, None
            i += 1
            continue
        if t == "综合复习题" or re.match(r"^题\d+[\s\u3000]", t):
            kind = None
            i += 1
            continue
        sm = SECTION_RE.match(t)
        if sm:
            title = sm.group(1)
            if "选择" in title:
                kind = "choice"
            elif "判断" in title:
                kind = "judge"
            elif "填空" in title:
                kind = "fill"
            else:
                kind = None
            i += 1
            continue
        if kind is None:
            i += 1
            continue
        qm = QUESTION_RE.match(t)
        if not qm:
            i += 1
            continue
        rest = qm.group(1)

        if kind == "choice":
            am = CHOICE_ANS_RE.search(rest)
            if not am:
                i += 1
                continue
            letter = am.group(1)
            stem = (rest[:am.start()] + "（  ）" + rest[am.end():]).strip()
            opts, next_i = _collect_options(paragraphs, i + 1)
            if len(opts) < 2 or letter not in opts:
                raise ValueError(f"选择题选项/答案异常：{t[:60]!r} -> {sorted(opts)}")
            section = f"{chapter}·选择题" if chapter else "选择题"
            questions.append(_question(len(questions) + 1, "single", section,
                                       stem, opts, [letter]))
            i = next_i
            continue

        if kind == "judge":
            jm = JUDGE_ANS_RE.search(rest)
            if not jm:
                i += 1
                continue
            letter = "A" if jm.group(1) == "√" else "B"
            stem = (rest[:jm.start()] + "（  ）" + rest[jm.end():]).strip()
            section = f"{chapter}·判断题" if chapter else "判断题"
            questions.append(_question(len(questions) + 1, "single", section,
                                       stem, {"A": "对", "B": "错"}, [letter]))
            i += 1
            continue

        if kind == "fill":
            parts: list[str] = []
            answers: list[str] = []
            for seg, bold in _segments(paragraphs[i]):
                if bold and seg.strip():
                    if len(answers) >= len(CIRCLED):
                        raise ValueError(f"填空题空位数过多：{t[:60]!r}")
                    answers.append(seg.strip())
                    lead = seg[: len(seg) - len(seg.lstrip())]
                    tail = seg[len(seg.rstrip()):]
                    parts.append(f"{lead}______{CIRCLED[len(answers) - 1]}______{tail}")
                else:
                    parts.append(seg)
            if not answers:
                i += 1
                continue
            stem = "".join(parts).replace("**", "").strip()
            stem = re.sub(r"^\d+\s*[.．、]\s*", "", stem)
            section = f"{chapter}·填空题" if chapter else "填空题"
            questions.append(_question(len(questions) + 1, "blank", section,
                                       stem, None, answers))
            i += 1
            continue

        i += 1
    return questions


def _parse_software_paragraphs(paragraphs) -> list[dict]:
    """软件工程习题：题干内嵌（A-D）答案 + 随后 A-D 选项行；习题二等主观题跳过。"""
    questions: list[dict] = []
    i = 0
    while i < len(paragraphs):
        t = paragraphs[i].text.strip()
        if not t:
            i += 1
            continue
        if re.match(r"^软件工程习题[二三四五六七八九十]", t):
            break
        qm = QUESTION_RE.match(t)
        if not qm:
            i += 1
            continue
        rest = qm.group(1)
        am = CHOICE_ANS_RE.search(rest)
        if not am:
            i += 1
            continue
        letter = am.group(1)
        before, after = rest[: am.start()].strip(), rest[am.end():].strip()
        stem = f"{before}（  ）{after}".strip()
        opts, next_i = _collect_options(paragraphs, i + 1)
        if not opts:
            i += 1
            continue
        opts = {k: v.rstrip("；;").strip() for k, v in opts.items()}
        if letter not in opts:
            raise ValueError(f"答案 {letter} 不在选项 {sorted(opts)}：{t[:60]!r}")
        questions.append(_question(len(questions) + 1, "single", "单选题",
                                   stem, opts, [letter]))
        i = next_i
    return questions


def parse_review_docx(path: str, title: str = "", source_file: str = "") -> dict:
    from docx import Document

    doc = Document(path)
    paras = doc.paragraphs
    is_compiler = any(CHAPTER_RE.match(p.text.strip()) for p in paras)
    if is_compiler:
        questions = _parse_compiler_paragraphs(paras)
    else:
        questions = _parse_software_paragraphs(paras)
    return {
        "title": title or Path(path).stem,
        "source_file": source_file or Path(path).name,
        "questions": questions,
        "ignored_summary": {},
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="复习资料 docx → QuizForge Quiz JSON")
    p.add_argument("source", help="docx 路径")
    p.add_argument("--title", help="题库标题（默认取文件名）")
    p.add_argument("-o", "--output", required=True, help="输出 JSON 路径")
    args = p.parse_args(argv)

    src = Path(args.source)
    quiz = parse_review_docx(str(src), title=args.title or "", source_file=src.name)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(quiz, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    counts: dict[str, int] = {}
    for q in quiz["questions"]:
        counts[q["type"]] = counts.get(q["type"], 0) + 1
    summary = " / ".join(f"{k} {v}" for k, v in counts.items())
    print(f"✅ {out}：共 {len(quiz['questions'])} 题（{summary}）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
