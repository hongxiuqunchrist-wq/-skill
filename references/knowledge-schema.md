# 知识点数据结构定义

## 原子知识点记录

每条知识点为一条 JSON 记录，包含以下字段：

```json
{
  "kp_id": "KP-001",
  "standard_name": "安全生产许可证有效期3年",
  "aliases": ["安全许可证有效期3年", "安全生产许可证3年"],
  "category": "证书或许可证",
  "sub_category": "有效期",
  "type": "fact",
  "value": "3年",
  "value_type": "time_period",
  "unit": "年",
  "condition": null,
  "applicable_scope": "建筑施工企业",
  "source_questions": ["Q-023", "Q-156", "Q-892"],
  "frequency": 3,
  "confidence": "high",
  "related_concepts": ["安全生产许可证", "延期申请", "有效期届满"],
  "raw_expressions": [
    "安全生产许可证的有效期为3年",
    "安全生产许可证有效期届满需要延期"
  ],
  "notes": "",
  "tags": ["证书", "时间", "高频"]
}
```

### 字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| kp_id | string | 唯一标识，格式 KP-XXX |
| standard_name | string | 标准化名称，用于显示和去重 |
| aliases | string[] | 别名/原始表述列表 |
| category | string | 一级分类 |
| sub_category | string | 二级分类 |
| type | string | 类型：fact/concept/time/person/event/policy/data/cause/effect/易错点 |
| value | string | 核心值（数字、名称等） |
| value_type | string | 值类型：number/time_period/date/percentage/name/text |
| unit | string | 单位（年、月、日、米、万元、人等） |
| condition | string|null | 适用条件或限定 |
| applicable_scope | string | 适用范围 |
| source_questions | string[] | 来源题目ID列表 |
| frequency | int | 出现频次 |
| confidence | string | 置信度：high/medium/low |
| related_concepts | string[] | 关联知识点ID |
| raw_expressions | string[] | 原始表述列表 |
| notes | string | 备注 |
| tags | string[] | 标签 |

## 知识点分类体系

### 一级分类

| 分类 | 说明 | 示例 |
|------|------|------|
| 概念定义 | 核心概念和术语 | 安全生产、高处作业 |
| 法规制度 | 法律法规和政策 | 安全生产法、建筑法 |
| 证书许可 | 证书、许可证、资质 | 安全生产许可证 |
| 时间期限 | 时间、期限、有效期 | 3年有效期、15日内 |
| 数据指标 | 数值、百分比、距离 | 30%、5米、100人 |
| 事故等级 | 事故分类与等级 | 一般事故、重大事故 |
| 责任主体 | 责任人、责任单位 | 建设单位、施工单位 |
| 操作规范 | 操作规程和技术标准 | 安全电压、防护栏杆高度 |
| 处罚措施 | 罚款、处罚、追责 | 罚款、吊销许可证 |
| 培训教育 | 安全培训、教育 | 三级教育、学时 |
| 应急管理 | 应急预案、演练 | 应急演练频率 |
| 审批流程 | 审批、备案、申请 | 开工审批、竣工验收 |

### 知识点层级模型

```
主题（Theme）：安全生产
├── 模块（Module）：安全生产许可
│   ├── 核心概念（Concept）：安全生产许可证
│   │   ├── 事实（Fact）：有效期3年
│   │   ├── 事实（Fact）：提前3个月申请延期
│   │   └── 事实（Fact）：未取得许可证不得施工
│   ├── 核心概念（Concept）：安全生产条件
│   │   ├── 事实（Fact）：12项安全生产条件
│   │   └── ...
│   └── ...
├── 模块（Module）：安全培训
│   └── ...
└── ...
```

每层都有明确的层级路径（path），用于思维导图和知识串联。

## 知识点关联关系

见 `relation-types.md`。
