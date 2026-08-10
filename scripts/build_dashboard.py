#!/usr/bin/env python3
"""
build_dashboard.py
==================
从知识底库（knowledge_base.json）生成自包含的交互式 HTML 仪表盘。

输入: knowledge_base.json（aggregate_from_questions.py 产出）
      deep_analysis.json（可选，用于逐题查询）
输出: 知识图谱_统一分析系统.html（自包含，可直接浏览器打开）

11个交互标签页:
  1. 总览仪表盘 - 统计卡片、题型/主题分布
  2. 知识点总库 - 搜索/筛选主题、法规、主体
  3. 思维导图   - Mermaid 知识结构图
  4. 数字陷阱   - 数字考点结构化卡片，点击查看关联题目
  5. 概念陷阱   - 易混概念对比表
  6. 法规体系   - 法规-条款-题目关联
  7. 主体责任   - 角色-职责-法规映射
  8. 生命周期   - 按阶段组织题目分布
  9. 逐题查询   - 按题号查询完整分析详情
  10. 关系模型  - 过程流/因果/对比/层级四类关系
  11. 质量审计   - 覆盖率、未归类、冲突检测
"""

import json
import os
import sys
from collections import Counter, defaultdict
from typing import Dict, List, Any


# ─────────────────────────────────────────────────────────
# 数据加载与 EMBED 构建
# ─────────────────────────────────────────────────────────

def load_data(input_file: str, deep_analysis_file: str = None) -> Dict:
    """加载知识底库和深析数据"""
    with open(input_file, 'r', encoding='utf-8') as f:
        kb = json.load(f)
    
    questions_light = []
    if deep_analysis_file and os.path.exists(deep_analysis_file):
        with open(deep_analysis_file, 'r', encoding='utf-8') as f:
            deep = json.load(f)
        raw_questions = deep.get('questions', deep if isinstance(deep, list) else [])
        for q in raw_questions:
            questions_light.append({
                'id': q.get('id', '?'),
                'type': q.get('type', ''),
                'question': q.get('question', ''),
                'options': q.get('options', {}),
                'answer': q.get('answer', ''),
                'topics': q.get('topics', []),
                'laws': q.get('laws', []),
                'subjects': q.get('subjects', []),
                'scene_concepts': q.get('scene_concepts', []),
                'number_traps': q.get('number_traps', []),
                'concept_traps': q.get('concept_traps', []),
                'relationship_models': q.get('relationship_models', []),
                'mnemonics': q.get('mnemonics', []),
                'exam_variations': q.get('exam_variations', []),
                'lifecycle_stage': q.get('lifecycle_stage', ''),
                'has_deep_analysis': q.get('has_deep_analysis', False),
            })
    
    return kb, questions_light


def build_embed(kb: Dict, questions_light: List[Dict]) -> Dict:
    """构建 EMBED_DATA"""
    
    stats = kb.get('stats', {})
    topics = kb.get('topics', {})
    laws = kb.get('laws', {})
    subjects = kb.get('subjects', {})
    number_traps = kb.get('number_traps', [])
    concept_traps = kb.get('concept_traps', [])
    models = kb.get('models', {})
    mnemonics = kb.get('mnemonics', [])
    
    # 排序后的主题
    top_topics = sorted(
        [(name, info.get('count', 0) if isinstance(info, dict) else info) 
         for name, info in topics.items()],
        key=lambda x: -x[1]
    )[:30]
    
    top_laws = sorted(
        [(name, info.get('count', 0) if isinstance(info, dict) else info)
         for name, info in laws.items()],
        key=lambda x: -x[1]
    )[:20]
    
    top_subjects = sorted(
        [(name, info.get('count', 0) if isinstance(info, dict) else info)
         for name, info in subjects.items()],
        key=lambda x: -x[1]
    )[:15]
    
    # 概念陷阱（附带来源和频次）
    concept_list = []
    for ct in concept_traps:
        concept_list.append({
            'pair': ct.get('pair', ct.get('concept_a', '')),
            'distinction': ct.get('distinction', ct.get('difference', '')),
            'topic': ct.get('topic', ''),
            'qids': ct.get('qids', []),
            'count': len(ct.get('qids', [])),
        })
    concept_list.sort(key=lambda x: -x['count'])
    
    # 关系模型
    all_models = []
    for model_type, model_list in models.items():
        for m in model_list:
            all_models.append({
                **m,
                'qids': m.get('qids', []),
                'count': len(m.get('qids', [])) if 'qids' in m else m.get('count', 1),
            })
    all_models.sort(key=lambda x: -x['count'])
    
    model_by_type = {}
    for mt, ml in models.items():
        model_by_type[mt] = [{
            **m,
            'count': len(m.get('qids', [])) if 'qids' in m else m.get('count', 1),
        } for m in ml]
    
    # 生命周期统计（从 questions_light 中聚合）
    lifecycle_counts = Counter()
    for q in questions_light:
        stage = q.get('lifecycle_stage', '')
        if stage:
            lifecycle_counts[stage] += 1
    
    embed = {
        'stats': stats,
        'top_topics': top_topics,
        'top_laws': top_laws,
        'top_subjects': top_subjects,
        'concept_list': concept_list,
        'all_models': [
            {'type': m.get('type',''), 'topic': m.get('topic',''), 
             'content': m.get('content',''), 'qids': m.get('qids',[]),
             'count': m.get('count',1)}
            for m in all_models
        ],
        'model_by_type': model_by_type,
        'model_by_type_counts': {k: len(v) for k, v in models.items()},
        'number_traps': number_traps,
        'mnemonics': mnemonics,
        'lifecycle_counts': dict(lifecycle_counts),
        'questions_light': questions_light,
    }
    
    return embed


