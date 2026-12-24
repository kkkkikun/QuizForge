"""QuizForge Quiz → React 前端数据格式（生成 frontend/src/data.ts）。

React Question（见 frontend/src/types.ts）：
  { id, type:'choice'|'multiple'|'blank', question, options?:string[], answer:string|string[], explanation?, tags:string[] }
"""

from __future__ import annotations

import json
import os
import re
import sys

from .model import Question, Quiz


class ForwardingStubError(ValueError):
    """目标文件是多题库模式的转发桩，单题库导出不能覆盖它。"""


# 多题库模式的 src/data.ts 是转发桩：只从 ./data/index 再导出，不自带题库数据
_FORWARD_STUB_RE = re.compile(r"from\s+['\"]\./data/index['\"]")


def is_forwarding_stub(path: str) -> bool:
    """判断 path 是否是多题库转发桩（src/data.ts 再导出 ./data/index）。"""
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
    except OSError:
        return False
    if "export const QUIZZES" in content:
        return False  # 自己写出的单题库数据文件，不是转发桩
    return bool(_FORWARD_STUB_RE.search(content))


# QuizForge 填空空位标记（代码补全的带圈号空位单独处理，避免误伤代码里的 ()）
_CODE_BLANK_RE = re.compile(r"_{2,}([①-⑩])_{2,}")
_BLANK_MARK = re.compile(r"_{2,}|＿{2,}|[（(]\s*[)）]|〔\s*〕")
_TYPE_MAP = {"single": "choice", "multiple": "multiple", "blank": "blank",
             "group": "group", "programming": "programming", "essay": "essay"}


def _inject_code_blanks(stem: str, answers: list[str]) -> str:
    """代码补全题干：只替换 ______①______ 形态的空位，用 ⟦⟧ 标记避免与代码里的 [] 冲突。"""
    if not answers:
        return _CODE_BLANK_RE.sub(lambda m: f"{m.group(1)}⟦ ⟧", stem)
    it = iter(answers)

    def repl(m):
        label = m.group(1)
        try:
            return f"{label}⟦{next(it)}⟧"
        except StopIteration:
            return f"{label}⟦ ⟧"

    return _CODE_BLANK_RE.sub(repl, stem)


def _inject_blanks(stem: str, answers: list[str]) -> str:
    """把题干中的空位标记替换为 [答案]，供 React renderQuestionStem 揭示。"""
    if not _BLANK_MARK.search(stem):
        return stem
    if not answers:
        return _BLANK_MARK.sub("[ ]", stem)
    it = iter(answers)

    def repl(_m):
        try:
            return f"[{next(it)}]"
        except StopIteration:
            return "[ ]"

    return _BLANK_MARK.sub(repl, stem)


def _blank_answers(q: Question) -> list[str]:
    """填空：把 answer + accepted 合并成单空的备选答案（用 / 连接，靠 React 容错）。"""
    acc: list[str] = []
    for a in list(q.answer) + list(q.accepted):
        s = str(a).strip()
        if s and s not in acc:
            acc.append(s)
    return ["/".join(acc)] if acc else []


def _tags(q: Question) -> list[str]:
    t: list[str] = []
    if q.section:
        t.append(q.section)
    if q.source == "llm":
        t.append("LLM")
    if not t:
        t.append("题目")
    return t


def _explanation(q: Question) -> str:
    parts: list[str] = []
    if q.note:
        parts.append(str(q.note))
    if q.low_confidence:
        parts.append("解析存疑，请核对")
    return "；".join(parts)


def _react_answer_blocks(blocks: list) -> list[dict]:
    """essay 参考答案块 → React 格式（图片 base64 转 data URI）。"""
    from .render import _img_data_uri

    out: list[dict] = []
    for b in blocks:
        kind = b.get("kind")
        if kind == "table":
            out.append({"kind": "table",
                        "rows": [[str(c) for c in row] for row in (b.get("rows") or [])]})
        elif kind == "image":
            out.append({"kind": "image", "src": _img_data_uri(str(b.get("data") or ""))})
        else:
            out.append({"kind": "text", "text": str(b.get("text") or "")})
    return out


