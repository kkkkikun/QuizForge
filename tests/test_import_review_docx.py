"""复习资料 docx 导入器测试（软件工程内嵌答案 + 编译原理多题型/粗体填空）。"""

import io

from docx import Document

from scripts.import_review_docx import parse_review_docx

# 1×1 红色 PNG（复用于配图断言）
_PNG_1PX = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108020000009077"
    "53de0000000c4944415408d763f8cfc000000301010018dd8db00000000049"
    "454e44ae426082"
)


def _add(par, text):
    par.add_run(text)
    return par


def _add_bold(par, text):
    par.add_run(text).bold = True
    return par


def test_software_engineering_choice_and_skip_essay(tmp_path):
    doc = Document()
    doc.add_paragraph("软件工程习题一")
    doc.add_paragraph("1.不属于软件危机的典型表现是（C）")
    for line in ["A.对软件开发成本和进度估计不准；", "B.软件常常是不可维护的；",
                 "C.软件开发难度太大；", "D.软件产品质量靠不住；"]:
        doc.add_paragraph(line)
    doc.add_paragraph("2.软件配置管理任务包括：标识、版本控制、变化控制、（D）和报告。")
    for line in ["A.需求分析；", "B.概要设计；", "C.软件规模估算；", "D.配置审计；"]:
        doc.add_paragraph(line)
    doc.add_paragraph("软件工程习题二")
    doc.add_paragraph("1.需求分析阶段的主要模型包括哪些模型？")
    doc.add_paragraph("解析: 功能模型、数据模型、行为模型。")

    path = tmp_path / "se.docx"
    doc.save(path)
    quiz = parse_review_docx(str(path), title="软件工程习题一", source_file="se.docx")
    qs = quiz["questions"]
    assert len(qs) == 2
    assert qs[0]["stem"] == "不属于软件危机的典型表现是（  ）"
    assert qs[0]["options"]["C"] == "软件开发难度太大"
    assert qs[0]["answer"] == ["C"]
    assert qs[1]["stem"] == "软件配置管理任务包括：标识、版本控制、变化控制、（  ）和报告。"
    assert qs[1]["answer"] == ["D"]


def test_compiler_choice_fill_judge_and_skip_essay(tmp_path):
    doc = Document()
    doc.add_paragraph("第1章 程序设计语言与编译程序")
    doc.add_paragraph("一、选择题")
    doc.add_paragraph("1. 计算机唯一能够直接识别并接受的语言是（ C ）。")
    for line in ["A. 汇编语言", "B. 高级语言", "C. 机器语言", "D. C语言"]:
        doc.add_paragraph(line)
    doc.add_paragraph("二、填空题")
    p = doc.add_paragraph()
    _add(p, "1. 词法分析程序的输入是 ")
    _add_bold(p, "源程序字符串")
    _add(p, "，输出是 ")
    _add_bold(p, "单词符号序列")
    _add(p, "。")
    doc.add_paragraph("三、判断题")
    doc.add_paragraph("1. 几乎所有的语言都允许保留字作标识符。（ × ）")
    doc.add_paragraph("三、简答题")
    doc.add_paragraph("1. 请简述编译程序的五个阶段。")
    doc.add_paragraph("答案：词法分析、语法分析等。")

    path = tmp_path / "compiler.docx"
    doc.save(path)
    quiz = parse_review_docx(str(path), title="编译原理", source_file="compiler.docx")
    qs = quiz["questions"]
    assert [q["type"] for q in qs] == ["single", "blank", "single"]
    assert qs[0]["stem"] == "计算机唯一能够直接识别并接受的语言是（  ）。"
    assert qs[0]["answer"] == ["C"]
    assert qs[0]["section"] == "第1章 程序设计语言与编译程序·选择题"
    assert qs[1]["answer"] == ["源程序字符串", "单词符号序列"]
    assert qs[1]["stem"].startswith("词法分析程序的输入是 ")
    assert "______①______" in qs[1]["stem"] and "______②______" in qs[1]["stem"]
    assert qs[1]["options"] is None
    assert qs[2]["options"] == {"A": "对", "B": "错"}
    assert qs[2]["answer"] == ["B"]
    assert qs[2]["stem"] == "几乎所有的语言都允许保留字作标识符。（  ）"
    assert "简答" not in qs[2]["stem"]


