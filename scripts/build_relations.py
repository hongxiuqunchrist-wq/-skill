#!/usr/bin/env python3
"""
build_relations.py
==================
从逐题深析数据构建关系网络与知识图谱。

输入: knowledge_base.json 或 deep_analysis.json（AI 逐题分析结果）
输出: knowledge_graph.json（关系网络数据）
      02-知识网络与思维导图.md（Mermaid 格式）

关系类型:
  - process_flow: 过程流（工序/步骤）
  - causal: 因果（原因→结果）
  - compare: 对比（概念A vs 概念B）
  - taxonomy: 层级分类（上位→下位）
  - timeline: 时间线
  - confusion: 易混淆

原则: 只使用逐题分析中已有的 relationship_models 字段，不凭空创建关系。
"""

import json
import os
import sys
from collections import defaultdict, Counter
from typing import Dict, List, Any, Set, Tuple


def load_data(filepath: str) -> List[Dict]:
    """加载数据，支持 knowledge_base.json 或 deep_analysis.json"""
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    # knowledge_base.json 格式
    if 'topics' in data and 'models' in data:
        print("📦 加载 knowledge_base.json")
        return data
    
    # deep_analysis.json 格式
    if isinstance(data, dict) and 'questions' in data:
        questions = data['questions']
    elif isinstance(data, list):
        questions = data
    else:
        raise ValueError(f"无法识别的数据格式")
    
    # 暂时返回原始 questions，后续做提取
    print(f"📦 加载 deep_analysis.json ({len(questions)} 题)")
    return questions


def extract_all_relations(questions: List[Dict]) -> Dict[str, List[Dict]]:
    """从每道题的关系模型中提取所有关系"""
    relations_by_type = defaultdict(list)
    
    for q in questions:
        models = q.get('relationship_models', [])
        if not models:
            continue
        
        for model in models:
            model_type = model.get('type', 'unknown')
            
            # 解析 content 字段提取节点和边
            nodes, edges = parse_model_content(model)
            
            relations_by_type[model_type].append({
                "qid": q.get('id', '?'),
                "topic": model.get('topic', ''),
                "content": model.get('content', ''),
                "nodes": nodes,
                "edges": edges,
                "description": model.get('description', ''),
            })
    
    return dict(relations_by_type)


def parse_model_content(model: Dict) -> Tuple[List[str], List[Dict]]:
    """解析关系模型内容，提取节点和边
    
    支持格式:
    - "A → B → C (在X条件下)"
    - "A --导致--> B"
    - 已包含 nodes/edges 的结构
    """
    content = model.get('content', '')
    nodes = model.get('nodes', [])
    edges = model.get('edges', [])
    
    if nodes and edges:
        return nodes, edges
    
    if not content:
        return [], []
    
    nodes = []
    edges = []
    
    # 解析 "→" 分隔的流程
    if '→' in content:
        parts = [p.strip() for p in content.split('→') if p.strip()]
        # 清理括号内容
        import re
        cleaned = [re.sub(r'\([^)]*\)', '', p).strip() for p in parts]
        nodes = list(dict.fromkeys(cleaned))  # 去重保序
        
        for i in range(len(parts) - 1):
            edges.append({
                "from": cleaned[i],
                "to": cleaned[i + 1],
                "relation": "next",
            })
    
    return nodes, edges


def build_topic_hierarchy(knowledge_base: Dict) -> Dict[str, List[str]]:
    """从主题关联构建层级结构"""
    topics = knowledge_base.get('topics', {})
    models = knowledge_base.get('models', {})
    
    # 主题 → qids
    topic_qids = {t: info.get('qids', info.get('list', [])) for t, info in topics.items()}
    
    # 从 taxonomy 关系提取层级
    hierarchy = defaultdict(list)
    
    taxonomy_models = models.get('taxonomy', [])
    for model in taxonomy_models:
        if model.get('nodes'):
            parent = model['nodes'][0] if model['nodes'] else ''
            for child in model['nodes'][1:]:
                hierarchy[parent].append(child)
    
    return dict(hierarchy)