def to_react_questions(quiz: Quiz) -> list[dict]:
    """Quiz → React Question[] 字典列表。images 转 data URI 供前端直渲染。"""
    from .render import _img_data_uri

    out: list[dict] = []
    for q in quiz.questions:
        rtype = _TYPE_MAP.get(q.type, "choice")
        item: dict = {"id": q.id, "type": rtype}
        if q.important:
            item["important"] = True
        if q.images:
            item["images"] = [_img_data_uri(b) for b in q.images]
        if q.stem_blocks:
            item["questionBlocks"] = _react_answer_blocks(q.stem_blocks)
        if rtype == "group":
            item["question"] = q.stem
            item["answer"] = ""                # group 无单一答案（前端用 subQuestions），占位满足类型
            item["subQuestions"] = [
                {
                    "question": s.stem,
                    "options": [f"{k}. {v}" for k, v in sorted((s.options or {}).items())],
                    "answer": (s.answer[0] if s.answer else ""),
                    **({"images": [_img_data_uri(b) for b in s.images]} if s.images else {}),
                }
                for s in q.sub_questions
            ]
            item["tags"] = _tags(q)
            out.append(item)
            continue
        if rtype == "blank":
            if _CODE_BLANK_RE.search(q.stem):
                ans = [str(a).strip() for a in q.answer]
                item["question"] = _inject_code_blanks(q.stem, ans)
            else:
                ans = _blank_answers(q)
                item["question"] = _inject_blanks(q.stem, ans)
            item["answer"] = ans
        elif rtype == "essay":
            item["question"] = q.stem
            item["answer"] = "\n".join(str(a) for a in q.answer)
            if q.answer_blocks:
                item["answerBlocks"] = _react_answer_blocks(q.answer_blocks)
        elif rtype == "programming":
            item["question"] = q.stem
            item["answer"] = str(q.answer[0]) if q.answer else ""
        else:
            item["question"] = q.stem
            item["options"] = [f"{k}. {v}" for k, v in sorted((q.options or {}).items())]
            if rtype == "choice":
                item["answer"] = q.answer[0] if q.answer else ""
            else:  # multiple
                item["answer"] = list(q.answer)
        item["tags"] = _tags(q)
        exp = _explanation(q)
        if exp:
            item["explanation"] = exp
        out.append(item)
    return out


def _slug(s: str) -> str:
    stem = os.path.splitext((s or "").strip())[0].lower()
    slug = re.sub(r"[^a-zA-Z0-9一-鿿]+", "-", stem).strip("-")
    return slug or "quiz"


def to_react_quiz(quiz: Quiz, qid: str | None = None) -> dict:
    """Quiz → React Quiz {id, title, questions}。"""
    return {
        "id": qid or _slug(quiz.source_file or quiz.title or "quiz"),
        "title": quiz.title or "题库",
        "questions": to_react_questions(quiz),
    }


def write_quizzes_ts(quizzes: list[dict], path: str) -> None:
    """写出 frontend/src/data.ts（QUIZZES）。"""
    content = (
        "import { Quiz } from './types';\n\n"
        f"export const QUIZZES: Quiz[] = "
        f"{json.dumps(quizzes, ensure_ascii=False, indent=2)};\n"
    )
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def write_data_ts(quiz: Quiz, path: str) -> None:
    """单题库 → data.ts（写成单元素 QUIZZES，与多题库格式统一）。

    目标是多题库转发桩（src/data.ts 再导出 ./data/index）时拒绝覆盖：
    单题库全量导出与转发桩的导出类型不兼容（Quiz[] vs QuizMeta[]），覆盖会让
    tsc 挂掉，且所有题库重新进主包（抵消按需加载）、src/data/*.json 变孤儿。
    多题库请用 CLI 的 --react-frontend <DIR>。
    """
    if is_forwarding_stub(path):
        raise ForwardingStubError(
            f"{path} 是多题库模式的转发桩（再导出 ./data/index），单题库导出不能覆盖它。"
            f"多题库请用 --react-frontend <DIR>；单题库请换一个输出路径。"
        )
    write_quizzes_ts([to_react_quiz(quiz)], path)


