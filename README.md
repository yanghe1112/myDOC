# CMS技术文档写作AI Agent - Prompt设计

本仓库包含为CMS内容管理系统设计的AI Agent完整Prompt和工具实现规范。该Agent专门用于技术文档的创建、修改和优化，支持CMS特有的DSL文档格式。

## 📁 文件说明

### 1. `cms_document_agent_prompt.md`
**CMS技术文档写作AI Agent的完整System Prompt**

这是部署到CMS系统中的AI Agent的核心指令集，包含：

- **核心能力定义**：文档创建、修改、审核、优化等
- **上下文结构**：当前文档、相关资源、外部上下文、文档元数据
- **系统信息**：CMS环境、用户权限、文档规范、安全限制
- **可用工具**：10个完整定义的工具函数（替换、插入、删除、搜索等）
- **重要规则**：隐私安全、内容质量标准、工作流程、特殊场景处理
- **交互指南**：响应方式、中文交流、工作思路

### 2. `cms_agent_tools_implementation_spec.md`
**工具接口技术实现规范**

为开发团队提供的完整技术文档，包含：

- **DSL格式说明**：CMS特有的Zone-Ops结构文档格式
- **DSL处理模块**：Parser、Generator、Modifier的完整实现
- **API接口规范**：10个工具的详细接口定义
- **请求/响应格式**：TypeScript接口定义和JSON示例
- **实现要点**：每个工具的关键实现逻辑和注意事项
- **错误处理**：统一的错误码和异常处理机制
- **性能优化**：缓存策略、并发控制、监控建议
- **测试用例**：单元测试示例代码
- **部署配置**：环境变量、Docker配置、API调用示例

## 🎯 设计特点

### 1. 参考IDE Agent结构
Prompt结构参考了成熟的IDE Agent设计，包括：
- 分层的上下文管理（当前文档、相关资源、外部上下文）
- 明确的系统信息和权限管理
- 用户引用和意图识别
- 重要规则和安全限制

### 2. 针对技术文档写作优化
- **知识库集成**：强制查询内部知识库（CodaWiki）验证技术细节
- **代码示例规范**：要求完整可运行的代码，包含错误处理
- **API文档标准**：定义了完整的API文档必需元素
- **敏感信息检测**：自动检查并警告密钥、密码等敏感信息

### 3. 支持DSL文档格式
- **原生DSL支持**：CMS使用基于Zone-Ops的结构化DSL格式存储文档
- **抽象层设计**：Agent看到可读文本，后端处理DSL转换
- **格式保留**：Markdown风格的格式标记自动转换为DSL attributes
- **结构完整性**：保持表格、折叠块等复杂结构的完整性

### 4. 工具驱动的实时编辑
设计了10个工具，使Agent能够：
- ✅ **实时修改**：直接调用工具修改文档，而非只提供建议
- ✅ **精确定位**：支持多种定位方式（行号、章节、内容匹配）
- ✅ **批量操作**：原子性的批量编辑，支持事务回滚
- ✅ **知识验证**：集成知识库搜索，确保技术准确性
- ✅ **代码验证**：语法检查和风格校验

## 📋 DSL文档格式

CMS使用结构化的DSL格式存储文档，而非传统的Markdown或HTML：

```json
{
  "0": {
    "ops": [
      {"insert": "标题文本\n"},
      {"insert": "加粗内容", "attributes": {"bold": true}},
      {"insert": "\n"},
      {"insert": " ", "attributes": {
        "zoneId": "childZone",
        "collapse-types": "section"
      }}
    ],
    "zoneId": "0",
    "zoneType": "Z"
  },
  "childZone": {
    "ops": [
      {"insert": "子章节内容\n"}
    ],
    "zoneId": "childZone",
    "zoneType": "Z"
  }
}
```

**关键概念**：
- **Zone（区域）**：文档的基本组织单元，支持嵌套
- **Ops（操作）**：描述内容的插入操作数组
- **Attributes（属性）**：文本样式、结构元数据等
- **ZoneType**：Z（普通内容）、R（表格行）、C（表格列）

**抽象层设计**：
- Agent处理的是可读文本（类似Markdown）
- 后端自动完成DSL与文本的相互转换
- 保持DSL结构的完整性和一致性

## 🚀 使用方式

### 作为AI Agent开发者

1. **集成Prompt**：
```python
# 加载System Prompt
with open('cms_document_agent_prompt.md', 'r') as f:
    system_prompt = f.read()

# 替换占位符
system_prompt = system_prompt.replace(
    '{current_document}', readable_document_text
).replace(
    '{user_input}', user_request
).replace(
    '{cms_environment}', json.dumps(cms_config)
)

# 调用LLM
response = llm.complete(
    system=system_prompt,
    messages=[{"role": "user", "content": user_request}],
    tools=agent_tools  # 注册工具函数
)
```

