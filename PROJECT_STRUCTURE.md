# 项目结构说明

```
cms-document-agent/
├── README.md                                    # 项目概览和使用指南
├── QUICK_REFERENCE.md                          # 快速参考手册
├── PROJECT_STRUCTURE.md                        # 本文件 - 项目结构说明
│
├── cms_document_agent_prompt.md                # 🔥 核心：AI Agent System Prompt
│   ├── 1. 核心能力定义
│   ├── 2. 相关上下文
│   ├── 3. 系统信息（包含DSL格式说明）
│   ├── 4. 可用工具（10个工具定义）
│   ├── 5. 用户引用
│   ├── 6. 重要规则
│   ├── 7. 交互指南
│   └── 8. 用户输入
│
├── cms_agent_tools_implementation_spec.md      # 🔥 核心：技术实现规范
│   ├── 文档存储格式（DSL说明）
│   ├── DSL处理模块
│   │   ├── DSLParser（解析器）
│   │   ├── DSLGenerator（生成器）
│   │   └── DSLModifier（修改器）
│   ├── 10个工具接口详细规范
│   │   ├── ReplaceContent
│   │   ├── InsertContent
│   │   ├── AppendContent
│   │   ├── DeleteContent
│   │   ├── MultipleEdits
│   │   ├── CreateDocument
│   │   ├── ReadDocument
│   │   ├── SearchInDocument
│   │   ├── SearchKnowledgeBase
│   │   └── ValidateCode
│   ├── 性能优化建议
│   ├── 测试用例
│   └── 部署配置
│
└── examples/                                    # 示例代码
    └── dsl_conversion_demo.py                  # DSL转换完整示例
        ├── DSLParser实现
        ├── DSLGenerator实现
        ├── DSLModifier实现
        └── 5个演示场景
```

## 📄 文件详细说明

### 核心文档

#### 1. `cms_document_agent_prompt.md` (1055行)

**用途**：AI Agent的System Prompt，定义Agent的行为、能力和规则

**目标用户**：
- AI Agent开发者
- Prompt工程师
- 产品经理

**核心内容**：
```
1. 核心能力定义
   - 主要职责：创建、修改、审核、优化文档
   - 可执行操作：CREATE, UPDATE, DELETE等

2. 相关上下文
   - 当前文档内容
   - 相关文档和资源
   - 外部上下文（知识库、网络搜索）
   - 文档元数据

3. 系统信息
   - CMS环境（包含DSL格式说明）
   - 用户权限
   - 文档规范配置
   - 禁止项和黑名单

4. 可用工具（10个完整定义）
   4.1 文档内容操作工具
       - ReplaceContent
       - InsertContent
       - AppendContent
       - DeleteContent
       - MultipleEdits
       - CreateDocument
   4.2 文档查询工具
       - ReadDocument
       - SearchInDocument
   4.3 知识库检索工具
       - SearchKnowledgeBase
   4.4 代码验证工具
       - ValidateCode
   4.5 工具使用规范

5. 用户引用
   - 明确引用的内容
   - 隐式相关内容

6. 重要规则
   - 隐私和安全
   - 内容质量标准（准确性、完整性、可读性、一致性）
   - 工作流程规范
   - 特殊场景处理（技术名词、API文档、代码示例）
   - 多语言文档

7. 交互指南
   - 响应用户的方式
   - 使用中文交流
   - 工作思路

8. 用户输入
   - 占位符：{user_input}
```

**关键特性**：
- ✅ 明确说明DSL格式，但告知Agent无需直接操作
- ✅ 详细的工具使用示例和调用顺序
- ✅ 强调实际执行修改而非只提供建议
- ✅ 包含知识库集成要求

#### 2. `cms_agent_tools_implementation_spec.md` (约1000行)

**用途**：后端开发者的技术实现指南

**目标用户**：
- 后端开发者
- DevOps工程师
- 测试工程师

