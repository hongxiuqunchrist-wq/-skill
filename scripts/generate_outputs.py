#!/usr/bin/env python3
"""
generate_outputs.py
===================
从知识底库（knowledge_base.json）生成全部 Markdown 多形态输出。

输入: knowledge_base.json（aggregate_from_questions.py 产出）
输出:
  - 00-题库解析总表.md
  - 01-知识点总库.md
  - 02-知识网络与思维导图.md（由 build_relations.py 生成）
  - 03-数据时间对比表.md
  - 04-背诵口诀.md
  - 05-A4一页纸.md
  - 06-博客文章.md
  - 07-高频考点与薄弱区.md
  - 08-口播脚本.md

依赖: build_relations.py 先执行（生成思维导图）
"""

import json
import os
import sys
from collections import Counter
from typing import Dict, List


def load_kb(filepath: str) -> Dict:
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def generate_question_table(kb: Dict, outdir: str):
    """00-题库解析总表.md"""
    # 需要 deep_analysis.json 才能生成完整解析总表
    lines = [
        "# 题库解析总表",
        "",
        "> 提示：完整解析总表需 deep_analysis.json。请运行：",
        "> `python3 scripts/build_dashboard.py knowledge_base.json deep_analysis.json`",
        "> 然后在生成的 HTML 仪表盘中查看「📝 逐题查询」。",
        "",
        "## 统计摘要",
        "",
    ]
    stats = kb.get('stats', {})
    lines.append(f"- 题目总数: {stats.get('total', 0)}")
    lines.append(f"- 知识主题: {stats.get('topic_count', 0)}")
    lines.append(f"- 涉及法规: {stats.get('law_count', 0)}")
    lines.append(f"- 责任主体: {stats.get('subject_count', 0)}")
    lines.append("")
    
    # 主题分布表
    topic_counts = kb.get('topic_counts', kb.get('topics', {}))
    if topic_counts:
        lines.append("## 主题分布")
        lines.append("")
        lines.append("| 主题 | 题目数 |")
        lines.append("|------|--------|")
        
        if isinstance(topic_counts, dict):
            sorted_topics = sorted(topic_counts.items(), key=lambda x: -x[1])
        else:
            sorted_topics = []
        
        for name, count in sorted_topics[:30]:
            lines.append(f"| {name} | {count} |")
    
    path = os.path.join(outdir, '00-题库解析总表.md')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"  ✅ 00-题库解析总表.md")


def generate_knowledge_base_report(kb: Dict, outdir: str):
    """01-知识点总库.md"""
    lines = ["# 知识点总库", ""]
    
    # 主题
    topics = kb.get('topics', kb.get('topic_counts', {}))
    if topics:
        lines.append("## 一、知识主题")
        lines.append("")
        lines.append("| 主题 | 题目数 |")
        lines.append("|------|--------|")
        
        if isinstance(topics, dict):
            # 判断 value 是 int 还是 dict
            sample_val = next(iter(topics.values()), 0)
            if isinstance(sample_val, dict):
                sorted_topics = sorted(topics.items(), key=lambda x: -x[1].get('count', x[1].get('总题数', 0)))
                for name, info in sorted_topics:
                    count = info.get('count', info.get('总题数', 0))
                    lines.append(f"| {name} | {count} |")
            else:
                sorted_topics = sorted(topics.items(), key=lambda x: -x[1])
                for name, count in sorted_topics:
                    lines.append(f"| {name} | {count} |")
        lines.append("")
    
    # 法规
    laws = kb.get('laws', kb.get('law_counts', {}))
    if laws:
        lines.append("## 二、法规体系")
        lines.append("")
        lines.append("| 法规名称 | 题目数 |")
        lines.append("|----------|--------|")
        
        if isinstance(laws, dict):
            sample_val = next(iter(laws.values()), 0)
            if isinstance(sample_val, dict):
                sorted_laws = sorted(laws.items(), key=lambda x: -x[1].get('count', 0))
                for name, info in sorted_laws:
                    count = info.get('count', 0)
                    lines.append(f"| {name} | {count} |")
            else:
                sorted_laws = sorted(laws.items(), key=lambda x: -x[1])
                for name, count in sorted_laws:
                    lines.append(f"| {name} | {count} |")
        lines.append("")
    
    # 主体
    subjects = kb.get('subjects', kb.get('subject_counts', {}))
    if subjects:
        lines.append("## 三、责任主体")
        lines.append("")
        lines.append("| 主体/角色 | 题目数 |")
        lines.append("|-----------|--------|")
        
        if isinstance(subjects, dict):
            sample_val = next(iter(subjects.values()), 0)
            if isinstance(sample_val, dict):
                sorted_subj = sorted(subjects.items(), key=lambda x: -x[1].get('count', 0))
                for name, info in sorted_subj:
                    count = info.get('count', 0)
                    lines.append(f"| {name} | {count} |")
            else:
                sorted_subj = sorted(subjects.items(), key=lambda x: -x[1])
                for name, count in sorted_subj:
                    lines.append(f"| {name} | {count} |")
        lines.append("")
    
    path = os.path.join(outdir, '01-知识点总库.md')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"  ✅ 01-知识点总库.md")


