"""
CMS DSL格式转换示例

本示例演示如何在DSL格式和可读文本之间进行转换，
这是实现Agent工具接口的核心功能。
"""

import json
import re
from typing import Dict, List, Any


class DSLParser:
    """将DSL格式转换为可读文本"""
    
    def parse_to_text(self, dsl_document: Dict[str, Any]) -> str:
        """
        将DSL文档转换为可读的Markdown风格文本
        
        Args:
            dsl_document: 完整的DSL文档结构
            
        Returns:
            可读的文本表示
        """
        text_builder = []
        root_zone = dsl_document.get("0")
        
        if root_zone:
            self._parse_zone(root_zone, dsl_document, text_builder, indent_level=0)
        
        return "".join(text_builder)
    
    def _parse_zone(
        self, 
        zone: Dict[str, Any], 
        full_doc: Dict[str, Any], 
        text_builder: List[str], 
        indent_level: int = 0
    ):
        """递归解析zone"""
        ops = zone.get("ops", [])
        
        for op in ops:
            insert_value = op.get("insert")
            
            if isinstance(insert_value, str):
                text = insert_value
                attrs = op.get("attributes", {})
                
                # 处理嵌套zone引用
                if "zoneId" in attrs:
                    child_zone_id = attrs["zoneId"]
                    child_zone = full_doc.get(child_zone_id)
                    if child_zone:
                        self._parse_zone(child_zone, full_doc, text_builder, indent_level + 1)
                    continue
                
                # 应用文本样式
                if attrs.get("bold"):
                    text = f"**{text}**"
                if attrs.get("italic"):
                    text = f"*{text}*"
                if attrs.get("code"):
                    text = f"`{text}`"
                if attrs.get("underline"):
                    text = f"__{text}__"
                
                # 处理列表标记
                if attrs.get("lmkr"):
                    indent = "  " * indent_level
                    # 根据列表级别添加不同的标记
                    marker = "-"
                    text = f"{indent}{marker} {text}"
                
                # 处理折叠状态提示
                if attrs.get("collapse-fold") == "fold":
                    text = text + " [已折叠]"
                
                text_builder.append(text)
            
            elif isinstance(insert_value, dict):
                # 处理特殊元素（表格、图片等）
                attrs = op.get("attributes", {})
                
                if "aceTable" in attrs:
                    text_builder.append("\n[表格]\n")
                elif "image" in insert_value:
                    image_url = insert_value.get("image", {}).get("url", "")
                    text_builder.append(f"\n![图片]({image_url})\n")
                else:
                    # 其他未知元素
                    text_builder.append("\n[特殊元素]\n")


class DSLGenerator:
    """将文本转换为DSL格式"""
    
    def text_to_dsl_ops(self, text: str, preserve_formatting: bool = True) -> List[Dict[str, Any]]:
        """
        将文本转换为DSL ops数组
        
        Args:
            text: 要转换的文本内容
            preserve_formatting: 是否保留Markdown格式
            
        Returns:
            DSL ops数组
        """
        if preserve_formatting:
            return self._parse_markdown(text)
        else:
            return [{"insert": text}]
    
    def _parse_markdown(self, text: str) -> List[Dict[str, Any]]:
        """解析Markdown并生成DSL ops"""
        ops = []
        
        # 处理多种Markdown格式
        # 这是一个简化的实现，实际应该使用完整的Markdown解析器
        
        remaining = text
        
        while remaining:
            # 处理加粗 **text**
            bold_match = re.match(r'(.*?)\*\*([^*]+)\*\*(.*)', remaining, re.DOTALL)
            if bold_match:
                before, bold_text, after = bold_match.groups()
                if before:
                    ops.append({"insert": before})
                ops.append({"insert": bold_text, "attributes": {"bold": True}})
                remaining = after
                continue
            
            # 处理斜体 *text*
            italic_match = re.match(r'(.*?)\*([^*]+)\*(.*)', remaining, re.DOTALL)
            if italic_match:
                before, italic_text, after = italic_match.groups()
                if before:
                    ops.append({"insert": before})
                ops.append({"insert": italic_text, "attributes": {"italic": True}})
                remaining = after
                continue
            
            # 处理代码 `text`
            code_match = re.match(r'(.*?)`([^`]+)`(.*)', remaining, re.DOTALL)
            if code_match:
                before, code_text, after = code_match.groups()
                if before:
                    ops.append({"insert": before})
                ops.append({"insert": code_text, "attributes": {"code": True}})
                remaining = after
                continue
            
            # 没有更多格式标记，添加剩余文本
            if remaining:
                ops.append({"insert": remaining})
            break
        
        return ops
    
    def create_zone(self, zone_id: str, ops: List[Dict[str, Any]], zone_type: str = "Z") -> Dict[str, Any]:
        """创建一个新的zone"""
        return {
            "ops": ops,
            "zoneId": zone_id,
            "zoneType": zone_type
        }
    
    def generate_zone_id(self) -> str:
        """生成唯一的zoneId"""
        import random
        import string
        return ''.join(random.choices(string.ascii_letters + string.digits, k=10))