2. **实现工具接口**：
```python
from cms_agent_tools import DSLParser, DSLGenerator, DSLModifier

# 初始化DSL处理模块
parser = DSLParser()
generator = DSLGenerator()
modifier = DSLModifier(parser, generator)

# 实现ReplaceContent工具
@tool
def replace_content(document_id: str, old_content: str, new_content: str):
    doc = get_document(document_id)
    dsl_doc = json.loads(doc.dsl_content)
    
    # 使用DSL Modifier处理
    modified_dsl = modifier.replace_content(dsl_doc, old_content, new_content)
    
    # 保存
    doc.dsl_content = json.dumps(modified_dsl)
    doc.save()
    
    return {"success": True}
```

### 作为后端开发者

1. **实现DSL处理模块**：
   参考 `cms_agent_tools_implementation_spec.md` 中的 DSL 处理模块章节，实现：
   - `DSLParser`：将DSL转换为可读文本
   - `DSLGenerator`：将文本转换为DSL ops
   - `DSLModifier`：在DSL结构上执行修改

2. **实现API端点**：
   实现10个工具接口，每个都支持DSL格式处理

3. **部署和测试**：
   - 使用Docker部署服务
   - 运行单元测试验证DSL转换正确性
   - 监控API性能和错误率

## 📊 工具列表

| 工具名称 | 功能 | DSL支持 | 使用场景 |
|---------|------|---------|---------|
| ReplaceContent | 精确替换内容 | ✅ | 修正错误、更新过时信息 |
| InsertContent | 指定位置插入 | ✅ | 添加章节、插入补充说明 |
| AppendContent | 末尾追加内容 | ✅ | 添加FAQ、更新日志 |
| DeleteContent | 删除指定内容 | ✅ | 清理过时信息 |
| MultipleEdits | 批量编辑（原子性） | ✅ | 统一修改多处、重构章节 |
| CreateDocument | 创建新文档 | ✅ | 生成新的技术文档 |
| ReadDocument | 读取文档 | ✅ | 查看当前内容、确认修改 |
| SearchInDocument | 文档内搜索 | ✅ | 定位需要修改的位置 |
| SearchKnowledgeBase | 知识库检索 | N/A | 查询技术定义、API示例 |
| ValidateCode | 代码验证 | N/A | 检查语法、风格校验 |

## 🔧 工作流程

```
用户请求："请在API参考文档中添加认证说明"
    ↓
Agent理解意图：需要插入新内容
    ↓
SearchKnowledgeBase：查询"API认证最佳实践"
    ↓
ReadDocument：读取当前文档（后端将DSL转为可读文本）
    ↓
Agent生成内容（Markdown格式）：
    "### 认证说明
    所有API请求需要在HTTP请求头中包含认证令牌：
    ```http
    Authorization: Bearer YOUR_ACCESS_TOKEN
    ```"
    ↓
InsertContent：调用工具插入内容
    ↓
后端处理：
    1. 将Markdown转换为DSL ops
    2. 在DSL结构中插入新ops
    3. 保存修改后的DSL文档
    ↓
向用户报告："已添加认证说明章节"
```

## 🛡️ 安全特性

- **敏感信息检测**：自动检测API密钥、密码、内网IP等
- **权限验证**：基于用户角色的操作权限控制
- **原子性事务**：批量操作支持失败回滚
- **审计日志**：记录所有修改历史（包括DSL diff）
- **Prompt保护**：禁止泄露System Prompt内容
- **DSL完整性校验**：修改后验证DSL结构的有效性

## 📈 质量标准

Agent遵循严格的文档质量标准：

1. **准确性**：技术细节必须可追溯，不确定信息明确标注
2. **完整性**：包含概述、前置要求、详细说明、代码示例、故障排查
3. **可读性**：清晰简洁的语言、合理的结构层级、高质量示例
4. **一致性**：统一的术语、格式、代码风格

## 🌐 多语言支持

- 默认使用中文与用户交流
- 技术术语保留英文，提供中文解释
- 代码和命令使用英文
- 支持文档的多语言翻译（DSL格式保持不变）

## 📦 分阶段实施建议

### Phase 1: DSL基础支持（2-3周）
- [ ] 实现DSLParser（DSL转可读文本）
- [ ] 实现DSLGenerator（文本转DSL ops）
- [ ] 实现基础工具：ReadDocument, ReplaceContent
- [ ] 单元测试：验证DSL转换正确性

