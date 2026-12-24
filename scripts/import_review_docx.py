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
NEW_CHAPTER_RE = re.compile(r"^第\d+(?:-\d+)?章[、，]")
SECTION_RE = re.compile(r"^[一二三四五六七八九十]+、\s*(.+)$")
QUESTION_RE = re.compile(r"^\d+\s*[.．、]\s*(.*)$")
OPTION_RE = re.compile(r"^([A-D])\s*[.．、]\s*(.+)$")
ANY_OPTION_START_RE = re.compile(r"^[A-D]\s*[.．、]")
INLINE_OPTION_SPLIT_RE = re.compile(r"[\s\u3000]+(?=[A-D]\s*[.．、])")
CHOICE_ANS_RE = re.compile(r"[（(]\s*([A-D])\s*[)）]")
JUDGE_ANS_RE = re.compile(r"[（(]\s*([√×])\s*[)）]")
UNDERSCORE_BLANK_RE = re.compile(r"_{2,}(.+?)_{2,}")
SIMPLE_ESSAY_Q_RE = re.compile(r"^(\d+)\s*[．.、]\s*(.*)$")
CALC_Q_RE = re.compile(r"^题\s*(\d+)[\s\u3000]*(.*)$")
ANSWER_MARK_RE = re.compile(r"^(?:答|答案|解|证明)\s*[：:]\s*(.*)$")


