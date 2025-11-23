# CMS文档写作AI Agent - 快速参考

本文档提供关键概念和常用操作的快速参考。

## 📚 核心概念

### 1. DSL文档格式

CMS使用Zone-Ops结构存储文档：

```json
{
  "zoneId": {
    "ops": [
      {"insert": "文本", "attributes": {"bold": true}}
    ],
    "zoneId": "唯一ID",
    "zoneType": "Z|R|C"
  }
}
```

**关键元素**：
- **Zone**：文档的基本单元，可嵌套
- **Ops**：插入操作数组
- **Attributes**：样式和元数据
- **ZoneType**：Z（内容）/ R（表格行）/ C（表格列）

### 2. 抽象层设计

```
Agent层（可读文本）
         ↕ DSL Parser/Generator
后端层（DSL JSON）
```

**原则**：
- Agent处理Markdown风格的可读文本
- 后端负责DSL转换
- Agent无需了解DSL内部结构

### 3. Markdown ↔ DSL 映射

| Markdown | DSL Attributes |
|----------|----------------|
| `**text**` | `{"bold": true}` |
| `*text*` | `{"italic": true}` |
| `` `code` `` | `{"code": true}` |
| `- item` | `{"lmkr": "1"}` |
| `[表格]` | `{"aceTable": "..."}` |

## 🛠️ 工具速查

### ReplaceContent - 替换内容
```json
{
  "document_id": "doc_123",
  "old_content": "原内容",
  "new_content": "新内容",
  "description": "修改说明"
}
```

### InsertContent - 插入内容
```json
{
  "document_id": "doc_123",
  "position": {
    "type": "after",
    "anchor": "## 快速开始"
  },
  "content": "新增内容",
  "description": "插入说明"
}
```

### AppendContent - 追加内容
```json
{
  "document_id": "doc_123",
  "content": "追加的内容",
  "section": "常见问题",
  "description": "追加说明"
}
```

### MultipleEdits - 批量编辑
```json
{
  "document_id": "doc_123",
  "edits": [
    {"operation": "replace", "parameters": {...}},
    {"operation": "insert", "parameters": {...}}
  ],
  "atomic": true
}
```

### SearchKnowledgeBase - 知识库搜索
```json
{
  "query": "TCC动态配置使用方法",
  "filters": {"type": "best_practice"},
  "max_results": 5
}
```

## 🔄 常见工作流

### 工作流1：修改现有内容

```
1. ReadDocument(document_id)
   ↓ 返回可读文本
2. 确认修改位置
   ↓
3. ReplaceContent(old_content, new_content)
   ↓ 后端执行DSL修改
4. 返回成功结果
```

### 工作流2：添加新章节

```
1. ReadDocument(document_id)
   ↓
2. SearchKnowledgeBase(query="相关技术")
   ↓ 获取技术信息
3. 生成内容（Markdown格式）
   ↓
4. InsertContent(position, content)
   ↓ 后端转换为DSL并插入
5. ValidateCode（如包含代码）
   ↓
6. 返回结果
```

### 工作流3：批量更新

```
1. SearchInDocument(query="需要更新的术语")
   ↓ 找到所有位置
2. MultipleEdits([
     {operation: "replace", ...},
     {operation: "replace", ...}
   ])
   ↓ 原子性批量修改
3. 返回结果
```

## 💡 实现要点

### DSL Parser实现

```python
class DSLParser:
    def parse_to_text(self, dsl_doc):
        # 遍历zones，提取文本
        # 应用attributes转换为Markdown
        # 处理嵌套zone
        return readable_text
    
    def find_content_location(self, dsl_doc, text):
        # 在DSL中查找文本位置
        # 返回 {zone_id, op_index}
        return location
```

### DSL Generator实现

```python
class DSLGenerator:
    def text_to_dsl_ops(self, text):
        # 解析Markdown标记
        # 转换为ops数组
        return ops
    
    def _parse_markdown(self, text):
        # 处理 **bold**, *italic*, `code`
        # 生成对应的attributes
        return ops
```

### DSL Modifier实现

```python
class DSLModifier:
    def replace_content(self, dsl_doc, old, new):
        # 1. 找到old的位置
        location = self.parser.find_content_location(dsl_doc, old)
        # 2. 生成new的ops
        new_ops = self.generator.text_to_dsl_ops(new)
        # 3. 替换ops
        zone["ops"][location["op_index"]] = new_ops
        return dsl_doc
```

## ⚠️ 常见陷阱

### 1. 内容匹配失败

**问题**：`old_content` 在DSL中找不到

**原因**：
- 可读文本与DSL解析结果不完全匹配
- 格式标记被转换（如 `**text**` → text）

**解决**：
- 在可读文本上进行匹配
- 提供足够的上下文确保唯一匹配
- 使用fuzzy模式容忍空白差异

### 2. DSL结构破坏

**问题**：修改后DSL结构无效

**原因**：
- 删除了关键的zone引用
- 破坏了表格的行列结构

**解决**：
- 在修改前验证DSL结构
- 修改后运行结构验证器
- 对复杂结构（表格）只修改文本内容

### 3. 格式丢失

**问题**：原有的格式在修改后丢失

**原因**：
- 只传递了纯文本，未保留attributes

**解决**：
- 使用Markdown标记传递格式
- 在生成ops时保留原有attributes
- 提供 `preserve_formatting=True` 选项