# ─────────────────────────────────────────────────────────
# HTML 模板
# ─────────────────────────────────────────────────────────

HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>知识图谱 · 统一分析系统</title>
<script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
<style>
{{CSS}}
</style>
</head>
<body>
<div class="container">
    <div class="header">
        <h1>📚 知识图谱 · 统一分析系统</h1>
        <div class="subtitle">基于逐题 AI 深析 + 精确数据聚合 · {{total}} 道题目</div>
        <div class="badge-row" id="header-badges"></div>
    </div>

    <div class="nav" id="main-nav"></div>
    <div id="tab-content"></div>
</div>

<!-- 弹窗 -->
<div class="modal-overlay" id="modal-overlay">
    <div class="modal" id="modal-body"></div>
</div>

<button class="scroll-top" id="scroll-top" onclick="scrollToTop()">↑</button>

<script>
const EMBED_DATA = {{EMBED_JSON}};

// ── 初始化 ──
mermaid.initialize({startOnLoad:true, theme:'default', securityLevel:'loose'});

const tabs = [
    {id:'dashboard', name:'📊 总览仪表盘', render:renderDashboard},
    {id:'topics', name:'📚 知识点总库', render:renderTopics},
    {id:'mindmap', name:'🧩 思维导图', render:renderMindmap},
    {id:'numbers', name:'🔢 数字陷阱', render:renderNumbers},
    {id:'concepts', name:'⚠️ 概念陷阱', render:renderConcepts},
    {id:'laws', name:'⚖️ 法规体系', render:renderLaws},
    {id:'subjects', name:'👤 主体责任', render:renderSubjects},
    {id:'lifecycle', name:'🔄 生命周期', render:renderLifecycle},
    {id:'questions', name:'📝 逐题查询', render:renderQuestions},
    {id:'models', name:'🔗 关系模型', render:renderModels},
    {id:'audit', name:'📈 质量审计', render:renderAudit},
];

let currentTab = 'dashboard';

function init() {
    renderHeaderBadges();
    renderNav();
    switchTab('dashboard');
    window.addEventListener('scroll', toggleScrollTop);
}
function renderHeaderBadges() {
    const s = EMBED_DATA.stats || {};
    document.getElementById('header-badges').innerHTML = `
        <span class="badge badge-total">📋 共 ${s.total||0} 题</span>
        <span class="badge badge-topic">🏷 主题 ${s.topic_count||0}</span>
        <span class="badge badge-law">⚖ 法规 ${s.law_count||0}</span>
    `;
}
function renderNav() {
    document.getElementById('main-nav').innerHTML = tabs.map(t =>
        `<button class="nav-btn${t.id===currentTab?' active':''}" onclick="switchTab('${t.id}')">${t.name}</button>`
    ).join('');
}
function switchTab(tabId) {
    currentTab = tabId;
    document.querySelectorAll('.nav-btn').forEach((b,i) => b.classList.toggle('active', tabs[i].id===tabId));
    const tab = tabs.find(t => t.id === tabId);
    if (tab) tab.render();
    window.scrollTo({top:0, behavior:'smooth'});
}
function toggleScrollTop() {
    document.getElementById('scroll-top').classList.toggle('show', window.scrollY > 300);
}
function scrollToTop() { window.scrollTo({top:0, behavior:'smooth'}); }

// ── 弹窗 ──
function closeModal() {
    document.getElementById('modal-overlay').classList.remove('show');
}
function showModal(title, body) {
    document.getElementById('modal-body').innerHTML = `
        <button class="close" onclick="closeModal()">✕</button>
        <h3>${title}</h3>
        <div>${body}</div>
    `;
    document.getElementById('modal-overlay').classList.add('show');
    document.getElementById('modal-overlay').onclick = function(e) {
        if (e.target === this) closeModal();
    };
}