def _question(qid: int, qtype: str, section: str, stem: str,
              options: dict | None, answer: list[str],
              answer_blocks: list | None = None) -> dict:
    q = {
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
    if answer_blocks:
        q["answer_blocks"] = answer_blocks
    return q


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


def _table_rows(table) -> list[list[str]]:
    rows: list[list[str]] = []
    for row in table.rows:
        cells = [c.text.strip() for c in row.cells]
        if rows and rows[-1] == cells:
            continue
        rows.append(cells)
    return rows


def _extract_items(doc) -> list[dict]:
    """按 body 顺序提取段落 / 表格 / 图片（保留表格结构与图片 base64）。"""
    from docx.oxml.table import CT_Tbl
    from docx.oxml.text.paragraph import CT_P
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    from quizforge.ingest import _para_images

    items: list[dict] = []
    for child in doc.element.body.iterchildren():
        if isinstance(child, CT_P):
            para = Paragraph(child, doc)
            for b64 in _para_images(child, doc):
                items.append({"kind": "image", "data": b64})
            text = para.text.strip()
            if text:
                items.append({"kind": "para", "text": text, "segments": _segments(para)})
        elif isinstance(child, CT_Tbl):
            items.append({"kind": "table", "rows": _table_rows(Table(child, doc))})
    return items


def _is_new_compiler_items(items: list[dict]) -> bool:
    for it in items:
        if it["kind"] != "para":
            continue
        t = it["text"]
        if NEW_CHAPTER_RE.match(t) or t in ("综合简答题", "综合计算题"):
            return True
    return False


def _clean_chapter(title: str) -> str:
    return re.sub(r"^(第\d+(?:-\d+)?章)[、，]\s*", r"\1 ", title).strip()


def _chunk_section(chunk: dict) -> str:
    if chunk["kind"] in ("simple_essay", "calc"):
        return chunk["label"]
    return f'{chunk["chapter"]}·{chunk["label"]}'


def _split_sections(items: list[dict]) -> list[dict]:
    sections: list[dict] = []
    chapter = ""
    current: dict | None = None
    for it in items:
        if it["kind"] == "para":
            t = it["text"]
            if CHAPTER_RE.match(t):
                chapter = _clean_chapter(t)
                current = None
                continue
            if t in ("综合简答题", "综合计算题"):
                chapter = t
                kind = "simple_essay" if t == "综合简答题" else "calc"
                current = {"chapter": chapter, "kind": kind, "label": t, "items": []}
                sections.append(current)
                continue
            sm = SECTION_RE.match(t)
            if sm:
                title = sm.group(1).strip()
                if "选择" in title:
                    kind, label = "choice", "选择题"
                elif "判断" in title:
                    kind, label = "judge", "判断题"
                elif "填空" in title:
                    kind, label = "fill", "填空题"
                elif "简答" in title:
                    kind, label = "essay", "简答题"
                else:
                    kind, label = None, title
                if kind and chapter:
                    current = {"chapter": chapter, "kind": kind, "label": label, "items": []}
                    sections.append(current)
                else:
                    current = None
                continue
        if current is not None:
            current["items"].append(it)
    return sections


def _parse_option_line(line: str) -> dict[str, str] | None:
    opts: dict[str, str] = {}
    for part in INLINE_OPTION_SPLIT_RE.split(line.strip()):
        m = OPTION_RE.match(part.strip())
        if not m:
            return None
        opts[m.group(1)] = m.group(2).strip()
    return opts


def _parse_choice_chunk(chunk: dict, section: str) -> list[dict]:
    questions: list[dict] = []
    items = chunk["items"]
    i = 0
    while i < len(items):
        it = items[i]
        if it["kind"] != "para":
            i += 1
            continue
        qm = QUESTION_RE.match(it["text"])
        if not qm:
            i += 1
            continue
        rest = qm.group(1)
        am = CHOICE_ANS_RE.search(rest)
        if not am:
            raise ValueError(f"选择题缺括号答案：{it['text'][:60]!r}")
        letter = am.group(1)
        stem = (rest[:am.start()] + "（  ）" + rest[am.end():]).strip()
        opts: dict[str, str] = {}
        j = i + 1
        while j < len(items):
            jt = items[j]
            if jt["kind"] != "para":
                break
            tt = jt["text"]
            if QUESTION_RE.match(tt) or SECTION_RE.match(tt) or CHAPTER_RE.match(tt):
                break
            if not ANY_OPTION_START_RE.match(tt):
                break
            parsed = _parse_option_line(tt)
            if parsed is None:
                raise ValueError(f"选项行解析失败：{tt[:60]!r}")
            opts.update(parsed)
            j += 1
        if len(opts) < 2 or letter not in opts:
            raise ValueError(f"选择题选项/答案异常：{it['text'][:60]!r} -> {sorted(opts)}")
        questions.append(_question(0, "single", section, stem, opts, [letter]))
        i = j
    return questions


def _parse_judge_chunk(chunk: dict, section: str) -> list[dict]:
    questions: list[dict] = []
    for it in chunk["items"]:
        if it["kind"] != "para":
            continue
        qm = QUESTION_RE.match(it["text"])
        if not qm:
            continue
        rest = qm.group(1)
        jm = JUDGE_ANS_RE.search(rest)
        if not jm:
            raise ValueError(f"判断题缺括号答案：{it['text'][:60]!r}")
        letter = "A" if jm.group(1) == "√" else "B"
        stem = (rest[:jm.start()] + "（  ）" + rest[jm.end():]).strip()
        questions.append(_question(0, "single", section, stem, {"A": "对", "B": "错"}, [letter]))
    return questions


def _parse_fill_chunk(chunk: dict, section: str) -> list[dict]:
    questions: list[dict] = []
    for it in chunk["items"]:
        if it["kind"] != "para":
            continue
        qm = QUESTION_RE.match(it["text"])
        if not qm:
            continue
        rest = qm.group(1)
        answers: list[str] = []
        parts: list[str] = []
        last = 0
        for m in UNDERSCORE_BLANK_RE.finditer(rest):
            if len(answers) >= len(CIRCLED):
                raise ValueError(f"填空题空位数过多：{it['text'][:60]!r}")
            answers.append(m.group(1).strip())
            parts.append(rest[last:m.start()])
            parts.append(f"______{CIRCLED[len(answers) - 1]}______")
            last = m.end()
        parts.append(rest[last:])
        if not answers:
            raise ValueError(f"填空题未找到下划线答案：{it['text'][:60]!r}")
        stem = "".join(parts).strip()
        questions.append(_question(0, "blank", section, stem, None, answers))
    return questions


def _add_text_block(blocks: list[dict], text: str) -> None:
    text = text.strip()
    if text:
        blocks.append({"kind": "text", "text": text})


def _essay_result(section: str, stem: str, blocks: list[dict]) -> dict:
    plain = "\n".join(b["text"] for b in blocks if b["kind"] == "text").strip()
    return _question(0, "essay", section, stem, None, [plain] if plain else [], answer_blocks=blocks)


def _chapter_essay_q_rest(text: str) -> str | None:
    m = re.match(r"^第\s*\d+\s*题\s*[：:]\s*(.*)$", text)
    if m:
        return m.group(1)
    m = re.match(r"^\d+\s*[、.．]\s*(.*)$", text)
    if m:
        return m.group(1)
    return None


def _parse_chapter_essay_chunk(chunk: dict, section: str) -> list[dict]:
    questions: list[dict] = []
    current: dict | None = None

    def finish():
        nonlocal current
        if current is None:
            return
        stem = "\n".join(current["stem"]).strip()
        questions.append(_essay_result(section, stem, current["blocks"]))
        current = None

    for it in chunk["items"]:
        kind = it["kind"]
        if kind == "para":
            t = it["text"]
            rest = _chapter_essay_q_rest(t)
            if rest is not None:
                finish()
                current = {"stem": [rest] if rest.strip() else [], "blocks": [], "started": False}
                continue
            if current is None:
                continue
            am = ANSWER_MARK_RE.match(t)
            if am and not current["started"]:
                current["started"] = True
                _add_text_block(current["blocks"], am.group(1))
            elif current["started"]:
                _add_text_block(current["blocks"], t)
            else:
                current["stem"].append(t)
        elif kind == "table":
            if current is not None:
                current["blocks"].append({"kind": "table", "rows": it["rows"]})
                current["started"] = True
        elif kind == "image":
            if current is not None:
                current["blocks"].append({"kind": "image", "data": it["data"]})
                current["started"] = True
    finish()
    return questions


def _parse_simple_essay_chunk(chunk: dict, section: str) -> list[dict]:
    questions: list[dict] = []
    current: dict | None = None

    def finish():
        nonlocal current
        if current is None:
            return
        questions.append(_essay_result(section, current["stem"], current["blocks"]))
        current = None

    for it in chunk["items"]:
        kind = it["kind"]
        if kind == "para":
            t = it["text"]
            m = SIMPLE_ESSAY_Q_RE.match(t)
            if m:
                finish()
                current = {"stem": m.group(2).strip(), "blocks": []}
                continue
            if current is not None:
                _add_text_block(current["blocks"], t)
        elif kind == "table":
            if current is not None:
                current["blocks"].append({"kind": "table", "rows": it["rows"]})
        elif kind == "image":
            if current is not None:
                current["blocks"].append({"kind": "image", "data": it["data"]})
    finish()
    return questions


def _parse_calc_chunk(chunk: dict, section: str) -> list[dict]:
    questions: list[dict] = []
    current: dict | None = None

    def finish():
        nonlocal current
        if current is None:
            return
        stem = "\n".join(current["stem"]).strip()
        questions.append(_essay_result(section, stem, current["blocks"]))
        current = None

    for it in chunk["items"]:
        kind = it["kind"]
        if kind == "para":
            t = it["text"]
            m = CALC_Q_RE.match(t)
            if m:
                finish()
                title = m.group(2).strip()
                current = {"stem": [title] if title else [], "blocks": [], "started": False}
                continue
            if current is None or t == "题目":
                continue
            if not current["started"]:
                am = ANSWER_MARK_RE.match(t)
                if am:
                    current["started"] = True
                    _add_text_block(current["blocks"], am.group(1))
                else:
                    current["stem"].append(t)
            else:
                _add_text_block(current["blocks"], t)
        elif kind == "table":
            if current is not None:
                current["blocks"].append({"kind": "table", "rows": it["rows"]})
                current["started"] = True
        elif kind == "image":
            if current is not None:
                current["blocks"].append({"kind": "image", "data": it["data"]})
                current["started"] = True
    finish()
    return questions


def _parse_compiler_v2(items: list[dict]) -> list[dict]:
    chunks = _split_sections(items)
    questions: list[dict] = []
    for chunk in chunks:
        section = _chunk_section(chunk)
        kind = chunk["kind"]
        if kind == "choice":
            qs = _parse_choice_chunk(chunk, section)
        elif kind == "judge":
            qs = _parse_judge_chunk(chunk, section)
        elif kind == "fill":
            qs = _parse_fill_chunk(chunk, section)
        elif kind == "essay":
            qs = _parse_chapter_essay_chunk(chunk, section)
        elif kind == "simple_essay":
            qs = _parse_simple_essay_chunk(chunk, section)
        elif kind == "calc":
            qs = _parse_calc_chunk(chunk, section)
        else:
            continue
        for q in qs:
            q["id"] = len(questions) + 1
            questions.append(q)
    return questions


def parse_review_docx(path: str, title: str = "", source_file: str = "") -> dict:
    from docx import Document

    doc = Document(path)
    items = _extract_items(doc)
    if _is_new_compiler_items(items):
        questions = _parse_compiler_v2(items)
    else:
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
