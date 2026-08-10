#!/usr/bin/env python3
"""
aggregate_from_questions.py
===========================
从 AI 逐题深析 JSON 中做纯数据聚合。零关键字推测、零正则推断。

输入: deep_analysis.json（AI 逐题分析结果）
输出: knowledge_base.json（去重汇总的知识底库）
      各类 Markdown 统计报告

原则:
  - 只做 JSON 字段的读取 / 合并 / 分组 / 计数
  - 不允许任何 keywords 匹配分类、正则推断、频率估算
  - 所有统计数字都是精确值
"""

import json
import os
import sys
from collections import Counter, defaultdict
from typing import Dict, List, Any


def load_analysis(filepath: str) -> Dict[str, Any]:
    """加载 AI 逐题深析 JSON"""
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    # 支持两种格式: {total, questions: [...]} 或 [...]
    if isinstance(data, dict) and 'questions' in data:
        questions = data['questions']
        total = data.get('total', len(questions))
    elif isinstance(data, list):
        questions = data
        total = len(questions)
    else:
        raise ValueError(f"无法识别的数据格式: {type(data)}")
    
    print(f"📦 加载题目: {total} 道")
    return questions, total


def aggregate_stats(questions: List[Dict]) -> Dict[str, Any]:
    """纯计数聚合 - 从每道题的字段中精确统计"""
    
    stats = {
        "total": len(questions),
        "type_counts": Counter(),
        "topic_counts": Counter(),
        "law_counts": Counter(),
        "subject_counts": Counter(),
        "lifecycle_counts": Counter(),
        "has_deep_analysis": 0,
        "has_number_traps": 0,
        "has_concept_traps": 0,
        "has_models": 0,
        "has_mnemonics": 0,
    }
    
    for q in questions:
        # 题型统计
        stats["type_counts"][q.get('type', 'unknown')] += 1
        
        # 深度分析覆盖率
        if q.get('has_deep_analysis'):
            stats["has_deep_analysis"] += 1
        
        # 主题统计（每道题的主题列表）
        for t in (q.get('topics') or []):
            stats["topic_counts"][t] += 1
        
        # 法规统计
        for law in (q.get('laws') or []):
            if isinstance(law, str):
                stats["law_counts"][law] += 1
            elif isinstance(law, dict):
                stats["law_counts"][law.get('name', law.get('法规', 'unknown'))] += 1
        
        # 主体统计
        for subj in (q.get('subjects') or []):
            if isinstance(subj, str):
                stats["subject_counts"][subj] += 1
            elif isinstance(subj, dict):
                stats["subject_counts"][subj.get('name', subj.get('主体', 'unknown'))] += 1
        
        # 生命周期统计
        stage = q.get('lifecycle_stage', '')
        if stage:
            stats["lifecycle_counts"][stage] += 1
        
        # 数字陷阱统计
        if q.get('number_traps') and len(q['number_traps']) > 0:
            stats["has_number_traps"] += 1
        
        # 概念陷阱统计
        if q.get('concept_traps') and len(q['concept_traps']) > 0:
            stats["has_concept_traps"] += 1
        
        # 关系模型统计
        if q.get('relationship_models') and len(q['relationship_models']) > 0:
            stats["has_models"] += 1
        
        # 口诀统计
        if q.get('mnemonics') and len(q['mnemonics']) > 0:
            stats["has_mnemonics"] += 1
    
    return stats


def aggregate_topics(questions: List[Dict]) -> Dict[str, Dict]:
    """从每道题的 topics 字段聚合主题，附带来源题号"""
    topics = defaultdict(lambda: {"qids": [], "count": 0})
    
    for q in questions:
        qid = q.get('id', '?')
        for t in (q.get('topics') or []):
            topics[t]["qids"].append(qid)
            topics[t]["count"] += 1
    
    return dict(topics)


def aggregate_laws(questions: List[Dict]) -> Dict[str, Dict]:
    """从每道题的 laws 字段聚合法规"""
    laws = defaultdict(lambda: {
        "qids": [],
        "count": 0,
        "articles": [],
        "full_name": "",
    })
    
    for q in questions:
        qid = q.get('id', '?')
        for law_item in (q.get('laws') or []):
            if isinstance(law_item, str):
                name = law_item
                article = ""
                summary = ""
            elif isinstance(law_item, dict):
                name = law_item.get('name', law_item.get('法规', ''))
                article = law_item.get('article', law_item.get('条款', ''))
                summary = law_item.get('summary', law_item.get('summary', ''))
            else:
                continue
            
            laws[name]["qids"].append(qid)
            laws[name]["count"] += 1
            if article and article not in laws[name]["articles"]:
                laws[name]["articles"].append(article)
            if not laws[name]["full_name"] and isinstance(law_item, dict):
                laws[name]["full_name"] = summary
    
    return dict(laws)


