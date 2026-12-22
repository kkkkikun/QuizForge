"""复习资料 docx 导入器测试（软件工程内嵌答案 + 编译原理多题型/粗体填空）。"""

from docx import Document

from scripts.import_review_docx import parse_review_docx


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