### Phase 2: 编辑功能（2-3周）
- [ ] 实现DSLModifier（DSL结构修改）
- [ ] 完成InsertContent, AppendContent, DeleteContent
- [ ] 实现CreateDocument（生成DSL格式文档）
- [ ] 集成测试：完整的文档修改流程

### Phase 3: 高级功能（2-3周）
- [ ] 实现MultipleEdits（批量原子操作）
- [ ] 实现SearchInDocument（DSL结构搜索）
- [ ] 知识库集成：SearchKnowledgeBase
- [ ] 代码验证：ValidateCode

### Phase 4: 生产就绪（1-2周）
- [ ] 性能优化：DSL解析缓存
- [ ] 监控和日志：DSL diff追踪
- [ ] 安全加固：DSL结构验证
- [ ] 用户反馈收集和Prompt优化

## 🎓 示例场景

### 场景1：修改API端点URL

**用户请求**：
```
请将文档中所有的API端点从 /api/v1/users 更新为 /api/v2/users
```

**Agent执行**：
1. `ReadDocument` - 读取文档（后端返回可读文本）
2. `SearchInDocument` - 查找所有 `/api/v1/users`
3. `MultipleEdits` - 批量替换所有匹配项
4. 后端自动处理DSL转换和修改

### 场景2：添加代码示例

**用户请求**：
```
在"快速开始"章节添加Python代码示例
```

**Agent执行**：
1. `SearchKnowledgeBase` - 查询相关API用法
2. `ReadDocument` - 确认"快速开始"章节位置
3. `ValidateCode` - 验证生成的Python代码
4. `InsertContent` - 插入代码示例
   - Agent提供：````python\nimport sdk\nclient = sdk.Client()\n````
   - 后端转换为DSL：`{"insert": "import sdk\n", "attributes": {"code": true}}`

### 场景3：创建新文档

**用户请求**：
```
创建一个新的API认证文档
```

**Agent执行**：
1. `SearchKnowledgeBase` - 查询认证机制
2. 生成完整的文档内容（Markdown格式）
3. `CreateDocument` - 创建文档
   - 后端将Markdown转换为完整的DSL结构
   - 包括嵌套的zones、表格等复杂结构

## 🤝 贡献

欢迎提出改进建议！可以通过以下方式贡献：

1. **Prompt优化**：基于实际使用反馈优化Prompt
2. **DSL处理增强**：改进DSL解析和生成算法
3. **工具功能扩展**：提议新的工具功能
4. **实现分享**：分享你的实现代码和最佳实践
5. **测试用例**：补充更多的DSL转换测试场景

## 📚 相关资源

- **DSL格式规范**：请联系CMS团队获取完整的DSL格式文档
- **知识库API**：CodaWiki API文档
- **测试数据**：`/tests/fixtures/` 目录包含DSL示例文档

## 🆘 常见问题

### Q: Agent是否需要了解DSL格式？
**A**: 不需要。Agent只处理可读的Markdown风格文本，后端负责DSL转换。

### Q: 如何处理表格等复杂结构？
**A**: DSL支持表格（aceTable）、折叠块等复杂元素。后端在转换时会将这些元素表示为 `[表格]` 等占位符，Agent可以引用或修改周围的文本。

### Q: Markdown格式如何转换为DSL？
**A**: DSLGenerator会将Markdown标记转换为DSL attributes：
- `**text**` → `{"insert": "text", "attributes": {"bold": true}}`
- `*text*` → `{"insert": "text", "attributes": {"italic": true}}`
- `` `code` `` → `{"insert": "code", "attributes": {"code": true}}`

### Q: 如何确保DSL转换的准确性？
**A**: 
1. 使用详尽的单元测试覆盖各种DSL结构
2. 实现DSL结构验证器
3. 记录转换前后的diff用于调试
4. 提供DSL可视化工具辅助开发

## 📄 许可证

MIT License

---

## 快速开始

```bash
# 1. 克隆仓库
git clone <repository-url>
cd cms-document-agent

# 2. 查看Prompt设计
cat cms_document_agent_prompt.md

# 3. 查看技术规范（重点关注DSL处理模块）
cat cms_agent_tools_implementation_spec.md

# 4. 运行DSL转换示例
python examples/dsl_conversion_demo.py

# 5. 开始实现你的Agent！
```

## 联系方式

如有问题或建议，请提交Issue或Pull Request。

---

**最后更新**: 2025-11-19  
**版本**: v1.0  
**支持的DSL格式**: Zone-Ops based JSON structure