class DSLModifier:
    """DSL文档修改器"""
    
    def __init__(self, parser: DSLParser, generator: DSLGenerator):
        self.parser = parser
        self.generator = generator
    
    def replace_content(
        self, 
        dsl_doc: Dict[str, Any], 
        old_text: str, 
        new_text: str
    ) -> Dict[str, Any]:
        """
        替换DSL文档中的内容
        
        Args:
            dsl_doc: DSL文档
            old_text: 要替换的原文本
            new_text: 新文本
            
        Returns:
            修改后的DSL文档
        """
        # 1. 找到包含old_text的zone和op位置
        location = self._find_text_location(dsl_doc, old_text)
        
        if not location:
            raise ValueError(f"未找到文本: {old_text}")
        
        zone_id = location["zone_id"]
        op_index = location["op_index"]
        
        # 2. 生成新内容的ops
        new_ops = self.generator.text_to_dsl_ops(new_text)
        
        # 3. 替换ops
        zone = dsl_doc[zone_id]
        zone["ops"][op_index:op_index+1] = new_ops
        
        return dsl_doc
    
    def _find_text_location(self, dsl_doc: Dict[str, Any], search_text: str) -> Dict[str, Any]:
        """在DSL文档中查找文本位置"""
        for zone_id, zone in dsl_doc.items():
            if not isinstance(zone, dict) or "ops" not in zone:
                continue
            
            ops = zone["ops"]
            for i, op in enumerate(ops):
                if isinstance(op.get("insert"), str):
                    if search_text in op["insert"]:
                        return {
                            "zone_id": zone_id,
                            "op_index": i,
                            "op": op
                        }
        
        return None


# ==================== 示例演示 ====================

def demo_1_parse_dsl():
    """示例1：将DSL转换为可读文本"""
    print("=" * 60)
    print("示例1：DSL转换为可读文本")
    print("=" * 60)
    
    # 这是一个包含加粗、列表等格式的DSL文档
    dsl_doc = {
        "0": {
            "ops": [
                {"insert": "技术文档标题\n"},
                {"insert": "这是一段"},
                {"insert": "加粗的", "attributes": {"bold": True}},
                {"insert": "文本。\n"},
                {"insert": " ", "attributes": {
                    "zoneId": "childZone1",
                    "collapse-types": "section"
                }},
                {"insert": "\n"}
            ],
            "zoneId": "0",
            "zoneType": "Z"
        },
        "childZone1": {
            "ops": [
                {"insert": "子章节内容\n"},
                {"insert": "*", "attributes": {"lmkr": "1"}},
                {"insert": "列表项1\n"},
                {"insert": "*", "attributes": {"lmkr": "1"}},
                {"insert": "列表项2\n"}
            ],
            "zoneId": "childZone1",
            "zoneType": "Z"
        }
    }
    
    parser = DSLParser()
    readable_text = parser.parse_to_text(dsl_doc)
    
    print("\nDSL格式（简化显示）:")
    print(json.dumps(dsl_doc, ensure_ascii=False, indent=2)[:300] + "...")
    
    print("\n转换后的可读文本:")
    print(readable_text)
    print()


def demo_2_generate_dsl():
    """示例2：将Markdown文本转换为DSL"""
    print("=" * 60)
    print("示例2：Markdown文本转换为DSL")
    print("=" * 60)
    
    markdown_text = "这是一段包含**加粗**、*斜体*和`代码`的文本。"
    
    generator = DSLGenerator()
    dsl_ops = generator.text_to_dsl_ops(markdown_text)
    
    print(f"\nMarkdown文本:\n{markdown_text}")
    print(f"\n转换后的DSL ops:")
    print(json.dumps(dsl_ops, ensure_ascii=False, indent=2))
    print()


