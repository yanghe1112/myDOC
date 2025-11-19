# CMS文档写作AI Agent - 工具实现技术规范

本文档为开发团队提供AI Agent工具接口的技术实现规范。

---

## 概述

CMS文档写作AI Agent需要与后端系统集成以下工具接口，使Agent能够实时读取和修改文档内容。所有工具遵循统一的调用和响应格式。

## 通用规范

### 1. 请求格式

所有工具调用采用JSON格式：

```json
{
  "tool_name": "ReplaceContent",
  "parameters": {
    "document_id": "doc_12345",
    "...": "其他参数"
  },
  "metadata": {
    "request_id": "uuid",
    "timestamp": "2025-11-19T10:00:00Z",
    "user_id": "user_123"
  }
}
```

### 2. 响应格式

统一的响应结构：

```json
{
  "success": true/false,
  "message": "操作结果描述",
  "data": {
    "...": "具体的返回数据"
  },
  "error": {
    "code": "错误码",
    "message": "错误详情",
    "details": "调试信息"
  },
  "metadata": {
    "execution_time_ms": 123,
    "request_id": "uuid"
  }
}
```

### 3. 错误码规范

| 错误码 | 说明 | HTTP状态码 |
|--------|------|-----------|
| `DOCUMENT_NOT_FOUND` | 文档不存在 | 404 |
| `CONTENT_NOT_MATCHED` | 内容匹配失败 | 400 |
| `PERMISSION_DENIED` | 权限不足 | 403 |
| `VALIDATION_ERROR` | 参数验证失败 | 400 |
| `DOCUMENT_LOCKED` | 文档被锁定 | 423 |
| `CONFLICT` | 内容冲突（并发修改） | 409 |
| `INTERNAL_ERROR` | 服务器内部错误 | 500 |

---

## 工具接口详细规范

### 1. ReplaceContent - 替换内容

**端点**: `POST /api/v1/agent/tools/replace-content`

**请求参数**:
```typescript
interface ReplaceContentRequest {
  document_id: string;          // 必需，文档ID
  old_content: string;          // 必需，要替换的原内容（完全匹配）
  new_content: string;          // 必需，新内容
  match_mode?: 'exact' | 'fuzzy';  // 可选，默认exact
  description?: string;         // 可选，修改说明
}
```

**响应数据**:
```typescript
interface ReplaceContentResponse {
  success: boolean;
  message: string;
  data: {
    changes: {
      location: string;        // 例如："第45行" 或 "## API参考章节"
      old_length: number;      // 原内容字符数
      new_length: number;      // 新内容字符数
      line_start: number;      // 起始行号
      line_end: number;        // 结束行号
    };
    document_version: string;  // 修改后的文档版本号
  };
}
```

**实现要点**:
- 使用精确字符串匹配（包括空格、换行、缩进）
- 如果 `match_mode=fuzzy`，可以忽略多余的空白字符
- 匹配到多处时，只替换第一处，并在响应中警告
- 支持事务性操作，失败时回滚
- 记录修改历史以供审计

**示例实现逻辑**:
```python
def replace_content(document_id, old_content, new_content, match_mode='exact'):
    # 1. 获取文档并加锁
    doc = get_document_with_lock(document_id)
    
    # 2. 查找匹配位置
    if match_mode == 'exact':
        index = doc.content.find(old_content)
    else:
        index = fuzzy_find(doc.content, old_content)
    
    # 3. 验证匹配结果
    if index == -1:
        raise ContentNotMatchedError("未找到匹配的内容")
    
    # 4. 检查是否有多处匹配
    if doc.content.count(old_content) > 1:
        log_warning("发现多处匹配，仅替换第一处")
    
    # 5. 执行替换
    new_doc_content = doc.content[:index] + new_content + doc.content[index+len(old_content):]
    
    # 6. 保存并返回
    doc.content = new_doc_content
    doc.version += 1
    doc.save()
    
    return {
        "changes": calculate_changes(index, old_content, new_content),
        "document_version": doc.version
    }
```

---

### 2. InsertContent - 插入内容

**端点**: `POST /api/v1/agent/tools/insert-content`

**请求参数**:
```typescript
interface InsertContentRequest {
  document_id: string;
  position: {
    type: 'before' | 'after' | 'start' | 'end' | 'line_number' | 'section';
    anchor?: string;     // type为before/after/section时必需
    line?: number;       // type为line_number时必需
  };
  content: string;
  description?: string;
}
```

