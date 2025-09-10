# script.py developed by Bob Tianqi Wei
import requests
import json

# ====== 配置区 ======
# 请创建 .env 文件并添加你的配置信息
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

FIGMA_FILE_KEY = os.getenv("FIGMA_FILE_KEY")   # 从环境变量获取
API_KEY = os.getenv("FIGMA_API_KEY")           # 从环境变量获取

# 检查配置
if not FIGMA_FILE_KEY or not API_KEY:
    print("❌ 错误：请创建 .env 文件并配置 FIGMA_FILE_KEY 和 FIGMA_API_KEY")
    print("📝 示例 .env 文件内容：")
    print("FIGMA_FILE_KEY=your-figma-file-id")
    print("FIGMA_API_KEY=your-figma-api-token")
    exit(1)

# ====== 调用 Figma API ======
headers = {"X-Figma-Token": API_KEY}
url = f"https://api.figma.com/v1/files/{FIGMA_FILE_KEY}"
res = requests.get(url, headers=headers).json()

# ====== 工具函数 ======
def rgba_to_hex(rgba):
    """Convert RGBA to hex color"""
    if not rgba:
        return None
    r, g, b, a = rgba.get('r', 0), rgba.get('g', 0), rgba.get('b', 0), rgba.get('a', 1)
    r, g, b = int(r * 255), int(g * 255), int(b * 255)
    return f"#{r:02x}{g:02x}{b:02x}"

def get_color_info(fills):
    """Extract color information from fills"""
    if not fills:
        return None
    
    fill = fills[0]
    if fill.get("type") == "SOLID":
        color = fill.get("color", {})
        rgba = (color.get('r', 0), color.get('g', 0), color.get('b', 0), color.get('a', 1))
        hex_color = rgba_to_hex(color)
        return {
            "type": "solid",
            "hex": hex_color,
            "rgba": f"rgba({int(rgba[0]*255)}, {int(rgba[1]*255)}, {int(rgba[2]*255)}, {rgba[3]})"
        }
    return None

def get_layout_info(node):
    """Extract layout information"""
    layout_info = {}
    
    # Position and size
    bbox = node.get("absoluteBoundingBox", {})
    if bbox:
        layout_info.update({
            "x": bbox.get("x"),
            "y": bbox.get("y"),
            "width": bbox.get("width"),
            "height": bbox.get("height")
        })
    
    # Layout properties
    if node.get("layoutMode"):
        layout_info.update({
            "layoutMode": node.get("layoutMode"),
            "primaryAxisAlignItems": node.get("primaryAxisAlignItems"),
            "counterAxisAlignItems": node.get("counterAxisAlignItems"),
            "itemSpacing": node.get("itemSpacing"),
            "paddingLeft": node.get("paddingLeft"),
            "paddingTop": node.get("paddingTop"),
            "paddingRight": node.get("paddingRight"),
            "paddingBottom": node.get("paddingBottom")
        })
    
    return layout_info

def get_text_style_info(node):
    """Extract text style information"""
    if node.get("type") != "TEXT":
        return None
    
    style = node.get("style", {})
    fills = node.get("fills", [])
    color_info = get_color_info(fills)
    
    return {
        "content": node.get("characters", ""),
        "fontSize": style.get("fontSize"),
        "fontFamily": style.get("fontFamily"),
        "fontWeight": style.get("fontWeight"),
        "lineHeight": style.get("lineHeightPx"),
        "letterSpacing": style.get("letterSpacing"),
        "textAlign": style.get("textAlignHorizontal"),
        "textDecoration": style.get("textDecoration"),
        "color": color_info
    }

def get_visual_style_info(node):
    """Extract visual style information"""
    fills = node.get("fills", [])
    strokes = node.get("strokes", [])
    effects = node.get("effects", [])
    
    style_info = {}
    
    # Background color
    if fills:
        fill_color = get_color_info(fills)
        if fill_color:
            style_info["backgroundColor"] = fill_color
    
    # Border
    if strokes:
        stroke_color = get_color_info(strokes)
        if stroke_color:
            style_info["borderColor"] = stroke_color
        style_info["borderWeight"] = node.get("strokeWeight")
    
    # Corner radius
    if node.get("cornerRadius"):
        style_info["borderRadius"] = node.get("cornerRadius")
    
    # Effects (shadows, etc.)
    if effects:
        shadows = []
        for effect in effects:
            if effect.get("type") == "DROP_SHADOW" and effect.get("visible", True):
                shadow_color = effect.get("color", {})
                shadow_rgba = (shadow_color.get('r', 0), shadow_color.get('g', 0), shadow_color.get('b', 0), shadow_color.get('a', 1))
                offset = effect.get("offset", {})
                shadows.append({
                    "offsetX": offset.get("x", 0),
                    "offsetY": offset.get("y", 0),
                    "blurRadius": effect.get("radius", 0),
                    "color": f"rgba({int(shadow_rgba[0]*255)}, {int(shadow_rgba[1]*255)}, {int(shadow_rgba[2]*255)}, {shadow_rgba[3]})"
                })
        if shadows:
            style_info["shadows"] = shadows
    
    return style_info

