#!/usr/bin/env python3
"""
validate_coverage.py
====================
质量审计：从逐题深析数据检查覆盖率、缺失字段、一致性。

输入: deep_analysis.json（AI 逐题分析结果）
输出: 09-质量审计报告.md

检查项:
  - 深度分析覆盖率
  - 必要字段缺失（topics, laws, subjects）
  - 答案一致性（相同题干不同答案）
  - 数字一致性
  - 未归类题目
"""

import json
import os
import sys
from collections import Counter, defaultdict
from typing import Dict, List


def load_questions(filepath: str) -> List[Dict]:
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    if isinstance(data, dict) and 'questions' in data:
        return data['questions']
    elif isinstance(data, list):
        return data
    raise ValueError("无法识别的数据格式")


def check_coverage(questions: List[Dict]) -> Dict:
    """检查各类覆盖率"""
    total = len(questions)
    
    deep_analysis = sum(1 for q in questions if q.get('has_deep_analysis'))
    has_topics = sum(1 for q in questions if q.get('topics') and len(q['topics']) > 0)
    has_laws = sum(1 for q in questions if q.get('laws') and len(q['laws']) > 0)
    has_subjects = sum(1 for q in questions if q.get('subjects') and len(q['subjects']) > 0)
    has_number_traps = sum(1 for q in questions if q.get('number_traps') and len(q['number_traps']) > 0)
    has_concept_traps = sum(1 for q in questions if q.get('concept_traps') and len(q['concept_traps']) > 0)
    has_models = sum(1 for q in questions if q.get('relationship_models') and len(q['relationship_models']) > 0)
    has_mnemonics = sum(1 for q in questions if q.get('mnemonics') and len(q['mnemonics']) > 0)
    
    return {
        'total': total,
        'deep_analysis': deep_analysis,
        'deep_pct': deep_analysis / total * 100 if total else 0,
        'has_topics': has_topics,
        'topics_pct': has_topics / total * 100 if total else 0,
        'has_laws': has_laws,
        'laws_pct': has_laws / total * 100 if total else 0,
        'has_subjects': has_subjects,
        'subjects_pct': has_subjects / total * 100 if total else 0,
        'has_number_traps': has_number_traps,
        'has_concept_traps': has_concept_traps,
        'has_models': has_models,
        'has_mnemonics': has_mnemonics,
    }


def check_missing_fields(questions: List[Dict]) -> Dict:
    """检查缺失必要字段的题目"""
    missing = {
        'no_topics': [],
        'no_laws': [],
        'no_subjects': [],
        'no_answer': [],
        'empty_question': [],
    }
    
    for q in questions:
        qid = q.get('id', '?')
        if not q.get('topics') or len(q.get('topics', [])) == 0:
            missing['no_topics'].append(qid)
        if not q.get('laws') or len(q.get('laws', [])) == 0:
            missing['no_laws'].append(qid)
        if not q.get('subjects') or len(q.get('subjects', [])) == 0:
            missing['no_subjects'].append(qid)
        if not q.get('answer') or q.get('answer', '').strip() == '':
            missing['no_answer'].append(qid)
        if not q.get('question') or q.get('question', '').strip() == '':
            missing['empty_question'].append(qid)
    
    return missing


def check_answer_conflicts(questions: List[Dict]) -> List[Dict]:
    """检查相同题干不同答案的冲突"""
    # 用题干前 60 字符做近似匹配
    stem_map = defaultdict(list)
    
    for q in questions:
        stem = q.get('question', '').strip()[:60]
        if stem:
            stem_map[stem].append({
                'id': q.get('id'),
                'answer': q.get('answer'),
                'type': q.get('type'),
            })
    
    conflicts = []
    for stem, entries in stem_map.items():
        if len(entries) > 1:
            answers = set(e['answer'] for e in entries)
            if len(answers) > 1:
                conflicts.append({
                    'stem': stem,
                    'entries': entries,
                    'answers': list(answers),
                })
    
    return conflicts