**响应数据**:
```typescript
interface InsertContentResponse {
  success: boolean;
  message: string;
  data: {
    inserted_at: {
      line: number;
      column: number;
      section?: string;
    };
    document_version: string;
  };
}
```

**实现要点**:
- 根据 `position.type` 确定插入位置：
  - `before/after`: 查找 `anchor` 内容，在其前/后插入
  - `start/end`: 文档开头/末尾
  - `line_number`: 指定行号
  - `section`: 查找Markdown标题，在该section末尾插入
- 保持文档格式和缩进一致性
- 支持Markdown语法解析以准确定位section

---

### 3. AppendContent - 追加内容

**端点**: `POST /api/v1/agent/tools/append-content`

**请求参数**:
```typescript
interface AppendContentRequest {
  document_id: string;
  content: string;
  section?: string;      // 可选，指定章节标题
  description?: string;
}
```

**实现要点**:
- 如果指定 `section`，追加到该章节末尾（下一个同级或更高级标题之前）
- 如果未指定，追加到文档最末尾
- 自动处理换行符，确保内容正确分隔

---

### 4. DeleteContent - 删除内容

**端点**: `POST /api/v1/agent/tools/delete-content`

**请求参数**:
```typescript
interface DeleteContentRequest {
  document_id: string;
  content_to_delete: string;
  confirm: boolean;      // 必须为true
  description: string;   // 必需，说明删除原因
}
```

**安全检查**:
- 验证 `confirm === true`，否则拒绝操作
- 对已发布文档的删除操作，需要额外的权限检查
- 记录详细的删除日志，包括被删除的原内容
- 支持软删除（标记为删除但保留历史）

---

### 5. MultipleEdits - 批量编辑

**端点**: `POST /api/v1/agent/tools/multiple-edits`

**请求参数**:
```typescript
interface MultipleEditsRequest {
  document_id: string;
  edits: Array<{
    operation: 'replace' | 'insert' | 'delete' | 'append';
    parameters: ReplaceContentRequest | InsertContentRequest | DeleteContentRequest | AppendContentRequest;
  }>;
  atomic?: boolean;      // 默认true，原子性执行
  description?: string;
}
```

**响应数据**:
```typescript
interface MultipleEditsResponse {
  success: boolean;
  message: string;
  data: {
    results: Array<{
      operation: string;
      success: boolean;
      message: string;
      error?: object;
    }>;
    total_changes: number;
    document_version: string;
  };
}
```

**实现要点**:
- 如果 `atomic=true`，使用数据库事务
- 任何一个操作失败，回滚所有修改
- 操作按数组顺序依次执行
- 后续操作基于前一个操作的结果状态

**示例实现**:
```python
def multiple_edits(document_id, edits, atomic=True):
    results = []
    
    if atomic:
        with transaction.atomic():
            for edit in edits:
                try:
                    result = execute_operation(edit['operation'], edit['parameters'])
                    results.append({'success': True, 'message': result})
                except Exception as e:
                    # 原子操作失败，回滚所有修改
                    raise
    else:
        for edit in edits:
            try:
                result = execute_operation(edit['operation'], edit['parameters'])
                results.append({'success': True, 'message': result})
            except Exception as e:
                results.append({'success': False, 'error': str(e)})
                continue
    
    return {'results': results, 'total_changes': len([r for r in results if r['success']])}
```

---

### 6. CreateDocument - 创建文档

**端点**: `POST /api/v1/agent/tools/create-document`

**请求参数**:
```typescript
interface CreateDocumentRequest {
  title: string;
  content: string;
  metadata: {
    type: 'api_doc' | 'tutorial' | 'guide' | 'architecture' | 'troubleshooting' | 'faq';
    audience: 'developer' | 'operator' | 'product_manager' | 'end_user';
    tags: string[];
    status: 'draft' | 'review' | 'published';
  };
  parent_path?: string;
  description?: string;
}
```

**响应数据**:
```typescript
interface CreateDocumentResponse {
  success: boolean;
  message: string;
  data: {
    document_id: string;
    url: string;
    created_at: string;
  };
}
```

**实现要点**:
- 生成唯一的 `document_id`
- 根据 `parent_path` 确定文档在目录树中的位置
- 自动生成URL slug（基于标题）
- 初始化文档版本为 v1.0
- 设置创建者信息和时间戳