# ====== 按 Section 组织节点 ======
def organize_by_sections(node, sections=None, current_section=None):
    """Organize nodes by sections based on naming patterns"""
    if sections is None:
        sections = {}
    
    node_type = node.get("type")
    node_name = node.get("name", "")
    
    # Detect section headers (common patterns)
    section_keywords = ["header", "nav", "hero", "section", "footer", "main", "content", "sidebar"]
    is_section = any(keyword in node_name.lower() for keyword in section_keywords) or node_type == "FRAME"
    
    if is_section and node_type in ["FRAME", "COMPONENT", "INSTANCE"]:
        current_section = node_name
        if current_section not in sections:
            sections[current_section] = []
    
    # Add node to current section
    if current_section:
        sections[current_section].append(node)
    
    # Recursively process children
    for child in node.get("children", []):
        organize_by_sections(child, sections, current_section)
    
    return sections

# ====== 生成详细的节点描述 ======
def generate_detailed_description(node, indent=0):
    """Generate detailed description with all available information"""
    desc = []
    node_type = node.get("type")
    node_name = node.get("name", "")
    indent_str = " " * indent
    
    # Basic info
    desc.append(f"{indent_str}{node_type}: {node_name}")
    
    # Layout information
    layout_info = get_layout_info(node)
    if layout_info:
        if layout_info.get("width") and layout_info.get("height"):
            desc.append(f"{indent_str}  Size: {layout_info['width']}x{layout_info['height']}px")
        if layout_info.get("layoutMode"):
            desc.append(f"{indent_str}  Layout: {layout_info['layoutMode']}")
            if layout_info.get("itemSpacing"):
                desc.append(f"{indent_str}  Spacing: {layout_info['itemSpacing']}px")
    
    # Text information
    text_info = get_text_style_info(node)
    if text_info:
        desc.append(f"{indent_str}  Text: \"{text_info['content']}\"")
        if text_info.get("fontSize"):
            desc.append(f"{indent_str}  Font: {text_info['fontFamily']} {text_info['fontSize']}px (weight: {text_info['fontWeight']})")
        if text_info.get("color"):
            desc.append(f"{indent_str}  Text Color: {text_info['color']['hex']} ({text_info['color']['rgba']})")
    
    # Visual style information
    visual_info = get_visual_style_info(node)
    if visual_info:
        if visual_info.get("backgroundColor"):
            desc.append(f"{indent_str}  Background: {visual_info['backgroundColor']['hex']} ({visual_info['backgroundColor']['rgba']})")
        if visual_info.get("borderColor"):
            desc.append(f"{indent_str}  Border: {visual_info['borderColor']['hex']} ({visual_info['borderWeight']}px)")
        if visual_info.get("borderRadius"):
            desc.append(f"{indent_str}  Border Radius: {visual_info['borderRadius']}px")
        if visual_info.get("shadows"):
            for i, shadow in enumerate(visual_info["shadows"]):
                desc.append(f"{indent_str}  Shadow {i+1}: {shadow['offsetX']}px {shadow['offsetY']}px {shadow['blurRadius']}px {shadow['color']}")
    
    # Constraints
    constraints = node.get("constraints", {})
    if constraints:
        desc.append(f"{indent_str}  Constraints: {constraints.get('horizontal', 'NONE')} x {constraints.get('vertical', 'NONE')}")
    
    return desc

# ====== 生成 Section 提示 ======
def generate_section_prompt(section_name, nodes):
    """Generate a detailed prompt for a specific section"""
    prompt = f"""
=== {section_name.upper()} SECTION ===

Modify this section precisely according to the following specifications:

Design specifications:
"""
    
    for node in nodes:
        desc = generate_detailed_description(node)
        prompt += "\n".join(desc) + "\n"
    
    prompt += f"""

Requirements:
- Use Tailwind CSS classes for styling
- Ensure responsive design (mobile-first)
- Maintain semantic HTML structure
- Follow accessibility best practices
- Use the exact colors, fonts, and spacing specified above
- Implement proper hover states and interactions where appropriate

Generate the complete HTML + Tailwind CSS code for this section:
"""
    
    return prompt

# ====== 主逻辑 ======
root = res["document"]

# Organize nodes by sections
sections = organize_by_sections(root)

# Generate prompts for each section
print("==== FIGMA TO PROMPT - SECTION BY SECTION ====")
print(f"Found {len(sections)} sections in the design\n")

for section_name, nodes in sections.items():
    if nodes:  # Only process sections with nodes
        section_prompt = generate_section_prompt(section_name, nodes)
        print(section_prompt)
        print("\n" + "="*80 + "\n")