def build_cross_references(questions: List[Dict]) -> List[Dict]:
    """构建跨题引用关系"""
    # 通过 topics 重叠发现跨题关联
    topic_to_qids = defaultdict(set)
    
    for q in questions:
        qid = q.get('id', '?')
        for topic in (q.get('topics') or []):
            topic_to_qids[topic].add(qid)
    
    # 找出共享多主题的题目对
    refs = []
    seen_pairs = set()
    
    for t, qids in topic_to_qids.items():
        if len(qids) < 2:
            continue
        qid_list = sorted(qids)
        for i in range(len(qid_list)):
            for j in range(i + 1, len(qid_list)):
                pair = (qid_list[i], qid_list[j])
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    refs.append({
                        "question_1": qid_list[i],
                        "question_2": qid_list[j],
                        "shared_topic": t,
                    })
    
    return refs


def generate_mindmap_markdown(knowledge_base: Dict) -> str:
    """生成 Mermaid 格式思维导图"""
    
    lines = ["# 知识网络与思维导图", "", "## 一、总览导图", "", "```mermaid", "mindmap"]
    
    topics = knowledge_base.get('topics', {})
    if not topics and 'topic_counts' in knowledge_base:
        topic_counts = knowledge_base['topic_counts']
        # 按频次排序
        sorted_topics = sorted(topic_counts.items(), key=lambda x: -x[1])
    elif topics:
        sorted_topics = sorted(topics.items(), key=lambda x: -x[1].get('count', x[1].get('总题数', 0)))
    else:
        sorted_topics = []
    
    total_q = knowledge_base.get('stats', {}).get('total', 0)
    lines.append(f"  root((题库总览<br/>{total_q}题))")
    
    # 取前15个主要主题
    for topic, info in sorted_topics[:15]:
        count = info.get('count', info) if isinstance(info, dict) else info
        lines.append(f"    {topic}[{topic}<br/>{count}题]")
    
    lines.append("```")
    lines.append("")
    
    # 二、关系导图 - 过程流
    models = knowledge_base.get('models', {})
    process_flows = models.get('process_flow', [])
    
    if process_flows:
        lines.append("## 二、过程流关系图")
        lines.append("")
        lines.append("```mermaid")
        lines.append("flowchart LR")
        
        for i, flow in enumerate(process_flows[:10]):
            if flow.get('edges'):
                for edge in flow['edges']:
                    src = edge.get('from', '').replace(' ', '_')
                    dst = edge.get('to', '').replace(' ', '_')
                    lines.append(f"  {src}[\"{edge.get('from', '')}\"] --> {dst}[\"{edge.get('to', '')}\"]")
            elif flow.get('nodes'):
                nodes = flow['nodes']
                for i in range(len(nodes) - 1):
                    n1 = nodes[i].replace(' ', '_')
                    n2 = nodes[i + 1].replace(' ', '_')
                    lines.append(f"  {n1}[\"{nodes[i]}\"] --> {n2}[\"{nodes[i+1]}\"]")
        
        lines.append("```")
        lines.append("")
    
    # 三、易混淆关系图
    confusion_models = models.get('compare', models.get('confusion', []))
    if confusion_models:
        lines.append("## 三、易混淆概念对比")
        lines.append("")
        
        for model in confusion_models[:15]:
            content = model.get('content', '')
            if ' vs ' in content.lower():
                parts = content.split(' vs ')
            elif '≠' in content:
                parts = content.split('≠')
            else:
                parts = [content, '']
            
            a = parts[0].strip() if len(parts) > 0 else ''
            b = parts[1].strip() if len(parts) > 1 else ''
            lines.append(f"| {a} | {b} | {model.get('qid', model.get('qids', ['?']))[0] if model.get('qids') else '?'} |")
        
        if confusion_models and not lines[-1].startswith('|'):
            lines.append("| 概念A | 概念B | 来源题号 |")
            lines.append("|--------|--------|----------|")
        
        lines.append("")
    
    return "\n".join(lines)