def generate_number_tables(kb: Dict, outdir: str):
    """03-数据时间对比表.md"""
    lines = ["# 数据时间对比表", ""]
    
    number_traps = kb.get('number_traps', [])
    if not number_traps:
        lines.append("暂无数字陷阱数据。")
    else:
        # 按单位分组
        by_unit = Counter()
        for nt in number_traps:
            unit = nt.get('unit', '未分类')
            by_unit[unit] += 1
        
        lines.append("## 按单位分类统计")
        lines.append("")
        lines.append("| 单位 | 数量 |")
        lines.append("|------|------|")
        for unit, count in by_unit.most_common():
            lines.append(f"| {unit} | {count} |")
        lines.append("")
        
        # 详细列表
        lines.append("## 数字陷阱详情")
        lines.append("")
        lines.append("| 数值 | 单位 | 场景 | 关联题目数 |")
        lines.append("|------|------|------|------------|")
        
        for nt in number_traps[:100]:
            v = nt.get('value', '?')
            u = nt.get('unit', '')
            ctx = str(nt.get('context', ''))[:50]
            qids = len(nt.get('qids', []))
            lines.append(f"| {v} | {u} | {ctx} | {qids} |")
        
        lines.append("")
    
    path = os.path.join(outdir, '03-数据时间对比表.md')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"  ✅ 03-数据时间对比表.md")


def generate_mnemonics(kb: Dict, outdir: str):
    """04-背诵口诀.md"""
    lines = ["# 背诵口诀", ""]
    
    mnemonics = kb.get('mnemonics', [])
    if not mnemonics:
        lines.append("暂无口诀数据。")
    else:
        lines.append(f"共 {len(mnemonics)} 条口诀")
        lines.append("")
        
        for i, m in enumerate(mnemonics, 1):
            if isinstance(m, str):
                content = m
                qid = ''
            elif isinstance(m, dict):
                content = m.get('content', str(m))
                qid = m.get('qids', [m.get('qid', '')]) if 'qids' in m else ''
            
            lines.append(f"### {i}. {content}")
            if qid:
                qid_str = str(qid)[:50]
                lines.append(f"*来源题号: {qid_str}*")
            lines.append("")
    
    path = os.path.join(outdir, '04-背诵口诀.md')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"  ✅ 04-背诵口诀.md")


