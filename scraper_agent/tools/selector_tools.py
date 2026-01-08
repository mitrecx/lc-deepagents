"""
选择器识别和验证工具
"""

import re
from typing import List, Optional

from bs4 import BeautifulSoup, element
from langchain_core.tools import tool


@tool
def suggest_selectors(html: str, target_description: str) -> dict:
    """根据描述建议 CSS 选择器

    Args:
        html: 网页内容
        target_description: 目标数据描述（如"文章标题"、"价格"、"链接"等）

    Returns:
        {
            "suggested_selectors": [
                {"selector": "css选择器", "confidence": 置信度, "sample": "示例数据"}
            ],
            "explanation": "解释说明"
        }
    """
    soup = BeautifulSoup(html, "lxml")
    suggestions = []

    desc_lower = target_description.lower()

    # 根据描述推断可能的标签和类名
    tag_mapping = {
        "标题": ["h1", "h2", "h3", "title", ".title", ".headline"],
        "title": ["h1", "h2", "h3", "title", ".title", ".headline"],
        "链接": ["a", "link", ".link", "a[href]"],
        "link": ["a", "link", ".link", "a[href]"],
        "价格": [".price", ".cost", "[class*=price]", "[class*=cost]"],
        "price": [".price", ".cost", "[class*=price]", "[class*=cost]"],
        "图片": ["img", "img[src]", ".image", "[class*=img]"],
        "image": ["img", "img[src]", ".image", "[class*=img]"],
        "描述": [".description", ".desc", "[class*=desc]"],
        "description": [".description", ".desc", "[class*=desc]"],
        "时间": [".time", ".date", "[class*=time]", "[class*=date]"],
        "time": [".time", ".date", "[class*=time]", "[class*=date]"],
        "作者": [".author", ".by", "[class*=author]"],
        "author": [".author", ".by", "[class*=author]"],
        "内容": [".content", ".body", ".text", "article", "[class*=content]"],
        "content": [".content", ".body", ".text", "article", "[class*=content]"],
    }

    # 获取建议的标签
    possible_tags = []
    for key, tags in tag_mapping.items():
        if key in desc_lower:
            possible_tags.extend(tags)

    if not possible_tags:
        # 默认搜索常见元素
        possible_tags = ["h1", "h2", "h3", ".title", "a", "img", ".content"]

    # 尝试每个建议
    for tag_or_class in set(possible_tags):
        try:
            if tag_or_class.startswith("["):
                # 属性选择器
                elements = soup.select(tag_or_class)
            elif tag_or_class.startswith(".") or tag_or_class.startswith("#"):
                # class 或 id 选择器
                elements = soup.select(tag_or_class)
            else:
                # 标签选择器
                elements = soup.find_all(tag_or_class)

            if elements:
                # 获取示例数据
                sample = elements[0].get_text(strip=True)[:100]
                if len(elements) <= 5:
                    selector = tag_or_class
                else:
                    # 元素太多，尝试更具体的选择器
                    elem = elements[0]
                    if elem.get("class"):
                        selector = f"{elem.name}.{'.'.join(elem.get('class')[:2])}"
                    else:
                        selector = tag_or_class

                suggestions.append({
                    "selector": selector,
                    "count": len(elements),
                    "sample": sample,
                    "tag": elements[0].name if elements else ""
                })
        except Exception:
            continue

    # 按匹配数量排序，优先选择数量适中的（不太少也不太多）
    suggestions.sort(key=lambda x: abs(x["count"] - 10))

    return {
        "suggested_selectors": suggestions[:10],
        "target": target_description,
        "total_found": len(suggestions)
    }


@tool
def validate_selector(html: str, selector: str) -> dict:
    """验证 CSS 选择器是否有效

    Args:
        html: 网页内容
        selector: CSS 选择器

    Returns:
        {
            "valid": True/False,
            "count": 匹配数量,
            "samples": ["示例1", "示例2", ...]
        }
    """
    soup = BeautifulSoup(html, "lxml")

    try:
        elements = soup.select(selector)

        samples = []
        for elem in elements[:5]:
            if elem.name == "a":
                text = elem.get_text(strip=True) or elem.get("href", "")
            elif elem.name == "img":
                text = elem.get("alt", "") or elem.get("src", "")
            else:
                text = elem.get_text(strip=True)[:100]

            samples.append(text)

        return {
            "valid": True,
            "count": len(elements),
            "samples": samples,
            "tag": elements[0].name if elements else None
        }
    except Exception as e:
        return {
            "valid": False,
            "error": str(e),
            "count": 0,
            "samples": []
        }


