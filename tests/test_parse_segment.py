"""解析层测试：分节 + 选项切分 + 选择题候选识别（真实样本驱动）。"""

from pathlib import Path

from quizforge import parse as P
from quizforge.ingest import load_docx

DATA = Path(__file__).resolve().parent.parent / "data"
DB = DATA / "数据库原理题库.docx"
NET = DATA / "2026年重点复习题库.docx"


def test_scan_options_single():
    assert P._scan_options("A.数据") == [("A", "数据")]


def test_scan_options_tab_multi():
    opts = P._scan_options("A. 协议\t\tB. 服务\t\tC. 介质\t\tD. 接口")
    assert opts == [("A", "协议"), ("B", "服务"), ("C", "介质"), ("D", "接口")]


def test_scan_options_no_false_positive():
    # B树 / C语言 / 内联 (B) 都不应被识别为选项
    assert P._scan_options("下面关于B树的描述，C语言中(B)") == []


def test_diagnose_blocks_reports_structure():
    """诊断输出：分节清单 + 选择题候选数 + 滤噪统计；0 候选时给形态提示。"""
    blocks = [
        P.Block("docx", "Heading 1", "单选题", "heading"),
        P.Block("docx", "Normal", "1. 数据库技术的核心是", "para"),
        *[P.Block("docx", "Normal", f"{L}、选项{L}", "para") for L in "ABCD"],
        P.Block("docx", "Normal", "解析：略", "para"),  # 会被滤噪
    ]
    text = P.diagnose_blocks(blocks)
    assert "[choice] '单选题'" in text
    assert "识别选择题 1 道" in text
    assert "滤噪" in text and "explanation×1" in text

    empty = P.diagnose_blocks([P.Block("docx", "Normal", "随便一段文字", "para")])
    assert "未识别到选择题候选" in empty


def test_segment_db():
    blocks = load_docx(str(DB))
    sections = P.segment(blocks)
    assert sections
    choice = [s for s in sections if s.type == "choice"]
    assert choice, "应有 choice 节"
    assert choice[0].title == "单选题"
    assert any("数据库原理题库" in s.title for s in sections), "应保留文档标题"


def test_segment_net_has_choice():
    blocks = load_docx(str(NET))
    sections = P.segment(blocks)
    titles = [s.title for s in sections]
    assert any("选择题" in t for t in titles), "NET 应有「选择题」分节"


def test_detect_choice_db_first_question():
    blocks = load_docx(str(DB))
    sections = P.segment(blocks)
    choice = next(s for s in sections if s.type == "choice")
    cands = P.detect_choice_questions(choice)
    assert len(cands) >= 15, f"DB 应至少识别 15 道选择题，实际 {len(cands)}"
    first = cands[0]
    assert "数据库技术的核心" in first.stem
    assert set(first.options) >= {"A", "B", "C", "D"}
    assert first.options["B"] == "数据库管理系统"


def test_english_section_headers():
    """英文节头（PDF/英文题库常见）→ 识别为 choice/blank 节。"""
    blocks = [
        P.Block("txt", "text", "Single Choice", "para"),
        P.Block("txt", "text", "1. What is 1+1? (B)", "para"),
        P.Block("txt", "text", "A. 1", "para"),
        P.Block("txt", "text", "B. 2", "para"),
        P.Block("txt", "text", "C. 3", "para"),
        P.Block("txt", "text", "D. 4", "para"),
        P.Block("txt", "text", "Fill in the Blanks", "para"),
        P.Block("txt", "text", "2. The core of DB is ____", "para"),
    ]
    from quizforge.parse import parse_blocks
    quiz = parse_blocks(blocks, source_file="en.txt")
    assert len(quiz.questions) == 2
    assert quiz.questions[0].answer == ["B"]
    assert quiz.questions[1].type == "blank"