// ── 1. 总览仪表盘 ──
function renderDashboard() {
    const s = EMBED_DATA.stats || {};
    const tt = EMBED_DATA.top_topics || [];
    let html = '<div class="tab-content active">';
    html += '<div class="stats-grid">';
    html += statCard(String(s.total||0), '题目总数', '');
    html += statCard(String(s.topic_count||0), '知识主题', 'green');
    html += statCard(String(s.law_count||0), '涉及法规', 'orange');
    html += statCard(String(s.subject_count||0), '责任主体', 'purple');
    html += statCard(String(s.has_number_traps||0), '含数字陷阱', 'red');
    html += statCard(String(s.has_concept_traps||0), '含概念陷阱', 'orange');
    html += statCard(String(s.has_models||0), '含关系模型', 'green');
    html += statCard(String(s.has_mnemonics||0), '含记忆口诀', 'purple');
    html += '</div>';
    html += '<div class="card"><h2>🏷 主题分布 TOP 15</h2><table>';
    html += '<tr><th>主题</th><th>题目数</th><th>占比</th></tr>';
    tt.slice(0,15).forEach(([name,count]) => {
        html += `<tr class="clickable-row" onclick="switchTab('topics')"><td>${esc(name)}</td><td>${count}</td><td>${(count/s.total*100).toFixed(1)}%</td></tr>`;
    });
    html += '</table></div>';
    html += '</div>';
    document.getElementById('tab-content').innerHTML = html;
}
function statCard(val, label, cls) {
    return `<div class="stat-card"><div class="value${cls?' '+cls:''}">${val}</div><div class="label">${label}</div></div>`;
}

// ── 2. 知识点总库 ──
function renderTopics() {
    const tt = EMBED_DATA.top_topics || [];
    let html = '<div class="tab-content active"><div class="card">';
    html += '<h2>📚 知识点总库</h2>';
    html += '<input class="search-box" placeholder="搜索知识点..." oninput="filterTopics(this.value)">';
    html += '<table id="topics-table">';
    html += '<tr><th>#</th><th>知识点</th><th>题数</th><th>占比</th></tr>';
    tt.forEach(([name,count],i) => {
        const pct = EMBED_DATA.stats.total ? (count/EMBED_DATA.stats.total*100).toFixed(1) : '-';
        html += `<tr class="clickable-row" data-topic="${esc(name)}"><td>${i+1}</td><td>${esc(name)}</td><td>${count}</td><td>${pct}%</td></tr>`;
    });
    html += '</table></div></div>';
    document.getElementById('tab-content').innerHTML = html;
}
function filterTopics(keyword) {
    const rows = document.querySelectorAll('#topics-table tr.clickable-row');
    const kw = keyword.toLowerCase();
    rows.forEach(r => { r.style.display = r.dataset.topic?.toLowerCase().includes(kw) ? '' : 'none'; });
}

// ── 3. 思维导图 ──
function renderMindmap() {
    const tt = EMBED_DATA.top_topics || [];
    let mermaidCode = 'mindmap\\n  root((知识图谱总览))\\n';
    let col = 0;
    tt.slice(0,24).forEach(([name,count],i) => {
        if (count < 3 && i > 15) return;
        const clean = name.replace(/[()（）]/g, '').substring(0, 18);
        mermaidCode += `    ${clean}[${clean}]\\n`;
    });
    let html = '<div class="tab-content active"><div class="card">';
    html += '<h2>🧩 知识结构思维导图</h2>';
    html += `<div class="mermaid">${mermaidCode}</div>`;
    html += '<h3>主题概览</h3><div style="display:flex;flex-wrap:wrap;gap:8px;">';
    tt.forEach(([name,count]) => {
        html += `<span class="tag tag-blue">${esc(name)} (${count})</span>`;
    });
    html += '</div></div></div>';
    document.getElementById('tab-content').innerHTML = html;
    setTimeout(() => { try { mermaid.run({querySelector:'.mermaid'}); } catch(e) {} }, 100);
}

// ── 4. 数字陷阱 ──
function renderNumbers() {
    const nt = EMBED_DATA.number_traps || [];
    let html = '<div class="tab-content active"><div class="card">';
    html += `<h2>🔢 数字陷阱 (${nt.length}条)</h2>`;
    html += '<div class="number-grid">';
    nt.slice(0, 100).forEach(t => {
        const v = t.value || t.val || '?';
        const u = t.unit || '';
        const qids = t.qids || [];
        html += `<div class="number-card" onclick="showNumDetail(${JSON.stringify(esc(JSON.stringify(t))).replace(/"/g, '&quot;')})">
            <div class="number-value">${esc(String(v))}${esc(String(u))}</div>
            <div class="number-context">${esc((t.context||'').substring(0,30))}</div>
            <div class="number-count">${qids.length} 题</div>
        </div>`;
    });
    html += '</div></div></div>';
    document.getElementById('tab-content').innerHTML = html;
}
function showNumDetail(trapJson) {
    const t = typeof trapJson === 'string' ? JSON.parse(trapJson) : trapJson;
    const v = t.value || t.val || '?';
    const u = t.unit || '';
    let body = `<p><strong>数值:</strong> ${esc(String(v))}${esc(String(u))}</p>`;
    if (t.context) body += `<p><strong>场景:</strong> ${esc(t.context)}</p>`;
    if (t.correct_range) body += `<p><strong>范围:</strong> ${esc(String(t.correct_range))}</p>`;
    if (t.common_mistakes) body += `<p><strong>易混淆:</strong> ${esc(t.common_mistakes.join(' / '))}</p>`;
    body += `<p><strong>关联题目:</strong> ${(t.qids||[]).slice(0,20).map(id => `<span class="tag tag-blue" onclick="showQDetail(${id})" style="cursor:pointer">#${id}</span>`).join(' ')}</p>`;
    if (t.question_stem) body += `<p><strong>示例题干:</strong> ${esc(String(t.question_stem).substring(0,150))}</p>`;
    showModal(`🔢 ${esc(String(v))}${esc(String(u))}`, body);
}

