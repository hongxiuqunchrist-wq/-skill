<p align="center">
  <img src="assets/banner.png" alt="应考临时抱佛脚 Skill" width="100%">
</p>

# 🧠 应考临时抱佛脚 Skill — 题库知识工程系统

> 将题库自动转化为多形态学习材料：AI逐题深析 → 代码精确汇总 → 11种交互式输出

[English](#english) | [中文](#chinese)

---

## English

### What is this?

A **CodeBuddy Skill** that transforms any question bank into a comprehensive knowledge system. It uses AI to analyze each question individually, then code scripts aggregate the results into 11 different learning materials — all with precise, traceable data (no fuzzy matching, no guessing).

### Architecture

```
Question Bank
    │
    ▼
[AI Deep Analysis: per-question, one-by-one]
    │
    ▼
deep_analysis.json  (complete per-question structured data)
    │
    ├── aggregate_from_questions.py  →  Knowledge Base + Comparison Tables
    ├── build_relations.py           →  Knowledge Graph + Mind Maps
    ├── build_dashboard.py           →  Interactive HTML Dashboard (11 tabs)
    ├── generate_outputs.py           →  8 Markdown reports
    └── validate_coverage.py         →  Quality Audit Report
```

### Features

- **Per-question AI analysis** — No batch inference, no keyword guessing
- **Code-only aggregation** — Scripts only read/merge/count JSON fields, never pattern-match
- **100% traceable** — Every knowledge point links back to source questions
- **11 output formats**: Mind maps, mnemonics, A4 cheat sheets, blog posts, video scripts, interactive dashboard, and more
- **Quality audit** — Coverage reports, conflict detection, unclassified flagging

### Installation

This is a CodeBuddy Skill. Install via:

**Option 1: Manual install**
```bash
git clone https://github.com/YOUR_USERNAME/build-study-knowledge-system.git
cp -r build-study-knowledge-system ~/.codebuddy/skills/
```

**Option 2: Import ZIP**
Download `build-study-knowledge-system.zip` from [Releases](https://github.com/YOUR_USERNAME/build-study-knowledge-system/releases) and import via CodeBuddy's Skill manager.

### Quick Start

After installation, in CodeBuddy:

```
Analyze this question bank file
```

The skill triggers automatically and guides through the 7-stage pipeline.

### Output Preview

| Output | Format | Description |
|--------|--------|-------------|
| Knowledge Base | `.md` / `.json` | Deduplicated atomic knowledge points |
| Mind Map | Mermaid `.md` | 3-layer hierarchical knowledge structure |
| Data Comparison | `.md` table | Number/time comparisons with sources |
| Mnemonics | `.md` cards | Acronyms, rhymes, stories, contrast pairs |
| A4 Cheat Sheet | `.md` | Printable single-page review |
| Blog Post | `.md` | 4 article types (tutorial, timeline, compare, review) |
| Oral Scripts | `.md` | Short video, course, livestream scripts |
| Dashboard | `.html` | 11-tab interactive web app (no server needed) |
| Quality Audit | `.md` | Coverage, conflicts, human review checklist |

### Supported Question Types

- Multiple choice (single/multi answer)
- True/False
- Short answer
- Any exam/certification/education domain

### Requirements

- CodeBuddy IDE (for AI analysis phase)
- Python 3.8+ (for aggregation scripts)
- No additional Python packages required (stdlib only)

---

## 中文

### 这是什么？

一个 **CodeBuddy Skill**，将任意题库自动转化为完整的知识工程体系。核心原理：**AI 逐题深度分析 → 代码精确汇总**，零推测、零模糊匹配，所有数据可溯源。

### 架构

```
输入题库 → [AI 逐题深度分析] → deep_analysis.json（每题完整结构化数据）
                                    │
                ┌───────────────────┼───────────────────┐
                ▼                   ▼                   ▼
         aggregate_from    build_relations.py    build_dashboard.py
         _questions.py     (关系网络)             (交互式HTML)
         (知识点聚合)
                │                   │                   │
                ▼                   ▼                   ▼
         知识点总库/对比表      知识网络/思维导图      11标签页仪表盘
                │                   │                   │
                └───────────────────┼───────────────────┘
                                    ▼
                          generate_outputs.py
                          (多形态内容生成)
```

### 功能特性

- 🔍 **逐题AI深析** — 每题独立分析，不批量推测
- 📊 **代码纯汇总** — Python脚本只做JSON字段的读取/合并/计数，不做关键字匹配
- 🔗 **全量溯源** — 每条知识点附带来源题号
- 📚 **11种输出** — 思维导图、背诵口诀、A4一页纸、博客文章、口播脚本、交互式仪表盘等
- ✅ **质量审计** — 覆盖率报告、冲突检测、未归类标记

### 安装方式

**方式一：克隆安装**
```bash
git clone https://github.com/YOUR_USERNAME/build-study-knowledge-system.git
cp -r build-study-knowledge-system ~/.codebuddy/skills/
```

**方式二：ZIP导入**
从 [Releases](https://github.com/YOUR_USERNAME/build-study-knowledge-system/releases) 下载 `build-study-knowledge-system.zip`，通过 CodeBuddy Skill 管理器导入。

### 快速开始

安装后，在 CodeBuddy 中输入：

```
分析这个题库文件
```

Skill 会自动触发，引导完成 7 个阶段的完整流水线。

### 输出物清单

| 文件 | 格式 | 说明 |
|------|------|------|
| 题库解析总表 | `.md` | 一题一行，含题干/答案/解析 |
| 知识点总库 | `.md` / `.json` | 去重原子知识点，含分类和来源 |
| 思维导图 | Mermaid `.md` | 3-4层知识结构图 |
| 数据对比表 | `.md` 表格 | 数字/时间对比，含溯源 |
| 背诵口诀 | `.md` 卡片 | 首字/对比/故事/顺序口诀 |
| A4一页纸 | `.md` | 单页速记，可打印 |
| 博客文章 | `.md` | 4种文章类型 |
| 口播脚本 | `.md` | 短视频/课程/直播逐字稿 |
| 交互式仪表盘 | `.html` | 11标签页，无需服务器 |
| 质量审计报告 | `.md` | 覆盖率、冲突、人工复核清单 |

### 适用场景

- 安全生产考试（B证/C证）
- 职业资格考试
- 学科复习备考
- 任何需要题库 → 知识体系转化的场景

### 环境要求

- CodeBuddy IDE（AI 分析阶段）
- Python 3.8+（聚合脚本阶段）
- 无需额外 Python 包（仅用标准库）

---

## 项目结构

```
.
├── SKILL.md                          # Skill 定义文件（核心）
├── scripts/
│   ├── parse_questions.py            # 题目标准化
│   ├── aggregate_from_questions.py   # 知识点聚合（纯数据操作）
│   ├── build_relations.py            # 关系网络构建
│   ├── build_dashboard.py            # HTML 交互式仪表盘
│   ├── generate_outputs.py           # 多形态内容生成
│   └── validate_coverage.py          # 质量审计
├── references/
│   ├── knowledge-schema.md           # 知识点数据 Schema
│   ├── relation-types.md             # 关系类型定义
│   ├── extraction-rules.md           # 提取规则
│   └── quality-checklist.md          # 质量检查清单
├── assets/
│   ├── mindmap_template.md           # 思维导图模板
│   ├── one_pager_template.html       # A4一页纸模板
│   ├── blog_template.md              # 博客模板
│   ├── mnemonic_template.md          # 口诀模板
│   └── oral_script_template.md       # 口播脚本模板
├── README.md
└── LICENSE
```

## License

MIT License — see [LICENSE](./LICENSE) for details.