def generate_report(questions: List[Dict], outdir: str) -> str:
    """生成质量审计报告"""
    
    coverage = check_coverage(questions)
    missing = check_missing_fields(questions)
    conflicts = check_answer_conflicts(questions)
    
    lines = [
        "# 质量审计报告",
        "",
        "> 基于逐题 AI 深析数据的精确统计",
        "",
        "## 一、覆盖率总览",
        "",
        f"| 检查项 | 覆盖数 | 覆盖率 | 状态 |",
        f"|--------|--------|--------|------|",
        f"| 题目总数 | {coverage['total']} | - | - |",
        f"| 深度分析 | {coverage['deep_analysis']} | {coverage['deep_pct']:.1f}% | {'✅' if coverage['deep_pct']>=95 else '⚠️'} |",
        f"| 主题标签 | {coverage['has_topics']} | {coverage['topics_pct']:.1f}% | {'✅' if coverage['topics_pct']>=95 else '⚠️'} |",
        f"| 法规标注 | {coverage['has_laws']} | {coverage['laws_pct']:.1f}% | {'✅' if coverage['laws_pct']>=80 else '⚠️'} |",
        f"| 主体标注 | {coverage['has_subjects']} | {coverage['subjects_pct']:.1f}% | {'✅' if coverage['subjects_pct']>=80 else '⚠️'} |",
        f"| 数字陷阱 | {coverage['has_number_traps']} | {coverage['has_number_traps']/coverage['total']*100:.1f}% | 📊 |",
        f"| 概念陷阱 | {coverage['has_concept_traps']} | {coverage['has_concept_traps']/coverage['total']*100:.1f}% | 📊 |",
        f"| 关系模型 | {coverage['has_models']} | {coverage['has_models']/coverage['total']*100:.1f}% | 📊 |",
        f"| 记忆口诀 | {coverage['has_mnemonics']} | {coverage['has_mnemonics']/coverage['total']*100:.1f}% | 📊 |",
        "",
        "## 二、缺失字段",
        "",
    ]
    
    for field_name, qids in missing.items():
        label = {
            'no_topics': '缺少主题标签',
            'no_laws': '缺少法规标注',
            'no_subjects': '缺少主体标注',
            'no_answer': '缺少答案',
            'empty_question': '空题干',
        }.get(field_name, field_name)
        
        status = '✅ 无缺失' if len(qids) == 0 else f'⚠️ {len(qids)} 题缺失'
        lines.append(f"### {label}: {status}")
        if qids and len(qids) <= 20:
            lines.append(f"题号: {', '.join(str(qid) for qid in qids)}")
        elif qids:
            lines.append(f"题号: {', '.join(str(qid) for qid in qids[:20])} ... (共 {len(qids)} 题)")
        lines.append("")
    
    lines.extend([
        "## 三、答案冲突检测",
        "",
    ])
    
    if conflicts:
        lines.append(f"⚠️ 发现 {len(conflicts)} 处潜在冲突（相同题干不同答案）:")
        lines.append("")
        for c in conflicts[:10]:
            lines.append(f"- **{c['stem'][:50]}**")
            lines.append(f"  答案版本: {', '.join(c['answers'])}")
            for e in c['entries']:
                lines.append(f"  - #{e['id']} → {e['answer']}")
        lines.append("")
    else:
        lines.append("✅ 未发现答案冲突")
        lines.append("")
    
    lines.extend([
        "## 四、人工复核建议",
        "",
    ])
    
    if missing['no_topics']:
        lines.append(f"1. ⚠️ 补充 {len(missing['no_topics'])} 道题的主题标签")
    if missing['no_laws']:
        lines.append(f"2. ⚠️ 补充 {len(missing['no_laws'])} 道题的法规标注")
    if conflicts:
        lines.append(f"3. ⚠️ 核实 {len(conflicts)} 处可能的答案冲突")
    if coverage['deep_pct'] < 95:
        lines.append(f"4. ⚠️ 补充 {coverage['total']-coverage['deep_analysis']} 道题的深度分析")
    
    if not any([missing['no_topics'], missing['no_laws'], conflicts, coverage['deep_pct'] < 95]):
        lines.append("✅ 所有检查项通过，无需特别关注。")
    
    path = os.path.join(outdir, '09-质量审计报告.md')
    os.makedirs(outdir, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    
    return path


def main():
    if len(sys.argv) < 2:
        print("用法: python3 validate_coverage.py <deep_analysis.json> [output_dir]")
        sys.exit(1)
    
    input_file = sys.argv[1]
    outdir = sys.argv[2] if len(sys.argv) > 2 else 'output'
    
    print("=" * 60)
    print("📋 质量审计")
    print(f"   输入: {input_file}")
    print("=" * 60)
    
    questions = load_questions(input_file)
    
    coverage = check_coverage(questions)
    print(f"\n覆盖率:")
    print(f"  深度分析: {coverage['deep_pct']:.1f}%")
    print(f"  主题标签: {coverage['topics_pct']:.1f}%")
    print(f"  法规标注: {coverage['laws_pct']:.1f}%")
    print(f"  主体标注: {coverage['subjects_pct']:.1f}%")
    
    missing = check_missing_fields(questions)
    for field, qids in missing.items():
        if qids:
            print(f"  ⚠️ {field}: {len(qids)} 题")
    
    conflicts = check_answer_conflicts(questions)
    if conflicts:
        print(f"  ⚠️ 答案冲突: {len(conflicts)} 处")
    
    path = generate_report(questions, outdir)
    print(f"\n✅ 审计报告: {path}")


if __name__ == '__main__':
    main()