// ── 5. 概念陷阱 ──
function renderConcepts() {
    const cl = EMBED_DATA.concept_list || [];
    let html = '<div class="tab-content active"><div class="card">';
    html += `<h2>⚠️ 易混概念对比 (${cl.length}对)</h2>`;
    html += '<div class="concept-grid">';
    cl.forEach(c => {
        html += `<div class="concept-card clickable-concept" onclick="showConceptDetail('${esc(String(c.pair))}')">
            <div class="pair">${esc(c.pair||'')}</div>
            <div class="dist">${esc((c.distinction||'').substring(0,150))}</div>
            <div class="qcount">🔗 ${(c.qids||[]).length} 题 | ${esc(c.topic||'')}</div>
        </div>`;
    });
    html += '</div></div></div>';
    document.getElementById('tab-content').innerHTML = html;
}
function showConceptDetail(pair) {
    const c = (EMBED_DATA.concept_list||[]).find(x => x.pair === pair);
    if (!c) return;
    let body = `<p><strong>对比:</strong> ${esc(c.pair||'')}</p>`;
    body += `<p><strong>区别:</strong> ${esc(c.distinction||'')}</p>`;
    body += `<p><strong>主题:</strong> ${esc(c.topic||'')}</p>`;
    body += `<p><strong>关联题目:</strong> ${(c.qids||[]).slice(0,30).map(id => `<span class="tag tag-blue" onclick="showQDetail(${id})" style="cursor:pointer">#${id}</span>`).join(' ')}</p>`;
    showModal(`⚠️ ${esc(c.pair||'')}`, body);
}

// ── 6. 法规体系 ──
function renderLaws() {
    const tl = EMBED_DATA.top_laws || [];
    let html = '<div class="tab-content active"><div class="card">';
    html += '<h2>⚖️ 法规分布</h2>';
    html += '<input class="search-box" placeholder="搜索法规..." oninput="filterLaws(this.value)">';
    html += '<table id="laws-table"><tr><th>#</th><th>法规名称</th><th>题数</th></tr>';
    tl.forEach(([name,count],i) => {
        html += `<tr class="clickable-row" data-law="${esc(name)}"><td>${i+1}</td><td>${esc(name)}</td><td>${count}</td></tr>`;
    });
    html += '</table></div></div>';
    document.getElementById('tab-content').innerHTML = html;
}
function filterLaws(keyword) {
    document.querySelectorAll('#laws-table tr.clickable-row').forEach(r => {
        r.style.display = r.dataset.law?.toLowerCase().includes(keyword.toLowerCase()) ? '' : 'none';
    });
}

// ── 7. 主体责任 ──
function renderSubjects() {
    const ts = EMBED_DATA.top_subjects || [];
    let html = '<div class="tab-content active"><div class="card">';
    html += '<h2>👤 主体责任分布</h2><table>';
    html += '<tr><th>#</th><th>主体/角色</th><th>题数</th></tr>';
    ts.forEach(([name,count],i) => {
        html += `<tr><td>${i+1}</td><td>${esc(name)}</td><td>${count}</td></tr>`;
    });
    html += '</table></div></div>';
    document.getElementById('tab-content').innerHTML = html;
}

// ── 8. 生命周期 ──
function renderLifecycle() {
    const lc = EMBED_DATA.lifecycle_counts || {};
    const entries = Object.entries(lc).sort((a,b) => b[1] - a[1]);
    let html = '<div class="tab-content active"><div class="card">';
    html += '<h2>🔄 生命周期阶段</h2>';
    if (entries.length === 0) {
        html += '<p style="color:#888">暂无生命周期数据。请在逐题分析中填写 lifecycle_stage 字段。</p>';
    } else {
        html += '<table><tr><th>阶段</th><th>题目数</th><th>占比</th></tr>';
        const total = EMBED_DATA.stats.total || 1;
        entries.forEach(([stage, count]) => {
            html += `<tr><td>${esc(stage)}</td><td>${count}</td><td>${(count/total*100).toFixed(1)}%</td></tr>`;
        });
        html += '</table>';
    }
    html += '</div></div>';
    document.getElementById('tab-content').innerHTML = html;
}