def generate_one_pager(kb: Dict, outdir: str):
    """05-A4一页纸.md"""
    stats = kb.get('stats', {})
    top_topics = kb.get('topic_counts', kb.get('topics', {}))
    
    lines = [
        "# A4 一页纸速记",
        "",
        "> 打印设置：A4, 纵向, 无页边距缩放",
        "",
        "```",
        "┌────────────────────────────────────────────┐",
        "│ ① 总览                                      │",
        f"│   题库: {stats.get('total', 0)} 题 | 主题: {stats.get('topic_count', 0)} | 法规: {stats.get('law_count', 0)}          │",
        "├──────────────────┬─────────────────────────┤",
        "│ ② 核心知识点      │ ③ 关键数据               │",
    ]
    
    if isinstance(top_topics, dict):
        sample_val = next(iter(top_topics.values()), 0)
        if isinstance(sample_val, dict):
            sorted_t = sorted(top_topics.items(), key=lambda x: -x[1].get('count', 0))[:8]
        else:
            sorted_t = sorted(top_topics.items(), key=lambda x: -x[1])[:8]
        
        for i, (name, info) in enumerate(sorted_t):
            count = info.get('count', info) if isinstance(info, dict) else info
            left = f"│   {name[:25]:25s} {str(count):>3s}   │"
            
            # 数字陷阱
            number_traps = kb.get('number_traps', [])
            if i < len(number_traps):
                nt = number_traps[i]
                right = f" {nt.get('value','')}{nt.get('unit','')}: {str(nt.get('context',''))[:25]}"
            else:
                right = ""
            lines.append(f"{left} {right[:30]:30s} │")
    
    lines.extend([
        "├──────────────────┴─────────────────────────┤",
        "│ ④ 记忆口诀                                  │",
    ])
    
    mnemonics = kb.get('mnemonics', [])
    for m in mnemonics[:5]:
        content = m.get('content', str(m)) if isinstance(m, dict) else str(m)
        lines.append(f"│   • {content[:55]} │")
    
    lines.extend([
        "└────────────────────────────────────────────┘",
        "```",
    ])
    
    path = os.path.join(outdir, '05-A4一页纸.md')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"  ✅ 05-A4一页纸.md")


def generate_blog(kb: Dict, outdir: str):
    """06-博客文章.md"""
    stats = kb.get('stats', {})
    top_topics = kb.get('topic_counts', kb.get('topics', {}))
    
    lines = [
        "# 题库知识体系深度解析",
        "",
        f"本文基于 {stats.get('total', 0)} 道题目的逐题 AI 分析，系统梳理知识体系。",
        "",
        "## 一、整体概况",
        "",
        f"题库涵盖 {stats.get('topic_count', 0)} 个知识主题，涉及 {stats.get('law_count', 0)} 部法规，",
        f"涵盖 {stats.get('subject_count', 0)} 个责任主体角色。",
        f"发现数字陷阱 {stats.get('has_number_traps', 0)} 处，概念陷阱 {stats.get('has_concept_traps', 0)} 处。",
        "",
        "## 二、核心知识点",
        "",
    ]
    
    if isinstance(top_topics, dict):
        sample_val = next(iter(top_topics.values()), 0)
        if isinstance(sample_val, dict):
            sorted_t = sorted(top_topics.items(), key=lambda x: -x[1].get('count', 0))[:10]
        else:
            sorted_t = sorted(top_topics.items(), key=lambda x: -x[1])[:10]
        
        for i, (name, info) in enumerate(sorted_t, 1):
            count = info.get('count', info) if isinstance(info, dict) else info
            pct = count / stats.get('total', 1) * 100
            lines.append(f"### {i}. {name}（{count}题, {pct:.1f}%）")
            lines.append("")
    
    lines.extend([
        "## 三、备考建议",
        "",
        "1. 优先掌握 TOP 10 高频知识点",
        "2. 重点攻克数字陷阱题型",
        "3. 建立概念对比表，区分易混概念",
        "4. 使用口诀辅助记忆关键内容",
        "",
        "---",
        "*本文由题库知识工程系统自动生成，数据来源为逐题 AI 深析结果。*",
    ])
    
    path = os.path.join(outdir, '06-博客文章.md')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"  ✅ 06-博客文章.md")