---

### 7. ReadDocument - 读取文档

**端点**: `GET /api/v1/agent/tools/read-document`

**请求参数**:
```typescript
interface ReadDocumentRequest {
  document_id: string;
  section?: string;           // 可选，只读取特定章节
  line_range?: {
    start: number;
    end: number;
  };
  include_metadata?: boolean; // 默认false
}
```

**响应数据**:
```typescript
interface ReadDocumentResponse {
  success: boolean;
  message: string;
  data: {
    document_id: string;
    title: string;
    content: string;
    metadata?: {
      type: string;
      audience: string;
      tags: string[];
      status: string;
      created_at: string;
      updated_at: string;
      last_modified_by: string;
      version: string;
    };
  };
}
```

**实现要点**:
- 支持按section读取（解析Markdown标题）
- 支持按行范围读取
- 高效处理大文档（流式读取）
- 不对文档加锁（只读操作）

---

### 8. SearchInDocument - 文档内搜索

**端点**: `POST /api/v1/agent/tools/search-in-document`

**请求参数**:
```typescript
interface SearchInDocumentRequest {
  document_id: string;
  query: string;
  mode?: 'exact' | 'regex' | 'fuzzy';  // 默认exact
  case_sensitive?: boolean;             // 默认false
}
```

**响应数据**:
```typescript
interface SearchInDocumentResponse {
  success: boolean;
  message: string;
  data: {
    matches: Array<{
      line: number;
      column: number;
      context: string;         // 前后各50个字符
      section?: string;        // 所在章节
      matched_text: string;
    }>;
    total_matches: number;
  };
}
```

**实现要点**:
- `exact` 模式：简单字符串搜索
- `regex` 模式：支持正则表达式
- `fuzzy` 模式：模糊匹配（处理拼写错误）
- 返回上下文以帮助Agent理解匹配位置
- 限制最多返回100个匹配结果

---

### 9. SearchKnowledgeBase - 知识库搜索

**端点**: `POST /api/v1/agent/tools/search-knowledge-base`

**请求参数**:
```typescript
interface SearchKnowledgeBaseRequest {
  query: string;
  filters?: {
    type?: 'concept' | 'api' | 'example' | 'best_practice';
    tags?: string[];
  };
  max_results?: number;  // 默认5
}
```

**响应数据**:
```typescript
interface SearchKnowledgeBaseResponse {
  success: boolean;
  message: string;
  data: {
    results: Array<{
      title: string;
      summary: string;
      url: string;
      relevance_score: number;  // 0-1之间
      content_snippet: string;
      code_examples?: string[];
      related_topics?: string[];
    }>;
    total_results: number;
  };
}
```

**实现要点**:
- 集成内部知识库API（如CodaWiki）
- 使用向量搜索或全文搜索
- 按相关性排序结果
- 提取代码示例和关键信息
- 缓存常见查询结果

---

### 10. ValidateCode - 代码验证

**端点**: `POST /api/v1/agent/tools/validate-code`

**请求参数**:
```typescript
interface ValidateCodeRequest {
  code: string;
  language: string;          // python, javascript, go, java等
  check_style?: boolean;     // 默认false
}
```

**响应数据**:
```typescript
interface ValidateCodeResponse {
  success: boolean;
  message: string;
  data: {
    valid: boolean;
    errors: Array<{
      line: number;
      column: number;
      message: string;
      severity: 'error' | 'warning';
    }>;
    warnings: string[];
    formatted_code?: string;  // check_style=true时返回
  };
}
```

**实现要点**:
- 集成语言特定的Linter：
  - Python: `pylint`, `flake8`
  - JavaScript/TypeScript: `eslint`
  - Go: `golint`, `go vet`
  - Java: `checkstyle`
- 代码风格检查（可选）
- 返回格式化后的代码
- 支持常见编程语言

---

## 性能优化建议

### 1. 缓存策略
- 缓存文档内容（TTL: 5分钟）
- 缓存知识库搜索结果（TTL: 1小时）
- 使用Redis存储热点文档

### 2. 并发控制
- 文档修改时使用乐观锁或悲观锁
- 检测并处理并发修改冲突
- 实现重试机制

### 3. 日志和监控
- 记录所有工具调用日志
- 监控API响应时间
- 追踪Agent行为以优化Prompt

### 4. 安全性
- API认证（Bearer Token）
- 权限检查（基于用户角色）
- 输入验证和清理
- SQL注入防护
- XSS防护（文档内容）