**核心内容**：
```
1. 文档存储格式
   - DSL格式详细说明
   - Zone、Ops、Attributes概念
   - 抽象层设计理念

2. DSL处理模块（约400行代码示例）
   2.1 DSLParser
       - parse_to_text(): DSL → 可读文本
       - _parse_zone(): 递归解析zone
       - find_content_location(): 查找文本位置
   
   2.2 DSLGenerator
       - text_to_dsl_ops(): 文本 → DSL ops
       - _parse_markdown(): Markdown解析
       - create_zone(): 创建zone
       - generate_zone_id(): 生成唯一ID
   
   2.3 DSLModifier
       - replace_content(): 替换DSL内容
       - insert_content(): 插入DSL内容
       - delete_content(): 删除DSL内容

3. 工具接口详细规范（每个工具包含）
   - API端点
   - 请求参数（TypeScript接口定义）
   - 响应数据格式
   - 实现要点
   - 示例代码（Python）
   - DSL处理说明

4. 通用规范
   - 请求/响应格式
   - 错误码规范
   - 安全检查

5. 性能优化
   - 缓存策略
   - 并发控制
   - 日志和监控

6. 测试用例
   - 单元测试示例
   - 集成测试方案

7. 部署配置
   - 环境变量
   - Docker配置
   - API调用示例
```

**关键特性**：
- ✅ 完整的DSL处理实现（可直接参考）
- ✅ 每个工具都有DSL处理说明
- ✅ Python代码示例（约600行）
- ✅ 实战导向的测试和部署指南

### 辅助文档

#### 3. `README.md`

**用途**：项目总览、快速开始指南

**内容要点**：
- 项目介绍和设计特点
- DSL格式概览
- 使用方式（Agent开发者和后端开发者）
- 工具列表
- 工作流程图
- 分阶段实施建议
- 示例场景（3个完整场景）

#### 4. `QUICK_REFERENCE.md`

**用途**：快速参考手册，方便日常查阅

**内容要点**：
- 核心概念速查
- Markdown ↔ DSL映射表
- 工具调用格式速查
- 常见工作流
- 实现要点摘要
- 常见陷阱和解决方案
- 测试建议
- 性能优化技巧
- 调试技巧

### 示例代码

#### 5. `examples/dsl_conversion_demo.py` (约500行)

**用途**：完整的DSL处理实现示例

**包含内容**：

```python
# 核心类实现
class DSLParser:           # ~100行
class DSLGenerator:        # ~100行  
class DSLModifier:         # ~80行

# 5个演示场景
demo_1_parse_dsl():              # DSL → 可读文本
demo_2_generate_dsl():           # Markdown → DSL
demo_3_modify_dsl():             # 修改DSL内容
demo_4_complex_dsl():            # 处理复杂结构（表格）
demo_5_real_world_example():    # 真实场景：API文档修改
```

**运行方式**：
```bash
python3 examples/dsl_conversion_demo.py
```

**输出**：完整的DSL转换演示，包括输入、输出和说明

## 📊 文件大小和行数

| 文件 | 大小 | 行数 | 主要内容 |
|------|------|------|---------|
| `cms_document_agent_prompt.md` | ~50KB | ~1055 | Agent Prompt |
| `cms_agent_tools_implementation_spec.md` | ~60KB | ~1000 | 技术规范 |
| `README.md` | ~25KB | ~450 | 项目概览 |
| `QUICK_REFERENCE.md` | ~18KB | ~450 | 快速参考 |
| `examples/dsl_conversion_demo.py` | ~20KB | ~500 | 代码示例 |
| **总计** | **~173KB** | **~3455行** | - |

## 🎯 使用场景

### 场景1：我是AI Agent开发者

**阅读顺序**：
1. `README.md` - 了解项目概况
2. `examples/dsl_conversion_demo.py` - 运行示例，理解DSL处理
3. `cms_document_agent_prompt.md` - 学习如何集成Prompt
4. `QUICK_REFERENCE.md` - 日常开发参考