// ── 9. 逐题查询 ──
function renderQuestions() {
    const ql = EMBED_DATA.questions_light || [];
    const PAGE_SIZE = 50;
    let page = 1;
    window._qPage = page;
    window._qPageSize = PAGE_SIZE;
    
    function renderPage(p) {
        window._qPage = p;
        const start = (p-1) * PAGE_SIZE;
        const end = Math.min(start + PAGE_SIZE, ql.length);
        const totalPages = Math.ceil(ql.length / PAGE_SIZE);
        
        let html = '<div class="tab-content active"><div class="card">';
        html += `<h2>📝 逐题查询 (共 ${ql.length} 题)</h2>`;
        html += '<input class="search-box" placeholder="搜索题号或题干关键词..." oninput="searchQuestions(this.value)">';
        html += '<div class="filter-bar">';
        html += '<select onchange="filterQType(this.value)"><option value="">所有题型</option><option value="single">单选</option><option value="multi">多选</option><option value="judge">判断</option></select>';
        html += '</div>';
        html += `<div id="q-list">`;
        
        for (let i = start; i < end; i++) {
            const q = ql[i];
            html += `<div class="question-row" data-qid="${q.id}" data-type="${q.type||''}" data-topics="${(q.topics||[]).join(',')}">
                <div class="q-stem" onclick="showQDetail(${q.id})" style="cursor:pointer;color:var(--accent)">#${q.id} ${esc(String(q.question||'').substring(0,100))}</div>
                <div style="margin-top:4px">`;
            (q.topics||[]).slice(0,3).forEach(t => { html += `<span class="tag tag-blue">${esc(t)}</span>`; });
            html += `<span class="tag tag-green">答案:${esc(String(q.answer||''))}</span>`;
            if (q.lifecycle_stage) html += `<span class="tag tag-orange">${esc(q.lifecycle_stage)}</span>`;
            html += `</div></div>`;
        }
        
        html += '</div>';
        if (totalPages > 1) {
            html += '<div class="pagination">';
            for (let i = 1; i <= Math.min(totalPages, 20); i++) {
                html += `<button class="${i===p?'active':''}" onclick="renderQPage(${i})">${i}</button>`;
            }
            if (totalPages > 20) html += `<button>...${totalPages}</button>`;
            html += '</div>';
        }
        html += '</div></div>';
        document.getElementById('tab-content').innerHTML = html;
    }
    
    window.renderQPage = renderPage;
    window.searchQuestions = function(kw) {
        const k = kw.toLowerCase();
        document.querySelectorAll('.question-row').forEach(r => {
            const text = (r.dataset.qid + ' ' + r.dataset.topics).toLowerCase();
            r.style.display = text.includes(k) ? '' : 'none';
        });
    };
    window.filterQType = function(t) {
        document.querySelectorAll('.question-row').forEach(r => {
            r.style.display = !t || r.dataset.type === t ? '' : 'none';
        });
    };
    renderPage(1);
}

function showQDetail(qid) {
    const ql = EMBED_DATA.questions_light || [];
    const q = ql.find(x => x.id == qid);
    if (!q) { showModal('错误', '未找到该题目'); return; }
    let body = `<p><strong>#{q.id}</strong> [${q.type}]</p>`;
    body += `<p>${esc(String(q.question||''))}</p>`;
    if (q.options && Object.keys(q.options).length > 0) {
        body += '<ul class="q-options">';
        Object.entries(q.options).forEach(([k,v]) => {
            const isCorrect = (q.answer||'').includes(k);
            body += `<li${isCorrect?' class="q-correct"':''}>${k}. ${esc(String(v))} ${isCorrect?'✅':''}</li>`;
        });
        body += '</ul>';
    }
    if (q.topics && q.topics.length) body += `<p><strong>🏷 主题:</strong> ${q.topics.map(t=>`<span class="tag tag-blue">${esc(t)}</span>`).join(' ')}</p>`;
    if (q.laws && q.laws.length) body += `<p><strong>⚖ 法规:</strong> ${(Array.isArray(q.laws)?q.laws.map(l=>typeof l==='string'?l:l.name):[]).join('、')}</p>`;
    if (q.subjects && q.subjects.length) body += `<p><strong>👤 主体:</strong> ${(Array.isArray(q.subjects)?q.subjects.map(s=>typeof s==='string'?s:s.name||s.主体):[]).join('、')}</p>`;
    if (q.mnemonics && q.mnemonics.length) body += `<p class="q-mnemonic"><strong>🧠 口诀:</strong> ${(Array.isArray(q.mnemonics)?q.mnemonics.map(m=>typeof m==='string'?m:m.content||''):[]).join('；')}</p>`;
    if (q.number_traps && q.number_traps.length) {
        body += '<p><strong>🔢 数字陷阱:</strong></p>';
        q.number_traps.forEach(nt => {
            body += `<div class="q-mnemonic">📐 ${esc(String(nt.value||''))}${esc(String(nt.unit||''))} - ${esc(String(nt.context||'').substring(0,80))}</div>`;
        });
    }
    if (q.concept_traps && q.concept_traps.length) {
        body += '<p><strong>⚠️ 概念陷阱:</strong></p>';
        q.concept_traps.forEach(ct => {
            body += `<div class="q-mnemonic">🔄 ${esc(ct.pair||ct.concept_a||'')} → ${esc(String(ct.distinction||ct.difference||'').substring(0,100))}</div>`;
        });
    }
    if (q.lifecycle_stage) body += `<p><strong>🔄 阶段:</strong> <span class="tag tag-orange">${esc(q.lifecycle_stage)}</span></p>`;
    showModal(`📝 题目 #${q.id}`, body);
}

