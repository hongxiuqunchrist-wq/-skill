---
name: build-study-knowledge-system
description: "题库知识工程系统。将题库自动转化为多形态学习材料：题目解析、知识点提取去重、关系建模(时间/因果/对比/层级)、思维导图、背诵口诀、A4一页纸、博客文章、口播脚本(短视频/课程/直播)、数据对比表、质量审计报告。适用于安全考试、资格考试、学科复习等所有题库分析场景。This skill should be used when the user provides a question bank file or needs knowledge extraction, mind maps, mnemonics, oral scripts, or study material generation."
---

# 题库知识工程系统

## 概述

从题库文件到多形态学习材料的全自动知识工程流水线。

**核心架构：AI逐题深析（每题独立分析） → 代码汇总聚合（零推测、零模糊匹配）**

```
输入题库 → [AI 逐题深度分析] → deep_analysis.json（每题完整信息）
                                    │
                ┌───────────────────┼───────────────────┐
                ▼                   ▼                   ▼
         aggregate_from    build_relations.py    build_dashboard.py
         _questions.py     (关系网络)            (交互式HTML)
         (知识点聚合)
                │                   │                   │
                ▼                   ▼                   ▼
         知识点总库/对比表      知识网络/思维导图      11标签页仪表盘
                │                   │                   │
                └───────────────────┼───────────────────┘
                                    ▼
                          generate_outputs.py
                          (多形态内容生成)
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
              背诵口诀/A4一页纸   博客/口播脚本    质量审计报告
```

**禁止**：关键字模糊匹配、正则推测、频率估算。所有统计必须从逐题分析中精确汇总。

## 工作流

### 阶段一：题目识别与标准化（AI 执行）

输入：PDF/Word/Excel/图片/文本文件

AI 逐题读取并整理为统一结构：

```json
{
  "question_id": "唯一编号",
  "source_file": "源文件",
  "question_type": "单选/多选/判断/简答",
  "stem": "题干原文",
  "options": ["A. ...", "B. ..."],
  "answer": "正确答案",
  "raw_text": "原始区域全文"
}
```

**要点**：
- 始终保留原文，后续才能核验
- 识别并清理水印、页眉页脚等干扰内容
- 对扫描版 PDF/图片需先 OCR
- 这一步只为后续深析做准备，不做知识提取

### 阶段二：每题 AI 深度分析（核心步骤，AI 执行）

**这是整个系统的核心**。AI 必须对每一道题独立执行以下分析：

对每道题输出以下结构：

```json
{
  "id": "题号",
  "type": "题目类型",
  "question": "题干原文",
  "options": { "A": "选项A", "B": "选项B", ... },
  "answer": "正确答案",
  "explanation": "解析说明",

  "topics": ["知识主题1", "知识主题2"],
  "laws": [
    {
      "name": "法规名称",
      "article": "条款",
      "summary": "法规核心内容"
    }
  ],
  "subjects": [
    {
      "name": "主体名称",
      "role": "角色/职责",
      "responsibility": "具体责任描述",
      "legal_basis": "法规依据"
    }
  ],

  "number_traps": [
    {
      "value": 30,
      "unit": "米/万元/人/天",
      "context": "具体场景描述",
      "correct_range": "正确数值范围",
      "common_mistakes": ["易混淆值1", "易混淆值2"],
      "comparison": "与其他数字的区分"
    }
  ],

  "concept_traps": [
    {
      "concept_a": "概念A",
      "concept_b": "概念B",
      "difference": "核心区别",
      "trick_pattern": "题目如何设置陷阱",
      "distinguish_rule": "区分方法"
    }
  ],

  "lifecycle_stage": "施工准备/施工过程/验收交付/事故处理/...",

  "scene_concepts": [
    {
      "scene": "具体场景",
      "rule": "场景规则",
      "exception": "例外情况"
    }
  ],

  "relationship_models": [
    {
      "type": "process_flow/causal/compare/taxonomy/timeline",
      "nodes": ["节点1", "节点2", "节点3"],
      "edges": [
        {"from": "节点1", "to": "节点2", "relation": "关系描述"}
      ],
      "description": "关系模型说明"
    }
  ],

  "mnemonics": [
    {
      "type": "acronym/rhyme/story/contrast",
      "content": "口诀内容",
      "explanation": "口诀详解",
      "keywords": ["关键词1", "关键词2"]
    }
  ],

  "exam_variations": [
    {
      "variation_type": "数值变化/场景替换/主体替换",
      "description": "可能的变体描述",
      "would_be_correct": true/false
    }
  ]
}
```