def build_knowledge_graph(knowledge_base: Dict) -> Dict[str, Any]:
    """构建知识图谱数据"""
    
    graph = {
        "nodes": [],
        "edges": [],
        "meta": {
            "generated_from": "build_relations.py",
            "source_data": "AI 逐题深析 → aggregate_from_questions.py",
        }
    }
    
    # 添加主题节点
    topics = knowledge_base.get('topics', {})
    for topic_name, info in topics.items():
        count = info.get('count', 0) if isinstance(info, dict) else info
        graph["nodes"].append({
            "id": f"topic:{topic_name}",
            "label": topic_name,
            "type": "topic",
            "size": count,
        })
    
    # 添加法规节点
    laws = knowledge_base.get('laws', {})
    for law_name, info in laws.items():
        count = info.get('count', 0) if isinstance(info, dict) else info
        graph["nodes"].append({
            "id": f"law:{law_name}",
            "label": law_name,
            "type": "law",
            "size": count,
        })
    
    # 添加主体节点
    subjects = knowledge_base.get('subjects', {})
    for subj_name, info in subjects.items():
        count = info.get('count', 0) if isinstance(info, dict) else info
        graph["nodes"].append({
            "id": f"subject:{subj_name}",
            "label": subj_name,
            "type": "subject",
            "size": count,
        })
    
    # 从关系模型添加边
    models = knowledge_base.get('models', {})
    for model_type, model_list in models.items():
        for model in model_list:
            for edge in model.get('edges', []):
                src = edge.get('from', '')
                dst = edge.get('to', '')
                if src and dst:
                    graph["edges"].append({
                        "source": f"topic:{src}",
                        "target": f"topic:{dst}",
                        "relation": edge.get('relation', 'connected_to'),
                        "type": model_type,
                    })
    
    return graph


def main():
    if len(sys.argv) < 2:
        print("用法: python3 build_relations.py <knowledge_base.json|deep_analysis.json> [output_dir]")
        sys.exit(1)
    
    input_file = sys.argv[1]
    outdir = sys.argv[2] if len(sys.argv) > 2 else 'output'
    os.makedirs(outdir, exist_ok=True)
    
    print("=" * 60)
    print("🔗 构建知识关系网络")
    print(f"   输入: {input_file}")
    print("=" * 60)
    
    data = load_data(input_file)
    
    # 如果是 deep_analysis 格式，先提取
    if isinstance(data, list):
        questions = data
        # 直接用 questions 构建
        relations = extract_all_relations(questions)
        cross_refs = build_cross_references(questions)
        
        # 构建简单的 knowledge_base
        knowledge_base = {
            "topics": {},
            "laws": {},
            "subjects": {},
            "models": relations,
            "stats": {"total": len(questions)},
        }
    else:
        knowledge_base = data
        relations = knowledge_base.get('models', {})
        cross_refs = []
    
    # 构建知识图谱
    print("\n🧩 构建知识图谱...")
    graph = build_knowledge_graph(knowledge_base)
    graph_path = os.path.join(outdir, 'knowledge_graph.json')
    with open(graph_path, 'w', encoding='utf-8') as f:
        json.dump(graph, f, ensure_ascii=False, indent=2)
    print(f"  ✅ 知识图谱: {len(graph['nodes'])} 节点, {len(graph['edges'])} 边")
    
    # 生成思维导图
    print("\n🗺️ 生成思维导图...")
    mindmap_md = generate_mindmap_markdown(knowledge_base)
    mindmap_path = os.path.join(outdir, '02-知识网络与思维导图.md')
    with open(mindmap_path, 'w', encoding='utf-8') as f:
        f.write(mindmap_md)
    print(f"  ✅ 思维导图: {mindmap_path}")
    
    # 输出关系统计
    print("\n📊 关系模型统计:")
    for rel_type, rel_list in relations.items():
        print(f"  {rel_type}: {len(rel_list)} 个")
    
    if cross_refs:
        print(f"\n🔗 跨题引用: {len(cross_refs)} 对")
    
    print("\n✅ 关系网络构建完成")


if __name__ == '__main__':
    main()