def write_quiz_data_dir(quizzes: list[dict], out_dir: str) -> str:
    """按题库拆分写出：<dir>/<id>.json（题库数据，按需加载）+ <dir>/index.ts（清单 + getQuiz）。

    相比单一 data.ts：首页只带清单（轻量），进题库才拉对应 JSON chunk（图片 base64 不再全量进主包）。
    返回 index.ts 路径。
    """
    import os

    os.makedirs(out_dir, exist_ok=True)
    metas = []
    for q in quizzes:
        qs = q["questions"]
        counts = {
            "choice": sum(1 for x in qs if x["type"] in ("choice", "multiple", "group")),
            "blank": sum(1 for x in qs if x["type"] == "blank"),
            "programming": sum(1 for x in qs if x["type"] == "programming"),
            "essay": sum(1 for x in qs if x["type"] == "essay"),
        }
        with open(os.path.join(out_dir, f'{q["id"]}.json'), "w", encoding="utf-8") as f:
            json.dump(q, f, ensure_ascii=False, indent=2)
        metas.append({"id": q["id"], "title": q["title"],
                      "questionCount": len(qs), **counts})
    index_ts = (
        "import type { Quiz } from '../types';\n\n"
        "// 由 quizforge --react-frontend 生成：清单（轻量）+ 各题库独立 JSON 按需加载\n"
        "export interface QuizMeta {\n"
        "  id: string;\n  title: string;\n  questionCount: number;\n"
        "  choice: number;\n  blank: number;\n  programming: number;\n  essay: number;\n}\n\n"
        f"export const QUIZZES: QuizMeta[] = {json.dumps(metas, ensure_ascii=False, indent=2)};\n\n"
        "const modules = import.meta.glob<{ default: Quiz }>('./*.json');\n"
        "const cache: Record<string, Quiz> = {};\n\n"
        "export async function getQuiz(id: string): Promise<Quiz | undefined> {\n"
        "  if (cache[id]) return cache[id];\n"
        "  const load = modules[`./${id}.json`];\n"
        "  if (!load) return undefined;\n"
        "  cache[id] = (await load()).default;\n"
        "  return cache[id];\n"
        "}\n"
    )
    index_path = os.path.join(out_dir, "index.ts")
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(index_ts)
    return index_path


def load_manifest(path: str) -> list[dict]:
    """读取 quizzes.yaml → [{id, title, source}, ...]。"""
    import yaml

    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return [
        {"id": e.get("id"), "title": e.get("title", ""), "source": e.get("source")}
        for e in (data.get("quizzes") or [])
    ]


def append_manifest(manifest_path: str, qid: str, title: str, source: str) -> None:
    """登记新题库到 quizzes.yaml（id 已存在则拒绝）。"""
    import yaml

    with open(manifest_path, encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    quizzes = data.get("quizzes") or []
    if any(e.get("id") == qid for e in quizzes):
        raise ValueError(f"题库 id 已存在: {qid}")
    quizzes.append({"id": qid, "title": title, "source": source})
    with open(manifest_path, "w", encoding="utf-8") as f:
        yaml.safe_dump({"quizzes": quizzes}, f, allow_unicode=True, sort_keys=False)


def _load_quiz(src: str) -> Quiz:
    """加载一个题库：.json → dict_to_quiz；docx/pdf/txt → ingest+parse（无 LLM）。加载后统一去重。"""
    from .parse import dedup_questions

    if src.lower().endswith(".json"):
        with open(src, encoding="utf-8") as f:
            data = json.load(f)
        from .parse import dict_to_quiz
        quiz = dict_to_quiz(data)
    else:
        from . import ingest, parse
        blocks = ingest.load(src)
        quiz = parse.parse_blocks(blocks, source_file=os.path.basename(src))
    qs, dup = dedup_questions(quiz.questions)
    if dup:
        quiz.ignored_summary["duplicate"] = quiz.ignored_summary.get("duplicate", 0) + dup
    quiz.questions = qs
    return quiz


def _gate_quiz(quiz: Quiz, label: str) -> None:
    """发布校验关卡：warning 打印提示，error 抛 QuizValidationError 拒绝生成。"""
    from .validate import QuizValidationError, format_issues, has_errors, validate_quiz

    issues = validate_quiz(quiz)
    if issues:
        print(f"校验 [{label}] 发现 {len(issues)} 个问题：\n{format_issues(issues)}", file=sys.stderr)
    if has_errors(issues):
        n_err = sum(1 for i in issues if i.level == "error")
        raise QuizValidationError(f"[{label}] 未通过发布校验（{n_err} 个错误），已拒绝生成")


def build_react_quizzes(manifest_path: str) -> list[dict]:
    """读 manifest，逐个加载源题库 → React Quiz 列表。清单 title 覆盖文档标题。"""
    base = os.path.dirname(os.path.abspath(manifest_path))
    out: list[dict] = []
    for e in load_manifest(manifest_path):
        quiz = _load_quiz(os.path.join(base, e["source"]))
        if e.get("title"):
            quiz.title = e["title"]
        _gate_quiz(quiz, e.get("id") or e.get("title") or e["source"])
        out.append(to_react_quiz(quiz, qid=e.get("id")))
    return out
