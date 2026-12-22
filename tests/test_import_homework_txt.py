"""「作业详情」导出文本导入器测试（单选/多选/判断 + 折行题干与选项）。"""

import pytest

from scripts.import_homework_txt import parse_homework_text


SAMPLE = """作业详情
导论测试题
题量: 5 满分: 100
一. 单选题（共1题，2分）
1. (单选题)[1分] 马克思主义中国化时代化的第一次历史性飞跃是( )。
A. 邓小平理论
B. 毛泽东思想
我的答案:B:毛泽东思想;正确答案:B:毛泽东思想;
1.7分
答案解析：
AI讲解
2. (单选题)[1分] 在( )上，指出毛泽东思想是"中国化的马克思
主义"。
A. 党的七大
B. 党的八大
我的答案:A:党的七大;正确答案:A:党的七大;
1.7分
二. 多选题（共1题，2分）
3. (多选题)[1分] 中国特色社会主义理论体系包括( )。
A. 邓小平理论
B. 毛泽东思想
C. "三个代表"重要思想
我的答案:AC:邓小平理论; "三个代表"重要思想;正确答案:AC:邓小平理论; "三个代表"重要思想;
1.7分
三. 判断题（共2题，2分）
4. (判断题)( √ )[1分] 马克思主义中国化时代化是一脉相承又与时俱进的。
A. 对
B. 错
我的答案:对正确答案:对
1.8分
5. (判断题)( × )[1分] 党的十六大提出了"中国特色社会主义理论体系"的科学概念。
A. 对
B. 错
我的答案:错正确答案:错
1.8分
"""


def test_parse_single_multiple_judge_and_wrapped_lines():
    quiz = parse_homework_text(SAMPLE, title="测试题库", source_file="sample.txt")
    qs = quiz["questions"]
    assert len(qs) == 5
    assert [q["type"] for q in qs] == ["single", "single", "multiple", "single", "single"]
    assert [q["section"] for q in qs] == ["单选题", "单选题", "多选题", "判断题", "判断题"]
    assert qs[0]["options"] == {"A": "邓小平理论", "B": "毛泽东思想"}
    assert qs[0]["answer"] == ["B"]
    assert qs[1]["stem"].endswith('"中国化的马克思主义"。')
    assert qs[2]["answer"] == ["A", "C"]
    assert qs[3]["options"] == {"A": "对", "B": "错"}
    assert qs[3]["answer"] == ["A"]
    assert qs[4]["answer"] == ["B"]
    assert all(not q["low_confidence"] for q in qs)


def test_wrapped_option_line_is_merged():
    text = SAMPLE.replace(
        "A. 邓小平理论\nB. 毛泽东思想",
        "A. 邓小平\n理论\nB. 毛泽东思想",
        1,
    )
    qs = parse_homework_text(text)["questions"]
    assert qs[0]["options"]["A"] == "邓小平理论"


def test_question_without_score_tag_keeps_leading_blank_stem():
    text = SAMPLE.replace("1. (单选题)[1分] 马克思主义中国化时代化的第一次历史性飞跃是( )。",
                          "1. (单选题)( )是马克思主义中国化时代化的第一次历史性飞跃。")
    qs = parse_homework_text(text)["questions"]
    assert qs[0]["stem"] == "( )是马克思主义中国化时代化的第一次历史性飞跃。"
    assert qs[0]["answer"] == ["B"]


def test_invalid_answer_raises():
    bad = SAMPLE.replace("正确答案:B:毛泽东思想", "正确答案:D:毛泽东思想")
    with pytest.raises(ValueError, match="答案"):
        parse_homework_text(bad)