**⭐ 关键要求**：
1. **逐题分析，不能批量推测** — 每道题单独输出完整分析
2. **禁止关键字推断** — 不要用"包含某关键词就归类到某主题"的方式
3. **禁止模糊推测** — 确保每个字段都有题干/解析依据
4. **输出到 JSON 文件** — 所有题目分析结果保存为 `deep_analysis.json`

运行方式：分块执行（每块约 30-50 题），每块写入 JSON。

### 阶段三：代码汇总聚合（Python 脚本执行）

AI 深析完成后，运行以下 Python 脚本做纯数据汇总（零推测）：

```bash
python3 scripts/aggregate_from_questions.py deep_analysis.json
```

该脚本做的事情：
- 统计 topics/laws/subjects 的出现频次（精确计数）
- 汇总 number_traps/concept_traps（去重但不合并不同语义）
- 按 lifecycle_stage 分组统计
- 生成知识点总库、数据对比表
- 输出 `knowledge_base.json`

**禁止**：脚本中不能有任何关键字匹配、正则推断逻辑。只能做 JSON 字段的读取/合并/计数/分组。

### 阶段四：关系网络构建（Python 脚本执行）

```bash
python3 scripts/build_relations.py knowledge_base.json
```

从逐题分析中的 `relationship_models` 字段聚合关系网络：
- 跨题合并相同关系类型
- 构建知识图谱节点和边
- 输出 `knowledge_graph.json` 和 Mermaid 格式思维导图

### 阶段五：HTML 交互式仪表盘构建（Python 脚本执行）

```bash
python3 scripts/build_dashboard.py knowledge_base.json
```

生成一个自包含的 HTML 文件，包含以下交互标签页：

1. **📊 总览仪表盘** — 统计卡片、题型分布、主题分布
2. **📚 知识点总库** — 可搜索、可筛选的知识点列表
3. **🧩 思维导图** — Mermaid 渲染的知识结构图
4. **🔢 数字陷阱** — 数字型考点结构化展示，点击查看详情
5. **⚠️ 概念陷阱** — 易混概念对比表
6. **⚖️ 法规体系** — 法规-条款-题目关联
7. **👤 主体责任** — 角色-职责-法规映射
8. **🔄 生命周期** — 按施工阶段组织的题目分布
9. **📝 逐题查询** — 按题号/id 查询完整分析详情（弹窗展示）
10. **🔗 关系模型** — 过程流/因果/对比/分类 四类关系图
11. **📈 质量审计** — 覆盖率、未归类、冲突检测

所有数据内嵌为 `EMBED_DATA` JSON 对象，HTML 可独立运行无需服务器。

### 阶段六：多形态内容生成（Python 脚本执行）

```bash
python3 scripts/generate_outputs.py knowledge_base.json
```

从同一个知识底库生成多种输出：

#### 思维导图（Mermaid + Markdown）
三种类型：
1. **总览导图**：题库整体知识结构（3-4层）
2. **专题导图**：单主题深度展开
3. **关系导图**：跨章节联系

#### 背诵口诀
四类口诀，每条附带原文解释、来源题号、易误记提示：
1. **顺序口诀**：时间/步骤/阶段
2. **首字口诀**：并列项目
3. **对比口诀**：两者区别
4. **故事口诀**：微型叙事

#### A4 一页纸速记
固定六区域布局，四级压缩：必背 → 重点 → 补充 → 延伸

#### 博客文章
四种文章类型：系统讲解型、时间故事型、对比辨析型、题库复盘型

#### 口播脚本
四种口播类型（详情见 `assets/oral_script_template.md`）：
1. 短视频口播（30秒/60秒/3分钟）
2. 长视频/课程口播（5-10分钟）
3. 直播串词口播（30分钟）
4. 知识点口播卡片（15-30秒/个）