// ── 10. 关系模型 ──
function renderModels() {
    const am = EMBED_DATA.all_models || [];
    const mbt = EMBED_DATA.model_by_type || {};
    let html = '<div class="tab-content active"><div class="card">';
    html += `<h2>🔗 关系模型 (${am.length}个)</h2>`;
    
    const types = [
        {key:'process_flow', name:'🔄 过程流', cls:'blue'},
        {key:'causal', name:'💥 因果关系', cls:'red'},
        {key:'compare', name:'⚖️ 对比', cls:'purple'},
        {key:'taxonomy', name:'📂 层级分类', cls:'green'},
        {key:'timeline', name:'📅 时间线', cls:'orange'},
    ];
    
    types.forEach(({key, name, cls}) => {
        const items = mbt[key] || [];
        if (items.length === 0) return;
        html += `<h3>${name} (${items.length})</h3><table>`;
        html += '<tr><th>主题</th><th>内容</th><th>题数</th></tr>';
        items.slice(0, 10).forEach(m => {
            html += `<tr class="clickable-row" onclick="showModelDetail('${esc(String(m.content||'').substring(0,80))}')">
                <td>${esc(m.topic||'')}</td><td>${esc(String(m.content||'').substring(0,120))}</td><td>${m.count||1}</td></tr>`;
        });
        html += '</table>';
    });
    
    html += '</div></div>';
    document.getElementById('tab-content').innerHTML = html;
}
function showModelDetail(content) {
    const am = EMBED_DATA.all_models || [];
    const m = am.find(x => (x.content||'').substring(0,80) === content);
    if (!m) return;
    let body = `<p><strong>类型:</strong> ${esc(m.type||'')}</p>`;
    body += `<p><strong>主题:</strong> ${esc(m.topic||'')}</p>`;
    body += `<p><strong>内容:</strong> ${esc(m.content||'')}</p>`;
    body += `<p><strong>关联题目:</strong> ${(m.qids||[]).slice(0,30).map(id => `<span class="tag tag-blue" onclick="showQDetail(${id})" style="cursor:pointer">#${id}</span>`).join(' ')}</p>`;
    showModal('🔗 关系模型详情', body);
}

// ── 11. 质量审计 ──
function renderAudit() {
    const s = EMBED_DATA.stats || {};
    const ql = EMBED_DATA.questions_light || [];
    const total = s.total || ql.length || 0;
    
    const deepCount = ql.filter(q => q.has_deep_analysis).length;
    const noTopics = ql.filter(q => !q.topics || q.topics.length === 0).length;
    const noLaws = ql.filter(q => !q.laws || q.laws.length === 0).length;
    const noSubjects = ql.filter(q => !q.subjects || q.subjects.length === 0).length;
    
    let html = '<div class="tab-content active"><div class="card">';
    html += '<h2>📈 质量审计报告</h2>';
    html += '<div class="stats-grid">';
    html += statCard(`${(deepCount/total*100).toFixed(1)}%`, '深度分析覆盖率', deepCount/total<0.5?'red':'green');
    html += statCard(`${(total-noTopics)}/${total}`, '有主题标签', noTopics>0?'orange':'green');
    html += statCard(`${(total-noLaws)}/${total}`, '有法规标注', '');
    html += statCard(`${(total-noSubjects)}/${total}`, '有主体标注', '');
    html += '</div>';
    
    html += '<h3>缺失分析</h3><table><tr><th>检查项</th><th>缺失数</th><th>状态</th></tr>';
    html += `<tr><td>深度分析</td><td>${total-deepCount}</td><td>${deepCount===total?'✅':'⚠️'}</td></tr>`;
    html += `<tr><td>主题标签</td><td>${noTopics}</td><td>${noTopics===0?'✅':'⚠️'}</td></tr>`;
    html += `<tr><td>法规标注</td><td>${noLaws}</td><td>${noLaws===0?'✅':'⚠️'}</td></tr>`;
    html += `<tr><td>主体标注</td><td>${noSubjects}</td><td>${noSubjects===0?'✅':'⚠️'}</td></tr>`;
    html += '</table></div></div>';
    document.getElementById('tab-content').innerHTML = html;
}