def test_prefixed_parts_table_answers_and_multiline_code():
    """「第X部分」标题 + 表格答案区 + 多行代码题干（Python 复习题形态）。"""
    from quizforge.parse import parse_blocks

    blocks = [
        P.Block("docx", "Normal", "第一部分\u3000单项选择题", "para"),
        P.Block("docx", "Normal", "1. 下列哪个文件可以直接作为 Python 源程序文件保存并运行？（\u3000）", "para"),
        P.Block("docx", "Normal", "A. notes.txt", "para"),
        P.Block("docx", "Normal", "B. main.py", "para"),
        P.Block("docx", "Normal", "C. photo.jpg", "para"),
        P.Block("docx", "Normal", "D. report.docx", "para"),
        P.Block("docx", "Normal", "2. 执行以下代码，输出结果是（\u3000）。", "para"),
        P.Block("docx", "Normal", "x = 10", "para"),
        P.Block("docx", "Normal", "while x < 5:", "para"),
        P.Block("docx", "Normal", "print(x)", "para", raw_text="    print(x)"),
        P.Block("docx", "Normal", 'print("结束")', "para"),
        P.Block("docx", "Normal", "A. 10", "para"),
        P.Block("docx", "Normal", "B. 5", "para"),
        P.Block("docx", "Normal", "C. 结束", "para"),
        P.Block("docx", "Normal", "D. 没有任何输出", "para"),
        P.Block("docx", "Normal", "3. 下列关于缩进的说法正确的是（\u3000）。", "para"),
        P.Block("docx", "Normal", "A. 同一代码块通常保持相同缩进", "para"),
        P.Block("docx", "Normal", "B. 缩进只影响美观", "para"),
        P.Block("docx", "Normal", "C. 所有语句都必须缩进四格", "para"),
        P.Block("docx", "Normal", "D. 代码块由注释决定", "para"),
        P.Block("docx", "Normal", "第二部分\u3000程序分析题", "para"),
        P.Block("docx", "Normal", "1. 字符串处理", "para"),
        P.Block("docx", "Normal", "length = ______①______(text)", "para"),
        P.Block("docx", "Normal", "第三部分\u3000程序设计题", "para"),
        P.Block("docx", "Normal", "1. 出租车费用计算", "para"),
        P.Block("docx", "Normal", "参考答案与解析", "para"),
        P.Block("docx", "Normal", "一、单项选择题答案与解析", "para"),
        P.Block(
            "docx", "Table",
            "题号\t答案\t简要解析\n"
            "1\tB\tPython 源程序文件通常使用 .py 扩展名。\n"
            "2\tD\twhile 条件一开始就不成立，循环体不执行，只输出「结束」。\n"
            "3\tA\t同一代码块中的语句通常应保持相同缩进。\n",
            "table",
        ),
        P.Block("docx", "Normal", "二、程序分析题答案", "para"),
        P.Block("docx", "Normal", "1. 字符串处理", "para"),
        P.Block("docx", "Normal", "① len\u3000\u3000② lower", "para"),
        P.Block("docx", "Normal", "三、程序设计题参考代码", "para"),
        P.Block("docx", "Normal", "print(123)", "para"),
    ]
    quiz = parse_blocks(blocks, source_file="python.docx")
    qs = quiz.questions
    singles = [q for q in qs if q.type == "single"]
    assert len(singles) == 3
    assert [q.answer for q in singles] == [["B"], ["D"], ["A"]]
    assert all(not q.low_confidence for q in singles)
    code_q = singles[1]
    assert code_q.num == 2
    assert code_q.stem.startswith("执行以下代码")
    assert "x = 10" in code_q.stem and "print(x)" in code_q.stem
    assert "    print(x)" in code_q.stem
    assert "\n" in code_q.stem
    assert singles[2].num == 3
    # 第二部分代码补全、第三部分程序设计题也纳入（无答案/参考代码时标存疑）
    assert [q.type for q in qs if q.type != "single"] == ["blank", "programming"]
    assert quiz.ignored_summary.get("essay", 0) == 0


def test_nested_subheadings_stay_in_essay_and_answer_key():
    """大题/答案区内的 Heading 2/3 子标题不另起节，避免误入未知残留交 LLM。"""
    from quizforge.parse import parse_blocks

    blocks = [
        P.Block("docx", "Heading 1", "第一部分\u3000单项选择题", "heading"),
        P.Block("docx", "Normal", "1. 下列说法正确的是（\u3000）", "para"),
        *[P.Block("docx", "Normal", f"{L}. 选项{L}", "para") for L in "ABCD"],
        P.Block("docx", "Heading 1", "第二部分\u3000程序分析题", "heading"),
        P.Block("docx", "Heading 2", "1. 字符串处理", "heading"),
        P.Block("docx", "Normal", "补全代码，输出字符串长度。", "para"),
        P.Block("docx", "Normal", "length = ______①______(text)", "para"),
        P.Block("docx", "Heading 1", "参考答案与解析", "heading"),
        P.Block("docx", "Heading 2", "一、单项选择题答案与解析", "heading"),
        P.Block("docx", "Table", "题号\t答案\t简要解析\n1\tB\t基础概念题。", "table"),
        P.Block("docx", "Heading 2", "二、程序分析题答案", "heading"),
        P.Block("docx", "Heading 3", "1. 字符串处理", "heading"),
        P.Block("docx", "Normal", "① len", "para"),
    ]
    quiz = parse_blocks(blocks, source_file="python.docx")
    assert len(quiz.questions) == 2
    single = next(q for q in quiz.questions if q.type == "single")
    blank = next(q for q in quiz.questions if q.type == "blank")
    assert single.answer == ["B"]
    assert blank.answer == ["len"]
    assert "knowledge" not in quiz.ignored_summary
    assert "essay" not in quiz.ignored_summary