**关键任务**：
- 将Prompt集成到LLM调用中
- 实现工具函数注册
- 处理工具调用的返回值
- 测试Agent行为

### 场景2：我是后端开发者

**阅读顺序**：
1. `README.md` - 项目概览
2. `cms_agent_tools_implementation_spec.md` - DSL处理模块（必读！）
3. `examples/dsl_conversion_demo.py` - 参考实现
4. `QUICK_REFERENCE.md` - 开发过程中查阅

**关键任务**：
- 实现DSLParser、DSLGenerator、DSLModifier
- 实现10个工具API端点
- 编写单元测试和集成测试
- 部署和监控

### 场景3：我是产品经理/技术写手

**阅读顺序**：
1. `README.md` - 了解系统能力
2. `cms_document_agent_prompt.md` 第1、4、6章 - 了解功能和规则
3. `README.md` 示例场景章节 - 理解实际使用

**关键关注**：
- Agent能做什么、不能做什么
- 文档质量标准
- 安全和隐私保护
- 实际使用场景

### 场景4：我想快速上手

**快速路径**：
1. 运行示例：`python3 examples/dsl_conversion_demo.py`
2. 阅读：`QUICK_REFERENCE.md`
3. 查看：`README.md` 中的"示例场景"章节
4. 根据角色深入相应的核心文档

## 🔍 查找特定信息

### 我想了解...

| 问题 | 查找位置 |
|------|---------|
| Agent的能力和限制 | `cms_document_agent_prompt.md` 第1章 |
| DSL格式是什么 | `README.md` DSL章节 或 `cms_agent_tools_implementation_spec.md` 概述 |
| 如何实现ReplaceContent | `cms_agent_tools_implementation_spec.md` 工具接口详细规范 → ReplaceContent |
| DSL解析代码示例 | `examples/dsl_conversion_demo.py` → DSLParser类 |
| Markdown如何转DSL | `QUICK_REFERENCE.md` Markdown ↔ DSL映射表 |
| 工具调用格式 | `QUICK_REFERENCE.md` 工具速查 |
| 常见问题解决 | `QUICK_REFERENCE.md` 常见陷阱章节 |
| 如何测试 | `cms_agent_tools_implementation_spec.md` 测试用例章节 |
| 部署配置 | `cms_agent_tools_implementation_spec.md` 部署配置章节 |
| 性能优化 | `QUICK_REFERENCE.md` 性能优化 或技术规范的性能章节 |

## 📝 文档维护

### 更新建议

**当添加新工具时**：
1. 在 `cms_document_agent_prompt.md` 第4章添加工具定义
2. 在 `cms_agent_tools_implementation_spec.md` 添加详细规范
3. 更新 `README.md` 工具列表
4. 在 `QUICK_REFERENCE.md` 添加速查条目
5. 考虑在 `examples/` 添加示例代码

**当修改DSL格式时**：
1. 更新 `cms_agent_tools_implementation_spec.md` DSL格式章节
2. 更新 `cms_document_agent_prompt.md` 系统信息中的DSL说明
3. 更新 `examples/dsl_conversion_demo.py` 中的示例
4. 更新 `QUICK_REFERENCE.md` 映射表

**当优化Prompt时**：
1. 修改 `cms_document_agent_prompt.md`
2. 在 `README.md` 记录主要变更
3. 更新版本号和最后更新日期

## 🤝 贡献指南

### 提交新功能

1. 修改相应的核心文档
2. 在 `examples/` 添加示例代码
3. 更新 `README.md` 和 `QUICK_REFERENCE.md`
4. 编写测试用例
5. 更新 `PROJECT_STRUCTURE.md`（本文件）

### 文档规范

- 使用Markdown格式
- 代码块指定语言（python, json, typescript等）
- 中文文档，代码和命令使用英文
- 提供完整的示例而非片段
- 包含"为什么"而不只是"怎么做"

---

**文档版本**: v1.0  
**最后更新**: 2025-11-19  
**维护者**: CMS Agent Team