def demo_3_modify_dsl():
    """示例3：修改DSL文档内容"""
    print("=" * 60)
    print("示例3：修改DSL文档内容")
    print("=" * 60)
    
    # 原始DSL文档
    dsl_doc = {
        "0": {
            "ops": [
                {"insert": "API端点: "},
                {"insert": "/api/v1/users", "attributes": {"code": True}},
                {"insert": "\n"}
            ],
            "zoneId": "0",
            "zoneType": "Z"
        }
    }
    
    parser = DSLParser()
    generator = DSLGenerator()
    modifier = DSLModifier(parser, generator)
    
    print("\n原始文档:")
    print(parser.parse_to_text(dsl_doc))
    
    # 修改内容
    modified_doc = modifier.replace_content(
        dsl_doc.copy(),
        "/api/v1/users",
        "**`/api/v2/users`**"
    )
    
    print("\n修改后:")
    print(parser.parse_to_text(modified_doc))
    
    print("\n修改后的DSL结构:")
    print(json.dumps(modified_doc, ensure_ascii=False, indent=2))
    print()


def demo_4_complex_dsl():
    """示例4：处理复杂的DSL结构（包含表格）"""
    print("=" * 60)
    print("示例4：处理复杂DSL结构（表格）")
    print("=" * 60)
    
    # 包含表格的复杂DSL
    complex_dsl = {
        "0": {
            "ops": [
                {"insert": "参数说明\n"},
                {"insert": "*", "attributes": {
                    "aceTable": "tableRow1 tableCol1"
                }},
                {"insert": "\n"}
            ],
            "zoneId": "0",
            "zoneType": "Z"
        },
        "tableRow1": {
            "ops": [
                {"insert": {"id": "col1"}, "attributes": {"colWidth": "100"}},
                {"insert": {"id": "col2"}, "attributes": {"colWidth": "200"}}
            ],
            "zoneId": "tableRow1",
            "zoneType": "R"
        },
        "tableCol1": {
            "ops": [
                {"insert": {"id": "cell1"}},
                {"insert": {"id": "cell2"}}
            ],
            "zoneId": "tableCol1",
            "zoneType": "C"
        }
    }
    
    parser = DSLParser()
    readable_text = parser.parse_to_text(complex_dsl)
    
    print("\n复杂DSL文档（包含表格）:")
    print(json.dumps(complex_dsl, ensure_ascii=False, indent=2))
    
    print("\n转换为可读文本:")
    print(readable_text)
    print("\n注意：表格被表示为 [表格] 占位符，Agent可以引用它周围的文本")
    print()


def demo_5_real_world_example():
    """示例5：真实场景 - API文档修改"""
    print("=" * 60)
    print("示例5：真实场景 - API文档修改")
    print("=" * 60)
    
    # 模拟真实的API文档DSL
    api_doc_dsl = {
        "0": {
            "ops": [
                {"insert": "用户API\n\n"},
                {"insert": "端点："},
                {"insert": "GET /api/v1/users", "attributes": {"code": True}},
                {"insert": "\n\n"},
                {"insert": "描述：获取用户列表\n\n"},
                {"insert": "参数：\n"},
                {"insert": "*", "attributes": {"lmkr": "1"}},
                {"insert": "page", "attributes": {"bold": True}},
                {"insert": " - 页码（默认1）\n"},
                {"insert": "*", "attributes": {"lmkr": "1"}},
                {"insert": "limit", "attributes": {"bold": True}},
                {"insert": " - 每页数量（默认10）\n"}
            ],
            "zoneId": "0",
            "zoneType": "Z"
        }
    }
    
    parser = DSLParser()
    generator = DSLGenerator()
    modifier = DSLModifier(parser, generator)
    
    print("\n原始API文档:")
    print(parser.parse_to_text(api_doc_dsl))
    
    # 场景：Agent需要更新API版本
    print("\n执行修改：将 v1 更新为 v2")
    modified_doc = modifier.replace_content(
        api_doc_dsl.copy(),
        "GET /api/v1/users",
        "GET /api/v2/users"
    )
    
    print("\n修改后的API文档:")
    print(parser.parse_to_text(modified_doc))
    print()


if __name__ == "__main__":
    print("\n🚀 CMS DSL格式转换演示\n")
    print("本演示展示了Agent工具后端如何处理DSL格式\n")
    
    demo_1_parse_dsl()
    demo_2_generate_dsl()
    demo_3_modify_dsl()
    demo_4_complex_dsl()
    demo_5_real_world_example()
    
    print("=" * 60)
    print("演示完成！")
    print("=" * 60)
    print("\n关键要点:")
    print("1. Agent只看到可读的Markdown风格文本")
    print("2. 后端负责DSL与文本的双向转换")
    print("3. DSL的复杂结构（表格、折叠块等）被抽象为占位符")
    print("4. Markdown格式标记自动转换为DSL attributes")
    print("\n开始构建你的Agent工具接口吧！🎉\n")