### 阶段七：质量审计（Python 脚本执行）

```bash
python3 scripts/validate_coverage.py deep_analysis.json
```

自动检查：
- **覆盖率**：题目覆盖率、答案覆盖率、溯源覆盖率
- **缺失字段**：是否存在 topics/laws/subjects 为空的题目
- **答案冲突**：不同题目对同一问题给出不同答案
- **数据一致**：同一数字在不同题目中是否一致
- **未归类题**：是否有无法归类的题目

## 运行模式

### 严谨模式（full，默认）
- 逐题 AI 深析
- 代码精确汇总
- 全量溯源
- 关系网络
- 质量审计
- 交互式仪表盘

### 快速模式（preview）
- 仅提取主题和高频知识点
- 基础统计
- 适合初次浏览
- 用户明确要求时使用

默认使用**严谨模式**。

## 输出物清单

| 文件 | 内容 | 生成方式 |
|------|------|---------|
| `deep_analysis.json` | 每题完整分析（中间产物） | AI 逐题分析 |
| `knowledge_base.json` | 去重汇总知识点（中间产物） | aggregate_from_questions.py |
| `knowledge_graph.json` | 关系网络数据（中间产物） | build_relations.py |
| `00-题库解析总表.md` | 一题一行，保留题干/答案/解析 | generate_outputs.py |
| `01-知识点总库.md` | 原子知识点，含分类/来源/频次 | generate_outputs.py |
| `02-知识网络与思维导图.md` | Mermaid 思维导图 | generate_outputs.py |
| `03-数据时间对比表.md` | 数字指标对比、时间轴 | generate_outputs.py |
| `04-背诵口诀.md` | 口诀卡片，含原文解释来源 | generate_outputs.py |
| `05-A4一页纸.md` | 单页速记，可打印 | generate_outputs.py |
| `06-博客文章.md` | 系统讲解或对比辨析 | generate_outputs.py |
| `07-高频考点与薄弱区.md` | 频次排行、覆盖不足 | generate_outputs.py |
| `08-口播脚本.md` | 四种类型口播逐字稿 | generate_outputs.py |
| `09-质量审计报告.md` | 覆盖率、冲突、人工复核清单 | validate_coverage.py |
| `知识图谱_统一分析系统.html` | 11标签页交互式仪表盘 | build_dashboard.py |

## 关键边界原则

1. **AI 深析与代码汇总严格分离**：AI 做语义理解和判断（阶段一、二），代码只做 JSON 字段的读取/合并/计数（阶段三-七）
2. **禁止脚本反向推测**：Python 脚本不能包含关键字匹配、正则推断、频率估算等逻辑
3. **每条知识点必须可溯源**：附带来源题号
4. **不能确定就标记**：疑似错误、矛盾列入人工复核清单，不擅自裁决
5. **不改原意**：口诀、总结中的数字和关键表述必须与原文一致
6. **先建底库再生成**：所有输出从同一知识底库生成，确保一致性
7. **所有统计都是精确值**：频次 = 逐题分析中该字段出现的精确次数，不接受"约"、"大概"

## 资源目录

### scripts/
- `aggregate_from_questions.py` — 从逐题 JSON 聚合知识点、统计频次（纯读取/合并/计数）
- `build_relations.py` — 从逐题 relationship_models 构建关系网络
- `build_dashboard.py` — 生成交互式 HTML 仪表盘
- `generate_outputs.py` — 多形态内容生成入口
- `validate_coverage.py` — 覆盖率与质量审计

### references/
- `knowledge-schema.md` — 知识点数据 schema 定义
- `relation-types.md` — 关系类型完整定义
- `extraction-rules.md` — 各类题型分析规则
- `quality-checklist.md` — 质量审计检查清单

### assets/
- `mindmap_template.md` — 思维导图模板
- `one_pager_template.html` — A4 一页纸 HTML 模板
- `blog_template.md` — 博客文章模板
- `mnemonic_template.md` — 口诀卡片模板
- `oral_script_template.md` — 口播脚本模板
- `dashboard_template.html` — 交互式仪表盘 HTML 模板