// ── 工具 ──
function esc(s) {
    if (!s) return '';
    return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

// ── 启动 ──
document.addEventListener('DOMContentLoaded', init);
</script>
</body>
</html>'''

CSS = '''
::root{--bg:#f0f2f5;--card:#fff;--text:#1a1a2e;--text2:#555;--accent:#1677ff;--accent2:#52c41a;--accent3:#fa8c16;--accent4:#722ed1;--red:#f5222d;--orange:#fa8c16;--green:#52c41a;--blue:#1677ff;--border:#e8e8e8;--shadow:0 2px 8px rgba(0,0,0,.08);--radius:10px;--font:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:var(--font);background:var(--bg);color:var(--text);line-height:1.6}
.container{max-width:1400px;margin:0 auto;padding:16px}
.header{background:linear-gradient(135deg,#1a1a2e 0%,#16213e 50%,#0f3460 100%);color:#fff;padding:32px 24px;border-radius:var(--radius);margin-bottom:20px}
.header h1{font-size:1.8em;margin-bottom:8px}
.header .subtitle{opacity:.8;font-size:.95em}
.header .badge-row{display:flex;gap:12px;flex-wrap:wrap;margin-top:16px}
.badge{display:inline-block;padding:4px 12px;border-radius:20px;font-size:.82em;font-weight:600}
.badge-total{background:rgba(255,255,255,.2);color:#fff}
.badge-topic{background:rgba(82,196,26,.25);color:#b7eb8f}
.badge-law{background:rgba(250,140,22,.25);color:#ffd591}
.nav{display:flex;gap:6px;flex-wrap:wrap;background:var(--card);padding:8px;border-radius:var(--radius);margin-bottom:20px;box-shadow:var(--shadow);position:sticky;top:8px;z-index:100}
.nav-btn{padding:8px 16px;border:none;background:transparent;cursor:pointer;border-radius:6px;font-size:.88em;color:var(--text2);transition:all .2s;font-family:var(--font);white-space:nowrap}
.nav-btn:hover{background:#e6f4ff;color:var(--accent)}
.nav-btn.active{background:var(--accent);color:#fff}
.card{background:var(--card);border-radius:var(--radius);padding:20px 24px;margin-bottom:16px;box-shadow:var(--shadow)}
.card h2{font-size:1.15em;margin-bottom:12px;display:flex;align-items:center;gap:8px}
.card h3{font-size:1.05em;margin:16px 0 10px;color:var(--text2)}
.stats-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin-bottom:16px}
.stat-card{background:linear-gradient(135deg,#f6f8fb,#fff);border-radius:8px;padding:16px;text-align:center;border:1px solid var(--border)}
.stat-card .value{font-size:1.8em;font-weight:700;color:var(--accent)}
.stat-card .value.red{color:var(--red)}
.stat-card .value.orange{color:var(--orange)}
.stat-card .value.green{color:var(--green)}
.stat-card .value.purple{color:var(--accent4)}
.stat-card .label{font-size:.82em;color:var(--text2);margin-top:4px}
table{width:100%;border-collapse:collapse;font-size:.88em}
th{background:#fafafa;padding:10px 12px;text-align:left;border-bottom:2px solid var(--border);font-weight:600}
td{padding:8px 12px;border-bottom:1px solid var(--border)}
tr:hover td{background:#f6f8fb}
.clickable-row{cursor:pointer}
.clickable-row:hover td{background:#f0f7ff!important}
.tag{display:inline-block;padding:2px 8px;border-radius:3px;font-size:.78em;margin:2px}
.tag-blue{background:#e6f4ff;color:var(--accent)}
.tag-green{background:#f6ffed;color:var(--green)}
.tag-orange{background:#fff7e6;color:var(--orange)}
.tag-red{background:#fff1f0;color:var(--red)}
.tag-purple{background:#f9f0ff;color:var(--accent4)}
.concept-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(400px,1fr));gap:12px}
.concept-card{border:1px solid var(--border);border-radius:8px;padding:14px;border-left:4px solid var(--accent4);background:#fafafa}
.concept-card .pair{font-weight:700;color:var(--accent4)}
.concept-card .dist{font-size:.85em;color:var(--text2);margin:4px 0}
.concept-card .qcount{font-size:.78em;color:#999}
.clickable-concept{cursor:pointer;transition:all .2s}
.clickable-concept:hover{border-color:var(--accent4);transform:translateY(-2px);box-shadow:0 4px 12px rgba(250,140,22,.1)}
.number-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}
.number-card{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:14px;text-align:center;cursor:pointer;transition:all .2s}
.number-card:hover{border-color:var(--accent);transform:translateY(-2px);box-shadow:0 4px 12px rgba(22,119,255,.1)}
.number-value{font-size:1.5em;font-weight:700;color:var(--accent)}
.number-context{font-size:.78em;color:var(--text2);margin-top:4px;max-height:36px;overflow:hidden}
.number-count{font-size:.75em;color:var(--text2);margin-top:6px}
.q-stem{font-weight:500;margin-bottom:6px;line-height:1.5}
.q-options{margin:6px 0 0 18px;color:#444}
.q-options li{margin-bottom:3px}
.q-correct{color:var(--green);font-weight:600}
.q-mnemonic{margin-top:6px;padding:6px 10px;background:#fff7e6;border-radius:6px;color:#d46b08;font-size:.85em}
.question-row{padding:10px;border-bottom:1px solid #f0f0f0;margin-bottom:2px}
.search-box{width:100%;padding:10px 16px;border:2px solid var(--border);border-radius:8px;font-size:.9em;font-family:var(--font);margin-bottom:12px;transition:border-color .2s}
.search-box:focus{outline:none;border-color:var(--accent)}
.filter-bar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;align-items:center}
.filter-bar select{padding:6px 12px;border:1px solid var(--border);border-radius:6px;font-size:.85em;background:#fff}
.pagination{display:flex;gap:8px;justify-content:center;margin-top:16px;flex-wrap:wrap}
.pagination button{padding:6px 14px;border:1px solid var(--border);background:var(--card);border-radius:6px;cursor:pointer;font-size:.85em}
.pagination button:hover{border-color:var(--accent);color:var(--accent)}
.pagination button.active{background:var(--accent);color:#fff;border-color:var(--accent)}
.modal-overlay{display:none;position:fixed;inset:0;background:rgba(0,0,0,.5);z-index:200;justify-content:center;align-items:center}
.modal-overlay.show{display:flex}
.modal{background:var(--card);border-radius:var(--radius);padding:24px;max-width:700px;max-height:80vh;overflow-y:auto;width:90%;box-shadow:0 8px 32px rgba(0,0,0,.2)}
.modal h3{margin-bottom:12px}
.modal .close{float:right;background:none;border:none;font-size:1.5em;cursor:pointer;color:var(--text2);line-height:1}
.scroll-top{position:fixed;bottom:24px;right:24px;width:40px;height:40px;border-radius:50%;background:var(--accent);color:#fff;border:none;cursor:pointer;font-size:1.2em;display:none;z-index:50;box-shadow:0 2px 8px rgba(0,0,0,.2)}
.scroll-top.show{display:flex;align-items:center;justify-content:center}
.tab-content.active{display:block}
@media(max-width:768px){.concept-grid{grid-template-columns:1fr}.stats-grid{grid-template-columns:repeat(2,1fr)}.nav{overflow-x:auto;flex-wrap:nowrap}.number-grid{grid-template-columns:repeat(auto-fill,minmax(120px,1fr))}}
'''


def generate_html(embed: Dict, output_path: str):
    """生成自包含 HTML 文件"""
    
    embed_json = json.dumps(embed, ensure_ascii=False)
    total = embed.get('stats', {}).get('total', 0)
    
    html = HTML_TEMPLATE.replace('{{CSS}}', CSS)
    html = html.replace('{{EMBED_JSON}}', embed_json)
    html = html.replace('{{total}}', str(total))
    
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    size_kb = os.path.getsize(output_path) / 1024
    print(f"\n✅ 仪表盘已生成: {output_path} ({size_kb:.0f} KB)")


def main():
    if len(sys.argv) < 2:
        print("用法: python3 build_dashboard.py <knowledge_base.json> [deep_analysis.json] [output_dir]")
        print("示例: python3 build_dashboard.py output/knowledge_base.json output/deep_analysis.json output/")
        sys.exit(1)
    
    kb_file = sys.argv[1]
    deep_file = sys.argv[2] if len(sys.argv) > 2 else None
    outdir = sys.argv[3] if len(sys.argv) > 3 else 'output'
    
    print("=" * 60)
    print("📊 构建交互式知识图谱仪表盘")
    print(f"   知识底库: {kb_file}")
    if deep_file: print(f"   深析数据: {deep_file}")
    print("=" * 60)
    
    kb, questions_light = load_data(kb_file, deep_file)
    embed = build_embed(kb, questions_light)
    
    output_path = os.path.join(outdir, '知识图谱_统一分析系统.html')
    generate_html(embed, output_path)
    
    print(f"\n📋 仪表盘特性:")
    print(f"  • 11 个交互标签页")
    print(f"  • {len(embed.get('top_topics',[]))} 个主题")
    print(f"  • {len(embed.get('concept_list',[]))} 对概念陷阱")
    print(f"  • {len(embed.get('all_models',[]))} 个关系模型")
    print(f"  • {len(embed.get('number_traps',[]))} 条数字陷阱")
    print(f"  • {len(embed.get('questions_light',[]))} 题可逐题查询")


if __name__ == '__main__':
    main()