@tool
def extract_sample_data(html: str, selectors: dict) -> dict:
    """根据选择器提取示例数据

    Args:
        html: 网页内容
        selectors: 字段名到选择器的映射
            {
                "title": "h1.title",
                "price": ".price",
                "link": "a[href]"
            }

    Returns:
        {
            "success": True/False,
            "data": [
                {"title": "...", "price": "...", "link": "..."},
                ...
            ],
            "errors": {"field_name": "error message"}
        }
    """
    soup = BeautifulSoup(html, "lxml")
    result = {"success": True, "data": [], "errors": {}, "counts": {}}

    # 首先获取所有字段的元素
    field_elements = {}
    for field_name, selector in selectors.items():
        try:
            elements = soup.select(selector)
            field_elements[field_name] = elements
            result["counts"][field_name] = len(elements)

            if not elements:
                result["errors"][field_name] = f"选择器 '{selector}' 没有匹配到任何元素"
                result["success"] = False
        except Exception as e:
            result["errors"][field_name] = f"选择器错误: {str(e)}"
            result["success"] = False

    if result["errors"]:
        return result

    # 获取最大数量作为数据条数
    max_count = max(len(elems) for elems in field_elements.values())

    # 提取数据（限制数量作为示例）
    sample_limit = min(max_count, 10)

    for i in range(sample_limit):
        row = {}
        for field_name, elements in field_elements.items():
            if i < len(elements):
                elem = elements[i]

                # 根据标签类型提取数据
                if elem.name == "a":
                    row[field_name] = {
                        "text": elem.get_text(strip=True),
                        "href": elem.get("href", "")
                    }
                elif elem.name == "img":
                    row[field_name] = {
                        "src": elem.get("src", ""),
                        "alt": elem.get("alt", "")
                    }
                else:
                    row[field_name] = elem.get_text(strip=True)

        result["data"].append(row)

    return result


@tool
def find_list_container(html: str, item_count_range: tuple = (3, 50)) -> dict:
    """查找可能包含列表项的容器

    Args:
        html: 网页内容
        item_count_range: 期望的列表项数量范围 (min, max)

    Returns:
        {
            "containers": [
                {
                    "selector": "容器选择器",
                    "item_count": 项目数量,
                    "item_tag": "项目标签",
                    "sample_item": "示例项目"
                }
            ]
        }
    """
    soup = BeautifulSoup(html, "lxml")
    containers = []

    # 常见的列表容器标签和类名模式
    common_patterns = [
        ("ul", "li"),
        ("ol", "li"),
        (r"[class*=list]", r"[class*=item]"),
        (r"[class*=row]", "div"),
        (r"[class*=card]", "div"),
        (r"[class*=post]", "article"),
        (r"[class*=article]", "article"),
        (r"[class*=product]", "div"),
    ]

    for container_pattern, item_pattern in common_patterns:
        try:
            # 查找容器
            if container_pattern.startswith("["):
                container_elems = soup.select(container_pattern)
            else:
                container_elems = soup.find_all(container_pattern)

            for container in container_elems[:20]:  # 限制检查数量
                # 在容器内查找项目
                if item_pattern.startswith("["):
                    items = container.select(item_pattern)
                else:
                    items = container.find_all(item_pattern)

                min_count, max_count = item_count_range
                if min_count <= len(items) <= max_count:
                    containers.append({
                        "selector": _get_selector_for_element(container),
                        "item_count": len(items),
                        "item_tag": items[0].name if items else "",
                        "sample_item": items[0].get_text(strip=True)[:50] if items else ""
                    })
        except Exception:
            continue

    # 去重并排序
    seen = set()
    unique_containers = []
    for c in containers:
        key = (c["selector"], c["item_count"])
        if key not in seen:
            seen.add(key)
            unique_containers.append(c)

    unique_containers.sort(key=lambda x: x["item_count"], reverse=True)

    return {"containers": unique_containers[:10]}


def _get_selector_for_element(elem: element.Tag) -> str:
    """为元素生成唯一的选择器"""
    if elem.get("id"):
        return f"#{elem['id']}"

    classes = elem.get("class", [])
    if classes:
        # 使用前两个 class
        class_selector = f".{'.'.join(classes[:2])}"
        return f"{elem.name}{class_selector}"

    return elem.name


@tool
def generate_xpath_by_text(html: str, text: str) -> dict:
    """根据文本内容生成 XPath 选择器

    Args:
        html: 网页内容
        text: 目标文本

    Returns:
        {
            "xpath": "生成的 XPath",
            "matches": 匹配数量
        }
    """
    soup = BeautifulSoup(html, "lxml")

    # 查找包含目标文本的元素
    elements = soup.find_all(string=re.compile(re.escape(text), re.I))

    if not elements:
        return {"error": f"未找到包含 '{text}' 的元素", "xpath": None, "matches": 0}

    # 获取第一个匹配元素的父元素
    parent = elements[0].parent
    if not parent:
        return {"error": "无法生成 XPath", "xpath": None, "matches": 0}

    # 生成简单的 XPath
    path = []
    current = parent

    while current and current.name:
        # 计算同级索引
        siblings = [s for s in current.parent.children if s.name == current.name] if current.parent else [current]

        if len(siblings) > 1:
            index = siblings.index(current) + 1
            path.append(f"{current.name}[{index}]")
        else:
            path.append(current.name)

        current = current.parent

        # 限制深度
        if len(path) > 10:
            break

    xpath = "/" + "/".join(reversed(path)) if path else None

    return {
        "xpath": xpath,
        "matches": len(elements),
        "sample_text": elements[0].strip()[:100]
    }
