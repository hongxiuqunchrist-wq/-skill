#!/usr/bin/env python3
"""
题目解析与标准化模块
支持纯文本题库（txt）的解析，将题目统一为结构化JSON。

用法:
    python parse_questions.py <input_file> [--output <output_file>]

支持格式:
    - 纯文本: 每道题以"题号."开头，以"正确答案：X"结束
    - 支持单选题、多选题、判断题
"""

import re
import json
import sys
import argparse
from pathlib import Path


def parse_txt_questions(content: str) -> list[dict]:
    """
    解析纯文本题库文件。
    题目格式: N.题干... A.选项A B.选项B C.选项C D.选项D ... 正确答案：X
    """
    # 用正确答案作为题目结束标记进行分割
    lines = content.split('\n')
    questions = []

    # 方法：逐行解析，识别题号行开始新题目
    current_q = None
    current_lines = []

    for line in lines:
        stripped = line.strip()
        # 检测题号行: 行首为数字+句点
        if re.match(r'^\d{1,4}\.\s*', stripped):
            # 保存上一题
            if current_q is not None and current_lines:
                q = _parse_single_question(current_q, '\n'.join(current_lines))
                if q:
                    questions.append(q)

            # 开始新题
            current_q = len(questions) + 1
            current_lines = [stripped]
        else:
            if current_q is not None:
                current_lines.append(stripped)

    # 保存最后一题
    if current_q is not None and current_lines:
        q = _parse_single_question(current_q, '\n'.join(current_lines))
        if q:
            questions.append(q)

    return questions


def _parse_single_question(q_num: int, text: str) -> dict | None:
    """解析单道题目"""
    text = text.strip()
    if not text or len(text) < 10:
        return None

    q_id = f"Q-{q_num:04d}"

    # 提取正确答案
    answer_match = re.search(r'正确答案[：:]\s*(\S+)', text)
    answer = ''
    if answer_match:
        answer = answer_match.group(1).strip().upper()
        # 移除正确答案后面的内容以获取纯题干
        text = text[:answer_match.start()]

    # 题目类型判定
    q_type = '单选题'
    if answer and len(answer) > 1 and all(c in 'ABCDE' for c in answer):
        q_type = '多选题'
    elif answer in ('√', '×', '对', '错', '正确', '错误'):
        q_type = '判断题'
        if answer in ('√', '对', '正确'):
            answer = '正确'
        else:
            answer = '错误'

    # 提取题号
    num_match = re.match(r'^(\d{1,4})\.\s*', text)
    if num_match:
        q_num_in_text = num_match.group(1)
        text = text[num_match.end():]

    # 分离题干和选项
    options = {}
    stem = text

    # 匹配选项模式: A. B. C. D. E.
    option_pattern = re.compile(r'([A-E])[\.．、]\s*(.+?)(?=\s*[A-E][\.．、]|\s*$)', re.DOTALL)
    option_matches = list(option_pattern.finditer(text))

    if option_matches:
        # 第一个选项之前的内容是题干
        first_opt_start = option_matches[0].start()
        stem = text[:first_opt_start].strip()
        # 提取清理题干尾部
        stem = re.sub(r'\s+$', '', stem)

        for m in option_matches:
            key = m.group(1).upper()
            val = m.group(2).strip()
            if key not in ('F', 'G', 'H'):  # 跳过非选项字母
                options[key] = val

    # 题干清洗
    stem = re.sub(r'\s+', ' ', stem).strip()
    # 去除题干中的无关水印
    stem = re.sub(r'第\d+页\s*/\s*共\d+页', '', stem)

    return {
        'question_id': q_id,
        'question_number': q_num_in_text if num_match else str(q_num),
        'question_type': q_type,
        'stem': stem,
        'options': options,
        'answer': answer,
        'raw_text': text
    }


def parse_file(filepath: str) -> list[dict]:
    """读取文件并解析"""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"文件不存在: {filepath}")

    content = path.read_text(encoding='utf-8', errors='replace')
    return parse_txt_questions(content)


def generate_summary(questions: list[dict]) -> dict:
    """生成解析汇总"""
    total = len(questions)
    type_counts = {}
    has_answer = 0
    has_options = 0

    for q in questions:
        qt = q['question_type']
        type_counts[qt] = type_counts.get(qt, 0) + 1
        if q['answer']:
            has_answer += 1
        if q['options']:
            has_options += 1

    return {
        'total_questions': total,
        'type_distribution': type_counts,
        'with_answer': has_answer,
        'with_options': has_options,
        'answer_coverage': f"{has_answer}/{total}" if total > 0 else "0/0"
    }


def main():
    parser = argparse.ArgumentParser(description='题库解析与标准化')
    parser.add_argument('input', help='输入题库文件路径')
    parser.add_argument('--output', '-o', help='输出JSON文件路径', default='parsed_questions.json')
    parser.add_argument('--summary', '-s', help='仅输出摘要', action='store_true')

    args = parser.parse_args()

    print(f"📖 解析题库: {args.input}")
    questions = parse_file(args.input)

    if not questions:
        print("❌ 未解析到任何题目！")
        sys.exit(1)

    summary = generate_summary(questions)
    print(f"\n✅ 解析完成:")
    print(f"   总题数: {summary['total_questions']}")
    print(f"   题型分布: {summary['type_distribution']}")
    print(f"   有答案: {summary['with_answer']}/{summary['total_questions']}")
    print(f"   有选项: {summary['with_options']}/{summary['total_questions']}")

    if args.summary:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return

    # 保存
    output_path = Path(args.output)
    output_path.write_text(
        json.dumps({'summary': summary, 'questions': questions},
                   ensure_ascii=False, indent=2),
        encoding='utf-8'
    )
    print(f"📄 保存至: {output_path.absolute()}")


if __name__ == '__main__':
    main()