def aggregate_subjects(questions: List[Dict]) -> Dict[str, Dict]:
    """从每道题的 subjects 字段聚合主体/角色"""
    subjects = defaultdict(lambda: {
        "qids": [],
        "count": 0,
        "role": "",
        "responsibilities": [],
    })
    
    for q in questions:
        qid = q.get('id', '?')
        for subj_item in (q.get('subjects') or []):
            if isinstance(subj_item, str):
                name = subj_item
                role = ""
                resp = ""
            elif isinstance(subj_item, dict):
                name = subj_item.get('name', subj_item.get('主体', ''))
                role = subj_item.get('role', subj_item.get('角色', ''))
                resp = subj_item.get('responsibility', subj_item.get('责任', ''))
            else:
                continue
            
            subjects[name]["qids"].append(qid)
            subjects[name]["count"] += 1
            if role and not subjects[name]["role"]:
                subjects[name]["role"] = role
            if resp and resp not in subjects[name]["responsibilities"]:
                subjects[name]["responsibilities"].append(resp)
    
    return dict(subjects)


def aggregate_number_traps(questions: List[Dict]) -> List[Dict]:
    """从每道题的 number_traps 字段聚合数字陷阱"""
    traps = []
    seen = set()
    
    for q in questions:
        qid = q.get('id', '?')
        for trap in (q.get('number_traps') or []):
            # 用 value+unit+context 作为去重键
            value = trap.get('value', '')
            unit = trap.get('unit', '')
            context = trap.get('context', '')
            key = f"{value}|{unit}|{context}"
            
            if key in seen:
                # 追加题目
                for existing in traps:
                    ek = f"{existing.get('value','')}|{existing.get('unit','')}|{existing.get('context','')}"
                    if ek == key:
                        if qid not in existing.get('qids', []):
                            existing.setdefault('qids', []).append(qid)
                        break
            else:
                seen.add(key)
                traps.append({
                    **trap,
                    "qids": [qid],
                    "question_stem": q.get('question', ''),
                    "answer": q.get('answer', ''),
                    "topics": q.get('topics', []),
                })
    
    return traps


def aggregate_concept_traps(questions: List[Dict]) -> List[Dict]:
    """从每道题的 concept_traps 字段聚合概念陷阱"""
    traps = []
    seen = set()
    
    for q in questions:
        qid = q.get('id', '?')
        for trap in (q.get('concept_traps') or []):
            # 用概念对作为去重键
            a = trap.get('pair', trap.get('concept_a', ''))
            key = a.lower().strip()
            
            if key in seen:
                for existing in traps:
                    ek = existing.get('pair', existing.get('concept_a', '')).lower().strip()
                    if ek == key:
                        existing.setdefault('qids', []).append(qid)
                        existing['occurs'] = existing.get('occurs', 1) + 1
                        break
            else:
                seen.add(key)
                traps.append({
                    **trap,
                    "qids": [qid],
                    "occurs": 1,
                })
    
    return traps


def aggregate_models(questions: List[Dict]) -> Dict[str, List[Dict]]:
    """从每道题 relationship_models 字段聚合关系模型"""
    models_by_type = defaultdict(list)
    seen = set()
    
    for q in questions:
        qid = q.get('id', '?')
        for model in (q.get('relationship_models') or []):
            model_type = model.get('type', 'unknown')
            content = model.get('content', str(model))
            key = f"{model_type}|{content}"
            
            if key in seen:
                # 追加来源
                for existing in models_by_type[model_type]:
                    ek = f"{model_type}|{existing.get('content','')}"
                    if ek == key:
                        existing.setdefault('qids', []).append(qid)
                        existing['count'] = existing.get('count', 1) + 1
                        break
            else:
                seen.add(key)
                models_by_type[model_type].append({
                    **model,
                    "qids": [qid],
                    "count": 1,
                })
    
    return dict(models_by_type)


def aggregate_mnemonics(questions: List[Dict]) -> List[Dict]:
    """从每道题的 mnemonics 字段聚合口诀"""
    all_mnemonics = []
    
    for q in questions:
        qid = q.get('id', '?')
        for mnem in (q.get('mnemonics') or []):
            if isinstance(mnem, str):
                all_mnemonics.append({
                    "content": mnem,
                    "qids": [qid],
                    "topic": (q.get('topics') or [''])[0] if q.get('topics') else '',
                })
            elif isinstance(mnem, dict):
                all_mnemonics.append({
                    **mnem,
                    "qids": [qid],
                })
    
    return all_mnemonics