## 🧪 测试建议

### 单元测试

```python
def test_dsl_parser():
    dsl = {"0": {"ops": [{"insert": "test", "attributes": {"bold": True}}]}}
    parser = DSLParser()
    text = parser.parse_to_text(dsl)
    assert text == "**test**"

def test_dsl_generator():
    generator = DSLGenerator()
    ops = generator.text_to_dsl_ops("**test**")
    assert ops[0]["attributes"]["bold"] == True

def test_replace_content():
    modifier = DSLModifier(parser, generator)
    doc = {...}
    result = modifier.replace_content(doc, "old", "new")
    assert "new" in parser.parse_to_text(result)
```

### 集成测试

```python
def test_full_workflow():
    # 1. 创建文档
    doc = create_document("Test Doc")
    
    # 2. 读取文档
    text = read_document(doc.id)
    
    # 3. 修改内容
    replace_content(doc.id, "old", "new")
    
    # 4. 验证修改
    updated_text = read_document(doc.id)
    assert "new" in updated_text
```

## 📊 性能优化

### 缓存策略

```python
# 缓存DSL解析结果
@lru_cache(maxsize=100)
def parse_document(document_id):
    return DSLParser().parse_to_text(get_dsl_doc(document_id))

# 缓存知识库查询
@cache_ttl(seconds=3600)
def search_knowledge_base(query):
    return kb_api.search(query)
```

### 批量操作优化

```python
# 使用MultipleEdits而非多次单独调用
# Bad
replace_content(doc_id, "term1", "new1")
replace_content(doc_id, "term2", "new2")
replace_content(doc_id, "term3", "new3")

# Good
multiple_edits(doc_id, [
    {"operation": "replace", "parameters": {"old_content": "term1", "new_content": "new1"}},
    {"operation": "replace", "parameters": {"old_content": "term2", "new_content": "new2"}},
    {"operation": "replace", "parameters": {"old_content": "term3", "new_content": "new3"}}
], atomic=True)
```

## 🔒 安全检查清单

- [ ] 输入验证：检查document_id有效性
- [ ] 权限验证：用户是否有编辑权限
- [ ] 内容过滤：检测敏感信息（密钥、密码）
- [ ] DSL验证：修改后验证DSL结构完整性
- [ ] 并发控制：使用乐观锁/悲观锁
- [ ] 审计日志：记录所有修改操作
- [ ] 事务回滚：失败时恢复原状态

## 📞 调试技巧

### 1. 启用详细日志

```python
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger("cms_agent")

logger.debug(f"DSL before: {json.dumps(dsl_doc)}")
logger.debug(f"Readable text: {readable_text}")
logger.debug(f"Match location: {location}")
```

### 2. DSL Diff工具

```python
def dsl_diff(old_dsl, new_dsl):
    """显示DSL修改的差异"""
    import difflib
    old_str = json.dumps(old_dsl, indent=2, ensure_ascii=False)
    new_str = json.dumps(new_dsl, indent=2, ensure_ascii=False)
    
    diff = difflib.unified_diff(
        old_str.splitlines(),
        new_str.splitlines(),
        lineterm=''
    )
    return '\n'.join(diff)
```

### 3. 可视化DSL结构

```python
def visualize_dsl(dsl_doc):
    """以树状结构展示DSL"""
    def print_zone(zone_id, level=0):
        zone = dsl_doc[zone_id]
        indent = "  " * level
        print(f"{indent}Zone: {zone_id} ({zone['zoneType']})")
        
        for op in zone["ops"]:
            if isinstance(op.get("insert"), str):
                text = op["insert"].replace("\n", "\\n")
                attrs = op.get("attributes", {})
                print(f"{indent}  - '{text}' {attrs}")
            
            # 递归显示子zone
            if "zoneId" in op.get("attributes", {}):
                child_id = op["attributes"]["zoneId"]
                print_zone(child_id, level + 1)
    
    print_zone("0")
```

## 🎓 学习资源

### 推荐阅读顺序

1. **入门**：
   - `README.md` - 项目概览
   - `examples/dsl_conversion_demo.py` - 运行示例

2. **深入理解**：
   - `cms_document_agent_prompt.md` - Agent Prompt设计
   - `cms_agent_tools_implementation_spec.md` - 技术规范

3. **实践开发**：
   - DSL处理模块章节 - 实现核心逻辑
   - 工具接口规范 - 实现API端点
   - 测试用例 - 验证实现

### 运行示例

```bash
# 运行DSL转换演示
python3 examples/dsl_conversion_demo.py

# 查看可读文本转换效果
python3 examples/dsl_conversion_demo.py | grep "转换后"

# 测试特定功能
python3 -c "from examples.dsl_conversion_demo import *; demo_3_modify_dsl()"
```

## 🤝 贡献指南

### 报告问题

- 提供DSL输入示例
- 说明期望的输出
- 附上错误信息和日志

### 提交改进

1. Fork仓库
2. 创建功能分支
3. 添加测试用例
4. 更新文档
5. 提交Pull Request

---

**快速查找**：
- Prompt设计 → `cms_document_agent_prompt.md`
- API规范 → `cms_agent_tools_implementation_spec.md`
- 代码示例 → `examples/dsl_conversion_demo.py`
- 完整说明 → `README.md`

**最后更新**: 2025-11-19