---

## 测试用例

### 单元测试示例

```python
def test_replace_content_exact_match():
    """测试精确匹配替换"""
    doc = create_test_document(content="Hello World\nHello Universe")
    result = replace_content(
        document_id=doc.id,
        old_content="Hello World",
        new_content="Hi World"
    )
    assert result.success == True
    assert "Hi World" in doc.refresh().content

def test_replace_content_not_found():
    """测试内容未找到"""
    doc = create_test_document(content="Hello World")
    with pytest.raises(ContentNotMatchedError):
        replace_content(
            document_id=doc.id,
            old_content="Goodbye World",
            new_content="Hi World"
        )

def test_multiple_edits_atomic():
    """测试原子性批量编辑"""
    doc = create_test_document(content="Line 1\nLine 2\nLine 3")
    edits = [
        {"operation": "replace", "parameters": {"old_content": "Line 1", "new_content": "Modified Line 1"}},
        {"operation": "insert", "parameters": {"position": {"type": "end"}, "content": "\nLine 4"}},
        {"operation": "delete", "parameters": {"content_to_delete": "Line 2", "confirm": True, "description": "test"}}
    ]
    
    # 模拟第三个操作失败
    with mock.patch('execute_operation', side_effect=[None, None, Exception("Error")]):
        with pytest.raises(Exception):
            multiple_edits(doc.id, edits, atomic=True)
    
    # 验证所有修改已回滚
    doc.refresh()
    assert doc.content == "Line 1\nLine 2\nLine 3"
```

---

## 部署配置

### 环境变量

```bash
# CMS Agent Tools API Configuration
AGENT_TOOLS_API_HOST=0.0.0.0
AGENT_TOOLS_API_PORT=8080
AGENT_TOOLS_API_SECRET=your-secret-key

# Database
DATABASE_URL=postgresql://user:pass@localhost/cms_db

# Redis Cache
REDIS_URL=redis://localhost:6379/0
CACHE_TTL_SECONDS=300

# Knowledge Base Integration
KNOWLEDGE_BASE_API_URL=https://wiki.internal.com/api
KNOWLEDGE_BASE_API_KEY=your-kb-api-key

# Code Validation Services
PYTHON_LINTER_ENABLED=true
JS_LINTER_ENABLED=true
GO_LINTER_ENABLED=false

# Security
MAX_DOCUMENT_SIZE_MB=10
RATE_LIMIT_PER_MINUTE=100
```

### Docker部署示例

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8080

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
```

---

## API调用示例

### cURL示例

```bash
# 替换内容
curl -X POST https://cms.example.com/api/v1/agent/tools/replace-content \
  -H "Authorization: Bearer ${API_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "document_id": "doc_12345",
    "old_content": "旧内容",
    "new_content": "新内容",
    "description": "更新说明"
  }'

# 读取文档
curl -X GET "https://cms.example.com/api/v1/agent/tools/read-document?document_id=doc_12345&include_metadata=true" \
  -H "Authorization: Bearer ${API_TOKEN}"
```

### Python SDK示例

```python
from cms_agent_tools import AgentToolsClient

client = AgentToolsClient(api_key="your-api-key")

# 替换内容
result = client.replace_content(
    document_id="doc_12345",
    old_content="旧内容",
    new_content="新内容",
    description="更新说明"
)

# 批量编辑
result = client.multiple_edits(
    document_id="doc_12345",
    edits=[
        {"operation": "replace", "parameters": {...}},
        {"operation": "insert", "parameters": {...}}
    ],
    atomic=True
)
```

---

## 总结

本技术规范定义了CMS文档写作AI Agent所需的全部工具接口。实现这些接口时，请特别注意：

1. **数据一致性**：使用事务确保操作的原子性
2. **性能优化**：合理使用缓存和索引
3. **安全性**：严格的权限检查和输入验证
4. **可观测性**：完善的日志和监控
5. **容错性**：优雅的错误处理和重试机制

建议分阶段实现：
- **Phase 1**: 基础CRUD操作（ReadDocument, ReplaceContent, InsertContent）
- **Phase 2**: 高级编辑功能（MultipleEdits, DeleteContent）
- **Phase 3**: 集成功能（SearchKnowledgeBase, ValidateCode）
- **Phase 4**: 优化和监控（缓存、性能优化、审计日志）