def build_knowledge_base(questions: List[Dict]) -> Dict[str, Any]:
    """构建完整知识底库"""
    
    print("\n🔍 从逐题分析中聚合数据...")
    
    stats = aggregate_stats(questions)
    print(f"  题型分布: {dict(stats['type_counts'])}")
    print(f"  深度分析覆盖率: {stats['has_deep_analysis']}/{stats['total']}")
    print(f"  主题数: {len(stats['topic_counts'])}")
    print(f"  法规数: {len(stats['law_counts'])}")
    print(f"  主体数: {len(stats['subject_counts'])}")
    
    topics = aggregate_topics(questions)
    print(f"  → 聚合主题: {len(topics)} 个")
    
    laws = aggregate_laws(questions)
    print(f"  → 聚合法规: {len(laws)} 个")
    
    subjects = aggregate_subjects(questions)
    print(f"  → 聚合主体: {len(subjects)} 个")
    
    number_traps = aggregate_number_traps(questions)
    print(f"  → 数字陷阱: {len(number_traps)} 条（去重后）")
    
    concept_traps = aggregate_concept_traps(questions)
    print(f"  → 概念陷阱: {len(concept_traps)} 对（去重后）")
    
    models = aggregate_models(questions)
    total_models = sum(len(v) for v in models.values())
    print(f"  → 关系模型: {total_models} 个（{dict((k,len(v)) for k,v in models.items())}）")
    
    mnemonics = aggregate_mnemonics(questions)
    print(f"  → 口诀: {len(mnemonics)} 条")
    
    return {
        "meta": {
            "generated_from": "aggregate_from_questions.py",
            "method": "pure_aggregation_from_per_question_analysis",
            "zero_keyword_matching": True,
        },
        "stats": {
            "total": stats["total"],
            "type_counts": dict(stats["type_counts"]),
            "has_deep_analysis": stats["has_deep_analysis"],
            "has_number_traps": stats["has_number_traps"],
            "has_concept_traps": stats["has_concept_traps"],
            "has_models": stats["has_models"],
            "has_mnemonics": stats["has_mnemonics"],
            "topic_count": len(topics),
            "law_count": len(laws),
            "subject_count": len(subjects),
        },
        "topics": topics,
        "laws": laws,
        "subjects": subjects,
        "number_traps": number_traps,
        "concept_traps": concept_traps,
        "models": models,
        "mnemonics": mnemonics,
        "lifecycle_counts": dict(stats["lifecycle_counts"]),
        "topic_counts": dict(stats["topic_counts"]),
        "law_counts": dict(stats["law_counts"]),
        "subject_counts": dict(stats["subject_counts"]),
    }


def save_output(knowledge_base: Dict, outdir: str) -> str:
    """保存知识底库"""
    os.makedirs(outdir, exist_ok=True)
    filepath = os.path.join(outdir, 'knowledge_base.json')
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(knowledge_base, f, ensure_ascii=False, indent=2)
    print(f"\n✅ 知识底库已保存: {filepath}")
    return filepath


def main():
    if len(sys.argv) < 2:
        print("用法: python3 aggregate_from_questions.py <deep_analysis.json> [output_dir]")
        print("示例: python3 aggregate_from_questions.py deep_analysis.json output/")
        sys.exit(1)
    
    input_file = sys.argv[1]
    outdir = sys.argv[2] if len(sys.argv) > 2 else 'output'
    
    print("=" * 60)
    print("📊 从逐题深析数据聚合知识底库")
    print(f"   输入: {input_file}")
    print(f"   方式: 纯 JSON 字段读取/合并/计数（零推测）")
    print("=" * 60)
    
    questions, total = load_analysis(input_file)
    knowledge_base = build_knowledge_base(questions)
    save_output(knowledge_base, outdir)
    
    print("\n" + "=" * 60)
    print("✅ 聚合完成！")
    print(f"   题目总数: {total}")
    print(f"   主题数: {knowledge_base['stats']['topic_count']}")
    print(f"   法规数: {knowledge_base['stats']['law_count']}")
    print(f"   主体数: {knowledge_base['stats']['subject_count']}")
    print(f"   数字陷阱: {len(knowledge_base['number_traps'])}")
    print(f"   概念陷阱: {len(knowledge_base['concept_traps'])}")
    print(f"   口诀: {len(knowledge_base['mnemonics'])}")
    print("=" * 60)


if __name__ == '__main__':
    main()
