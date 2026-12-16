"""解析层测试：程序分析题（代码补全多空）+ 程序设计题（参考答案）。"""

from quizforge.model import Block
from quizforge.parse import parse_blocks


def _heading(level: int, text: str) -> Block:
    return Block("docx", f"Heading {level}", text, "heading", raw_text=text)


def _para(text: str, raw: str | None = None) -> Block:
    return Block("docx", "Normal", text, "para", raw_text=text if raw is None else raw)


def test_code_fill_questions_multiblank_with_answers():
    blocks = [
        _heading(1, "第二部分\u3000程序分析题"),
        _heading(2, "1. 字符串处理"),
        _para("补全代码，接收一个非空字符串，输出其长度、全小写形式。"),
        _para('text = input("请输入一个非空字符串：")'),
        _para("length = ______①______(text)"),
        _para("print(text.______②______())"),
        _para("print(text[______③______], text[______④______])"),
        _para("print(______⑤______ in text)"),
        _heading(2, "2. while 循环计算阶乘"),
        _para("补全代码，使用 while 循环计算 6!。"),
        _para("n = 6"),
        _para("result = ______①______"),
        _para("i = ______②______"),
        _para("while i ______③______ n:"),
        _para("    result ______④______ i", raw="    result ______④______ i"),
        _para("    i ______⑤______ 1", raw="    i ______⑤______ 1"),
        _heading(1, "参考答案与解析"),
        _heading(2, "二、程序分析题答案"),
        _heading(3, "1. 字符串处理"),
        _para('① len\u3000\u3000② lower\u3000\u3000③ 0\u3000\u3000④ -1\u3000\u3000⑤ "Py"'),
        _heading(3, "2. while 循环计算阶乘"),
        _para("① 1\u3000\u3000② 1\u3000\u3000③ <=\u3000\u3000④ *=\u3000\u3000⑤ +="),
    ]
    quiz = parse_blocks(blocks, source_file="python.docx")
    assert len(quiz.questions) == 2
    q1, q2 = quiz.questions
    assert q1.type == "blank" and q2.type == "blank"
    assert q1.num == 1 and q2.num == 2
    assert q1.answer == ["len", "lower", "0", "-1", '"Py"']
    assert q2.answer == ["1", "1", "<=", "*=", "+="]
    assert not q1.low_confidence and not q2.low_confidence
    assert "字符串处理" in q1.stem
    assert "______①______" in q1.stem
    assert "    result ______④______ i" in q2.stem  # 保留缩进
    assert "essay" not in quiz.ignored_summary
    assert "knowledge" not in quiz.ignored_summary


def test_programming_questions_with_reference_code():
    blocks = [
        _heading(1, "第三部分\u3000程序设计题"),
        _heading(2, "1. 出租车费用计算"),
        _para("某市出租车计费规则：行程不超过 2 km 收费 10 元。"),
        _heading(2, "2. 身份证号部分掩码"),
        _para("输入 18 位身份证号，将第 7～14 位替换为 8 个“*”。"),
        _heading(1, "参考答案与解析"),
        _heading(2, "三、程序设计题参考代码"),
        _heading(3, "1. 出租车费用计算"),
        _para('distance = float(input("请输入行程（km）："))'),
        _para("if distance <= 2:"),
        _para("    fare = 10", raw="    fare = 10"),
        _para("else:"),
        _para("    fare = 10 + (distance - 2) * 2.4", raw="    fare = 10 + (distance - 2) * 2.4"),
        _para('print(f"应付车费：{fare:.2f}元")'),
        _para("核对要点：1.5 km 对应 10.00 元；5 km 对应 17.20 元。"),
        _heading(3, "2. 身份证号部分掩码"),
        _para('id_number = input("请输入18位身份证号：").strip()'),
        _para('masked = id_number[:6] + "********" + id_number[14:]'),
        _para("核对要点：切片时从第 15 位开始取到末尾。"),
    ]
    quiz = parse_blocks(blocks, source_file="python.docx")
    assert len(quiz.questions) == 2
    q1, q2 = quiz.questions
    assert q1.type == "programming" and q2.type == "programming"
    assert q1.num == 1 and q2.num == 2
    assert q1.stem.startswith("出租车费用计算")
    assert "某市出租车计费规则" in q1.stem
    assert q1.answer == [
        'distance = float(input("请输入行程（km）："))\n'
        "if distance <= 2:\n"
        "    fare = 10\n"
        "else:\n"
        "    fare = 10 + (distance - 2) * 2.4\n"
        'print(f"应付车费：{fare:.2f}元")'
    ]
    assert q1.note and "核对要点" in q1.note
    assert not q1.low_confidence and not q2.low_confidence
    assert "essay" not in quiz.ignored_summary
    assert "knowledge" not in quiz.ignored_summary


def test_programming_missing_reference_code_stays_low_confidence():
    blocks = [
        _heading(1, "第三部分\u3000程序设计题"),
        _heading(2, "1. 只写思路"),
        _para("输出 hello world。"),
    ]
    quiz = parse_blocks(blocks, source_file="python.docx")
    assert len(quiz.questions) == 1
    q = quiz.questions[0]
    assert q.type == "programming"
    assert q.answer == []
    assert q.low_confidence
    assert "缺参考代码" in (q.note or "")