def test_compiler_new_review_inline_options_underscore_and_essay_blocks(tmp_path):
    """新版综合复习：同行多选项、下划线填空、简答题、表格与图片参考答案块。"""
    doc = Document()
    doc.add_paragraph("第1章、编译程序")
    doc.add_paragraph("一、选择题")
    doc.add_paragraph("1、语法分析器的输入是（ B ）")
    doc.add_paragraph("A．源程序文本      B．Token 单词序列       C．中间代码          D．目标代码")
    doc.add_paragraph("二、填空题")
    doc.add_paragraph("1．词法分析程序的输入是____源程序字符串____，输出是__单词符号序列___。")
    doc.add_paragraph("三、简答题")
    doc.add_paragraph("1、已知文法 G。")
    doc.add_paragraph("（1）写出最左推导；")
    doc.add_paragraph("答：")
    doc.add_paragraph("（1）最左推导：S ⇒ a。")
    doc.add_paragraph("综合简答题")
    doc.add_paragraph("2．编译程序与解释程序的根本区别是什么？")
    doc.add_paragraph("根本区别：是否生成独立的目标程序。")
    doc.add_paragraph("综合计算题")
    doc.add_paragraph("题1　状态转换矩阵")
    doc.add_paragraph("题目")
    doc.add_paragraph("已知 DFA M。")
    doc.add_paragraph("解：状态矩阵如下：")
    table = doc.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "状态"
    table.cell(0, 1).text = "a"
    table.cell(1, 0).text = "0"
    table.cell(1, 1).text = "1"
    doc.add_paragraph("如图1所示。")
    doc.add_paragraph().add_run().add_picture(io.BytesIO(_PNG_1PX))
    doc.add_paragraph("图1　状态图")

    path = tmp_path / "review.docx"
    doc.save(path)
    quiz = parse_review_docx(str(path), title="编译原理综合复习", source_file="review.docx")
    qs = quiz["questions"]
    assert [q["type"] for q in qs] == ["single", "blank", "essay", "essay", "essay"]

    assert qs[0]["stem"] == "语法分析器的输入是（  ）"
    assert qs[0]["options"] == {"A": "源程序文本", "B": "Token 单词序列",
                                "C": "中间代码", "D": "目标代码"}
    assert qs[0]["answer"] == ["B"]
    assert qs[0]["section"] == "第1章 编译程序·选择题"

    assert qs[1]["answer"] == ["源程序字符串", "单词符号序列"]
    assert "______①______" in qs[1]["stem"] and "______②______" in qs[1]["stem"]
    assert qs[1]["section"] == "第1章 编译程序·填空题"

    assert qs[2]["section"] == "第1章 编译程序·简答题"
    assert qs[2]["stem"] == "已知文法 G。\n（1）写出最左推导；"
    assert qs[2]["answer_blocks"] == [{"kind": "text", "text": "（1）最左推导：S ⇒ a。"}]

    assert qs[3]["section"] == "综合简答题"
    assert qs[3]["stem"] == "编译程序与解释程序的根本区别是什么？"
    assert qs[3]["answer_blocks"] == [{"kind": "text", "text": "根本区别：是否生成独立的目标程序。"}]

    assert qs[4]["section"] == "综合计算题"
    assert qs[4]["stem"] == "状态转换矩阵\n已知 DFA M。"
    kinds = [b["kind"] for b in qs[4]["answer_blocks"]]
    assert kinds == ["text", "table", "text", "image", "text"]
    assert qs[4]["answer_blocks"][0]["text"] == "状态矩阵如下："
    assert qs[4]["answer_blocks"][1]["rows"] == [["状态", "a"], ["0", "1"]]
    assert qs[4]["answer_blocks"][3]["data"]
    assert qs[4]["answer_blocks"][4]["text"] == "图1　状态图"