def generate_high_freq(kb: Dict, outdir: str):
    """07-高频考点与薄弱区.md"""
    stats = kb.get('stats', {})
    total = stats.get('total', 1)
    top_topics = kb.get('topic_counts', kb.get('topics', {}))
    
    lines = [
        "# 高频考点与薄弱区分析",
        "",
        "## 高频考点 TOP 20",
        "",
        "| 排名 | 知识点 | 题目数 | 占比 | 建议 |",
        "|------|--------|--------|------|------|",
    ]
    
    if isinstance(top_topics, dict):
        sample_val = next(iter(top_topics.values()), 0)
        if isinstance(sample_val, dict):
            sorted_t = sorted(top_topics.items(), key=lambda x: -x[1].get('count', 0))[:20]
        else:
            sorted_t = sorted(top_topics.items(), key=lambda x: -x[1])[:20]
        
        for i, (name, info) in enumerate(sorted_t, 1):
            count = info.get('count', info) if isinstance(info, dict) else info
            pct = count / total * 100
            suggestion = "必会" if pct > 10 else "重点" if pct > 5 else "掌握" if pct > 2 else "了解"
            lines.append(f"| {i} | {name} | {count} | {pct:.1f}% | {suggestion} |")
    
    lines.extend([
        "",
        "## 数字陷阱薄弱区",
        "",
    ])
    
    number_traps = kb.get('number_traps', [])
    if number_traps:
        lines.append(f"共 {len(number_traps)} 条数字陷阱需要重点记忆。")
        lines.append("建议使用「数字对比表」进行专项突破。")
    
    lines.extend([
        "",
        "## 概念混淆薄弱区",
        "",
    ])
    
    concept_traps = kb.get('concept_traps', [])
    if concept_traps:
        lines.append(f"共 {len(concept_traps)} 对易混概念需要辨析。")
        lines.append("建议使用「概念对比表」进行对比记忆。")
    
    path = os.path.join(outdir, '07-高频考点与薄弱区.md')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"  ✅ 07-高频考点与薄弱区.md")


def generate_oral_scripts(kb: Dict, outdir: str):
    """08-口播脚本.md"""
    stats = kb.get('stats', {})
    top_topics = kb.get('topic_counts', kb.get('topics', {}))
    
    lines = [
        "# 口播脚本集",
        "",
        "## 一、短视频口播（60秒）",
        "",
        f"【开场】今天我们来聊 {stats.get('total', 0)} 道题背后的 {stats.get('topic_count', 0)} 个核心知识点。",
        "",
    ]
    
    if isinstance(top_topics, dict):
        sample_val = next(iter(top_topics.values()), 0)
        if isinstance(sample_val, dict):
            sorted_t = sorted(top_topics.items(), key=lambda x: -x[1].get('count', 0))[:5]
        else:
            sorted_t = sorted(top_topics.items(), key=lambda x: -x[1])[:5]
        
        for i, (name, info) in enumerate(sorted_t):
            count = info.get('count', info) if isinstance(info, dict) else info
            pct = count / stats.get('total', 1) * 100
            lines.append(f"【知识点{i+1}】{name}，考察了{count}次，占比{pct:.1f}%。")
            lines.append("")
    
    lines.extend([
        "【收尾】这些考点你都掌握了吗？评论区告诉我你的正确率！",
        "",
        "## 二、知识点口播卡片（15秒/个）",
        "",
    ])
    
    mnemonics = kb.get('mnemonics', [])
    for i, m in enumerate(mnemonics[:10], 1):
        content = m.get('content', str(m)) if isinstance(m, dict) else str(m)
        lines.append(f"### 卡片{i}: {content}")
        lines.append(f"【画面】文字卡片 + {content}")
        lines.append(f"【话术】记住这句话：{content}")
        lines.append("")
    
    path = os.path.join(outdir, '08-口播脚本.md')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"  ✅ 08-口播脚本.md")


def main():
    if len(sys.argv) < 2:
        print("用法: python3 generate_outputs.py <knowledge_base.json> [output_dir]")
        print("前置: aggregate_from_questions.py + build_relations.py")
        sys.exit(1)
    
    kb_file = sys.argv[1]
    outdir = sys.argv[2] if len(sys.argv) > 2 else 'output'
    os.makedirs(outdir, exist_ok=True)
    
    print("=" * 60)
    print("📝 生成多形态内容输出")
    print(f"   知识底库: {kb_file}")
    print("=" * 60)
    
    kb = load_kb(kb_file)
    
    generate_question_table(kb, outdir)
    generate_knowledge_base_report(kb, outdir)
    generate_number_tables(kb, outdir)
    generate_mnemonics(kb, outdir)
    generate_one_pager(kb, outdir)
    generate_blog(kb, outdir)
    generate_high_freq(kb, outdir)
    generate_oral_scripts(kb, outdir)
    
    print(f"\n✅ 全部输出已生成到 {outdir}/")


if __name__ == '__main__':
    main()
