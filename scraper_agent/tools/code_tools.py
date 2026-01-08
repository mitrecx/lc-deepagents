"""
代码生成工具
"""

import os
import re
from datetime import datetime
from pathlib import Path

from jinja2 import Template
from langchain_core.tools import tool


def to_valid_var_name(name: str) -> str:
    """将字符串转换为合法的 Python 变量名

    Args:
        name: 原始字符串（可能包含中文、特殊字符等）

    Returns:
        合法的 Python 变量名
    """
    # 移除或替换非法字符
    # 1. 替换空格和特殊字符为下划线
    var_name = re.sub(r'[^\w\u4e00-\u9fff]', '_', name)
    # 2. 确保不以数字开头
    if var_name and var_name[0].isdigit():
        var_name = 'field_' + var_name
    # 3. 移除连续的下划线
    var_name = re.sub(r'_+', '_', var_name)
    # 4. 移除首尾下划线
    var_name = var_name.strip('_')
    # 5. 如果为空，返回默认值
    if not var_name:
        var_name = 'field'
    return var_name


# Requests + BeautifulSoup 模板
REQUESTS_TEMPLATE = '''#!/usr/bin/env python3
"""
{{ description }}

Generated: {{ generated_at }}
Target: {{ url }}
"""

import time
import csv
import json
from pathlib import Path
from typing import List, Dict

import requests
from bs4 import BeautifulSoup


# 配置
TARGET_URL = "{{ url }}"
OUTPUT_FILE = "{{ output_file }}"
DELAY = {{ delay }}  # 请求延迟（秒）
MAX_PAGES = {{ max_pages if max_pages is not none else 'None' }}
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


def fetch_page(url: str) -> str:
    """获取网页内容"""
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        response.encoding = response.apparent_encoding
        return response.text
    except requests.RequestException as e:
        print(f"请求失败: {e}")
        return ""


def parse_item(html: str) -> List[Dict]:
    """解析单个页面的数据"""
    soup = BeautifulSoup(html, "lxml")
    items = []

    # 查找所有列表项
    container_selector = "{{ container_selector }}"
    elements = soup.select(container_selector)

    for elem in elements:
        item = {}

        {%- for field, selector in selectors.items() %}
        {%- set field_var_name = field | replace('/', '_') | replace(' ', '_') | replace('（', '_') | replace('）', '_') | replace('(', '_') | replace(')', '_') | replace('、', '_') %}
        try:
            {{ field_var_name }}_elem = elem.select_one("{{ selector }}")
            {%- if field == 'link' or field == 'url' %}
            item["{{ field }}"] = {{ field_var_name }}_elem.get("href", "") if {{ field_var_name }}_elem else ""
            {%- elif field == 'image' or field == 'img' %}
            item["{{ field }}"] = {{ field_var_name }}_elem.get("src", "") if {{ field_var_name }}_elem else ""
            {%- else %}
            item["{{ field }}"] = {{ field_var_name }}_elem.get_text(strip=True) if {{ field_var_name }}_elem else ""
            {%- endif %}
        except Exception as e:
            item["{{ field }}"] = ""
            print(f"提取 {{ field }} 失败: {e}")

        {%- endfor %}
        items.append(item)

    return items


def save_to_csv(data: List[Dict], filename: str):
    """保存为 CSV 文件"""
    if not data:
        print("没有数据可保存")
        return

    fieldnames = list(data[0].keys())
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

    print(f"已保存 {len(data)} 条数据到 {filename}")


def save_to_json(data: List[Dict], filename: str):
    """保存为 JSON 文件"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"已保存 {len(data)} 条数据到 {filename}")


{% if has_pagination -%}
def get_next_page_url(soup: BeautifulSoup, current_url: str) -> str:
    """获取下一页的 URL

    支持多种方式查找下一页链接：
    1. 使用指定的选择器
    2. 查找包含"下一页"、"next"等文字的链接
    """
    from urllib.parse import urljoin

    # 方法1：使用指定的选择器
    next_selector = "{{ next_page_selector }}"
    next_elem = soup.select_one(next_selector)

    if next_elem:
        next_url = next_elem.get("href", "")
        if next_url:
            return urljoin(current_url, next_url)

    # 方法2：查找包含"下一页"文字的链接
    for link in soup.find_all("a", string=lambda text: text and ("下一页" in text or "next" in text.lower())):
        href = link.get("href")
        if href:
            return urljoin(current_url, href)

    # 方法3：查找class包含next的链接
    for link in soup.find_all("a", class_=lambda c: c and "next" in str(c).lower()):
        href = link.get("href")
        if href:
            return urljoin(current_url, href)

    return None
{% endif -%}


def main():
    """主函数"""
    all_data = []
    current_url = TARGET_URL
    page = 1

    print(f"开始爬取: {TARGET_URL}")

    {%- if has_pagination %}
    while current_url:
    {%- else %}
    if current_url:
    {%- endif %}
        print(f"正在爬取第 {page} 页: {current_url}")

        html = fetch_page(current_url)
        if not html:
            print(f"第 {page} 页获取失败")
            {%- if has_pagination %}
            break
            {%- else %}
            return
            {%- endif %}

        items = parse_item(html)
        print(f"第 {page} 页找到 {len(items)} 条数据")
        all_data.extend(items)

        {%- if has_pagination %}
        # 获取下一页
        if MAX_PAGES and page >= MAX_PAGES:
            print(f"已达到最大页数限制: {MAX_PAGES}")
            break

        soup = BeautifulSoup(html, "lxml")
        current_url = get_next_page_url(soup, current_url)
        page += 1

        if current_url:
            time.sleep(DELAY)
        {%- else %}
        print(f"爬取完成，共 {len(all_data)} 条数据")
        {%- endif %}

    # 保存数据
    {%- if output_format == 'csv' %}
    save_to_csv(all_data, OUTPUT_FILE)
    {%- elif output_format == 'json' %}
    save_to_json(all_data, OUTPUT_FILE)
    {%- else %}
    save_to_json(all_data, OUTPUT_FILE.replace('.csv', '.json'))
    save_to_csv(all_data, OUTPUT_FILE)
    {%- endif %}


if __name__ == "__main__":
    main()
'''


# Playwright 模板
PLAYWRIGHT_TEMPLATE = '''#!/usr/bin/env python3
"""
{{ description }}

Generated: {{ generated_at }}
Target: {{ url }}

使用 Playwright 处理动态网页
"""

import time
import csv
import json
from pathlib import Path
from typing import List, Dict

from playwright.sync_api import sync_playwright


# 配置
TARGET_URL = "{{ url }}"
OUTPUT_FILE = "{{ output_file }}"
DELAY = {{ delay }}  # 页面加载后等待时间（秒）
HEADLESS = True  # 是否显示浏览器


def scrape_page(page) -> List[Dict]:
    """从页面中提取数据"""
    items = []

    # 使用页面 API 提取数据
    elements = page.query_selector_all("{{ container_selector }}")

    for elem in elements:
        item = {}

        {% for field, selector in selectors.items() -%}
        try:
            {{ field }}_elem = elem.query_selector("{{ selector }}")
            if {{ field }}_elem:
                {% if field == 'link' or field == 'url' -%}
                item["{{ field }}"] = {{ field }}_elem.get_attribute("href") or ""
                {% elif field == 'image' or field == 'img' -%}
                item["{{ field }}"] = {{ field }}_elem.get_attribute("src") or ""
                {% else -%}
                item["{{ field }}"] = {{ field }}_elem.inner_text().strip()
                {% endif -%}
            else:
                item["{{ field }}"] = ""
        except Exception as e:
            item["{{ field }}"] = ""
            print(f"提取 {{ field }} 失败: {e}")

        {% endfor -%}
        items.append(item)

    return items


def save_to_csv(data: List[Dict], filename: str):
    """保存为 CSV 文件"""
    if not data:
        print("没有数据可保存")
        return

    fieldnames = list(data[0].keys())
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

    print(f"已保存 {len(data)} 条数据到 {filename}")


def save_to_json(data: List[Dict], filename: str):
    """保存为 JSON 文件"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"已保存 {len(data)} 条数据到 {filename}")


{% if has_pagination -%}
def get_next_page_url(page) -> str:
    """获取下一页的 URL"""
    try:
        next_elem = page.query_selector("{{ next_page_selector }}")
        if next_elem:
            next_url = next_elem.get_attribute("href")
            return next_url
    except:
        pass
    return None
{% endif -%}


def main():
    """主函数"""
    all_data = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        page = browser.new_page()

        current_url = TARGET_URL
        page_num = 1

        print(f"开始爬取: {TARGET_URL}")

        {% if has_pagination -%}
        while current_url:
        {% else -%}
        if current_url:
        {% endif -%}
            print(f"正在爬取第 {page_num} 页: {current_url}")

            page.goto(current_url, wait_until="networkidle")
            time.sleep(DELAY)

            items = scrape_page(page)
            print(f"第 {page_num} 页找到 {len(items)} 条数据")
            all_data.extend(items)

            {% if has_pagination -%}
            # 获取下一页
            next_url = get_next_page_url(page)
            if not next_url:
                break

            current_url = next_url
            page_num += 1
            {% else -%}
            print(f"爬取完成，共 {len(all_data)} 条数据")
            {% endif -%}

        browser.close()

    # 保存数据
    {% if output_format == 'csv' -%}
    save_to_csv(all_data, OUTPUT_FILE)
    {% elif output_format == 'json' -%}
    save_to_json(all_data, OUTPUT_FILE)
    {% else -%}
    save_to_json(all_data, OUTPUT_FILE.replace('.csv', '.json'))
    save_to_csv(all_data, OUTPUT_FILE)
    {% endif -%}


if __name__ == "__main__":
    main()
'''


@tool
def generate_scraper_code(
    url: str,
    selectors: dict,
    container_selector: str,
    description: str = "",
    framework: str = "requests",
    output_format: str = "csv",
    delay: float = 1.0,
    has_pagination: bool = False,
    next_page_selector: str = ".next a, a.next, .next-page, [aria-label*='next']",
    max_pages: int | None = None,
) -> str:
    """生成爬虫代码

    Args:
        url: 目标网址
        selectors: 数据字段与选择器的映射 {"title": "h2.title", "price": ".price"}
        container_selector: 列表容器的选择器
        description: 爬虫描述
        framework: 框架类型 ("requests" 或 "playwright")
        output_format: 输出格式 ("csv", "json", 或 "both")
        delay: 请求延迟（秒）
        has_pagination: 是否处理分页
        next_page_selector: 下一页按钮的选择器
        max_pages: 最大爬取页数

    Returns:
        生成的爬虫代码
    """
    # 选择模板
    if framework.lower() == "playwright":
        template_str = PLAYWRIGHT_TEMPLATE
    else:
        template_str = REQUESTS_TEMPLATE

    # 准备模板变量
    template_vars = {
        "url": url,
        "description": description or f"爬虫: {url}",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "selectors": selectors,
        "container_selector": container_selector,
        "output_format": output_format,
        "output_file": f"output.{output_format}",
        "delay": delay,
        "has_pagination": has_pagination,
        "next_page_selector": next_page_selector,
        "max_pages": max_pages,
    }

    # 渲染模板
    template = Template(template_str)
    code = template.render(**template_vars)

    return code


@tool
def save_scraper_file(filename: str, code: str, work_dir: str = None) -> dict:
    """保存爬虫代码到文件

    Args:
        filename: 文件名
        code: 代码内容
        work_dir: 工作目录（默认为 output/ 目录）

    Returns:
        {
            "success": True/False,
            "filepath": "文件路径",
            "error": "错误信息（如果有）"
        }
    """
    try:
        if work_dir is None:
            work_dir = os.path.join(os.path.dirname(__file__), "..", "..", "output")

        Path(work_dir).mkdir(parents=True, exist_ok=True)

        filepath = os.path.join(work_dir, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(code)

        # 添加执行权限
        os.chmod(filepath, 0o755)

        return {
            "success": True,
            "filepath": os.path.abspath(filepath),
            "error": None
        }
    except Exception as e:
        return {
            "success": False,
            "filepath": None,
            "error": str(e)
        }


@tool
def generate_requirements_txt(framework: str = "requests") -> str:
    """生成 requirements.txt 内容

    Args:
        framework: 框架类型

    Returns:
        requirements.txt 内容
    """
    base_requirements = [
        "requests>=2.31.0",
        "beautifulsoup4>=4.12.0",
        "lxml>=5.0.0",
    ]

    if framework.lower() == "playwright":
        base_requirements.append("playwright>=1.40.0")

    return "\n".join(base_requirements) + "\n"


@tool
def generate_run_command(script_name: str, framework: str = "requests") -> str:
    """生成运行命令说明

    Args:
        script_name: 脚本名称
        framework: 框架类型

    Returns:
        运行命令说明
    """
    commands = []

    commands.append("# 安装依赖")
    if framework.lower() == "playwright":
        commands.append("uv pip install playwright")
        commands.append("playwright install")
    else:
        commands.append("uv pip install requests beautifulsoup4 lxml")

    commands.append("")
    commands.append("# 运行爬虫")
    commands.append(f"python {script_name}")

    return "\n".join(commands)


@tool
def validate_python_code(code: str) -> dict:
    """验证 Python 代码的语法

    Args:
        code: Python 代码字符串

    Returns:
        {
            "valid": True/False,
            "error": 错误信息（如果有）
        }
    """
    import ast
    import sys
    from io import StringIO

    result = {"valid": True, "error": None}

    try:
        # 尝试解析代码
        ast.parse(code)
        result["valid"] = True
    except SyntaxError as e:
        result["valid"] = False
        result["error"] = f"语法错误 (行 {e.lineno}): {e.msg}"
        result["line"] = e.lineno
        result["offset"] = e.offset
        result["text"] = e.text
    except Exception as e:
        result["valid"] = False
        result["error"] = f"解析错误: {str(e)}"

    return result


@tool
def test_run_scraper(script_path: str, timeout: int = 30) -> dict:
    """测试运行爬虫脚本

    Args:
        script_path: 爬虫脚本路径
        timeout: 超时时间（秒）

    Returns:
        {
            "success": True/False,
            "output": 输出内容,
            "error": 错误信息（如果有）
        }
    """
    import subprocess
    import sys

    result = {"success": False, "output": "", "error": None}

    try:
        # 运行脚本
        process = subprocess.Popen(
            [sys.executable, script_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=os.path.dirname(script_path) or "."
        )

        stdout, stderr = process.communicate(timeout=timeout)

        result["output"] = stdout
        result["stderr"] = stderr
        result["returncode"] = process.returncode

        if process.returncode == 0:
            result["success"] = True
        else:
            result["error"] = stderr or stdout
            result["success"] = False

    except subprocess.TimeoutExpired:
        process.kill()
        result["error"] = f"运行超时（超过 {timeout} 秒）"
        result["success"] = False
    except Exception as e:
        result["error"] = str(e)
        result["success"] = False

    return result


@tool
def fix_code_syntax(code: str, error_info: dict) -> str:
    """根据错误信息尝试修复代码

    Args:
        code: 原始代码
        error_info: validate_python_code 返回的错误信息

    Returns:
        修复后的代码
    """
    if not error_info or error_info.get("valid"):
        return code

    error_text = error_info.get("text", "")
    error_line = error_info.get("line")
    error_msg = error_info.get("error", "")

    # 常见错误修复
    fixed_code = code

    # 1. 修复非法变量名（包含 / 等特殊字符）
    if "cannot assign to expression" in error_msg or "invalid syntax" in error_msg:
        import re

        # 查找并修复非法的变量赋值
        # 例如：年份/地区/类型_elem = ... -> 年份_地区_类型_elem = ...
        lines = fixed_code.split('\n')
        if error_line and len(lines) >= error_line:
            line = lines[error_line - 1]
            # 替换特殊字符为下划线
            fixed_line = re.sub(r'(\w+)[/（）().、](\w*)_elem', r'\1_\2_elem', line)
            fixed_line = re.sub(r'(\w+)[/（）().、](\w*)_elem', r'\1_\2_elem', fixed_line)
            fixed_line = re.sub(r'(\w+)[/（）().、]', r'\1_', fixed_line)
            lines[error_line - 1] = fixed_line
            fixed_code = '\n'.join(lines)

    return fixed_code


@tool
def validate_csv_data(filepath: str, expected_fields: list | None = None) -> dict:
    """验证 CSV 数据质量

    Args:
        filepath: CSV 文件路径
        expected_fields: 期望的字段列表（可选）

    Returns:
        {
            "valid": True/False,
            "total_rows": 总行数,
            "fields": 字段列表,
            "empty_fields": 空字段统计,
            "sample_data": 示例数据,
            "issues": 问题列表
        }
    """
    import csv
    from collections import defaultdict

    result = {
        "valid": True,
        "total_rows": 0,
        "fields": [],
        "empty_fields": defaultdict(int),
        "sample_data": [],
        "issues": []
    }

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)

            if not rows:
                result["valid"] = False
                result["issues"].append("CSV 文件为空")
                return result

            result["total_rows"] = len(rows)
            result["fields"] = rows[0].keys() if rows else []

            # 检查期望字段
            if expected_fields:
                missing_fields = set(expected_fields) - set(result["fields"])
                if missing_fields:
                    result["issues"].append(f"缺少字段: {missing_fields}")

            # 统计空字段
            for row in rows:
                for field, value in row.items():
                    if not value or value.strip() == "":
                        result["empty_fields"][field] += 1

            # 获取示例数据（前3条）
            result["sample_data"] = rows[:3]

            # 检查数据质量问题
            for field, count in result["empty_fields"].items():
                empty_rate = count / result["total_rows"]
                if empty_rate > 0.5:
                    result["issues"].append(f"字段 '{field}' 有 {count}/{result['total_rows']} 条空数据 ({empty_rate*100:.1f}%)")
                    result["valid"] = False

            if result["total_rows"] < 3:
                result["issues"].append(f"数据量过少: 只有 {result['total_rows']} 条")

    except FileNotFoundError:
        result["valid"] = False
        result["issues"].append(f"文件不存在: {filepath}")
    except Exception as e:
        result["valid"] = False
        result["issues"].append(f"读取文件失败: {str(e)}")

    return result


@tool
def validate_json_data(filepath: str, expected_fields: list | None = None) -> dict:
    """验证 JSON 数据质量

    Args:
        filepath: JSON 文件路径
        expected_fields: 期望的字段列表（可选）

    Returns:
        {
            "valid": True/False,
            "total_items": 总条目数,
            "fields": 字段列表,
            "empty_fields": 空字段统计,
            "sample_data": 示例数据,
            "issues": 问题列表
        }
    """
    import json
    from collections import defaultdict

    result = {
        "valid": True,
        "total_items": 0,
        "fields": [],
        "empty_fields": defaultdict(int),
        "sample_data": [],
        "issues": []
    }

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

            if not isinstance(data, list):
                result["valid"] = False
                result["issues"].append("JSON 不是数组格式")
                return result

            if not data:
                result["valid"] = False
                result["issues"].append("JSON 数据为空")
                return result

            result["total_items"] = len(data)
            result["fields"] = list(data[0].keys()) if data else []

            # 检查期望字段
            if expected_fields:
                missing_fields = set(expected_fields) - set(result["fields"])
                if missing_fields:
                    result["issues"].append(f"缺少字段: {missing_fields}")

            # 统计空字段
            for item in data:
                for field, value in item.items():
                    if not value or (isinstance(value, str) and value.strip() == ""):
                        result["empty_fields"][field] += 1

            # 获取示例数据（前3条）
            result["sample_data"] = data[:3]

            # 检查数据质量问题
            for field, count in result["empty_fields"].items():
                empty_rate = count / result["total_items"]
                if empty_rate > 0.5:
                    result["issues"].append(f"字段 '{field}' 有 {count}/{result['total_items']} 条空数据 ({empty_rate*100:.1f}%)")
                    result["valid"] = False

            if result["total_items"] < 3:
                result["issues"].append(f"数据量过少: 只有 {result['total_items']} 条")

    except FileNotFoundError:
        result["valid"] = False
        result["issues"].append(f"文件不存在: {filepath}")
    except json.JSONDecodeError as e:
        result["valid"] = False
        result["issues"].append(f"JSON 格式错误: {str(e)}")
    except Exception as e:
        result["valid"] = False
        result["issues"].append(f"读取文件失败: {str(e)}")

    return result


@tool
def analyze_data_quality(
    filepath: str,
    output_format: str = "csv"
) -> dict:
    """分析数据质量并生成报告

    Args:
        filepath: 数据文件路径
        output_format: 文件格式 ("csv" 或 "json")

    Returns:
        数据质量分析报告
    """
    if output_format == "csv":
        return validate_csv_data.invoke({"filepath": filepath})
    else:
        return validate_json_data.invoke({"filepath": filepath})


@tool
def diagnose_empty_field(
    html: str,
    field: str,
    selector: str
) -> dict:
    """诊断为什么某个字段提取为空

    Args:
        html: 网页 HTML 内容
        field: 字段名称
        selector: CSS 选择器

    Returns:
        诊断结果
    """
    from bs4 import BeautifulSoup

    result = {
        "field": field,
        "selector": selector,
        "issues": [],
        "suggestions": []
    }

    try:
        soup = BeautifulSoup(html, "lxml")

        # 测试选择器
        elements = soup.select(selector)

        if not elements:
            result["issues"].append(f"选择器 '{selector}' 未找到任何元素")
            result["suggestions"].append("尝试使用更简单的选择器")
            result["suggestions"].append("检查网页结构是否发生变化")
        elif len(elements) == 1:
            elem = elements[0]
            text = elem.get_text(strip=True)
            if not text:
                result["issues"].append(f"找到元素但内容为空")
                result["suggestions"].append("可能是动态加载的内容，需要使用 Playwright")
            else:
                result["content"] = text[:100]
        else:
            result["issues"].append(f"找到 {len(elements)} 个元素（可能不精确）")
            result["suggestions"].append("使用更精确的选择器")

    except Exception as e:
        result["issues"].append(f"解析失败: {str(e)}")

    return result


@tool
def suggest_better_selector(
    html: str,
    field: str,
    current_selector: str
) -> dict:
    """建议更好的选择器

    Args:
        html: 网页 HTML 内容
        field: 字段名称
        current_selector: 当前选择器

    Returns:
        {
            "current": 当前选择器,
            "suggestions": 建议的选择器列表,
            "reason": 原因说明
        }
    """
    from bs4 import BeautifulSoup

    result = {
        "current": current_selector,
        "suggestions": [],
        "reason": ""
    }

    try:
        soup = BeautifulSoup(html, "lxml")

        # 测试当前选择器
        current_elements = soup.select(current_selector)

        if current_elements:
            # 如果当前选择器有效，提供简化建议
            result["reason"] = "当前选择器有效，但可能可以简化"

            # 尝试简化选择器
            simple_selector = current_selector.split(" ")[-1]  # 取最后一个部分
            simple_elements = soup.select(simple_selector)

            if len(simple_elements) == len(current_elements):
                result["suggestions"].append({
                    "selector": simple_selector,
                    "reason": f"简化后的选择器（匹配相同数量: {len(simple_elements)}）"
                })
        else:
            result["reason"] = "当前选择器无效，建议替代方案"

            # 尝试通过 class 名称匹配
            field_var_name = to_valid_var_name(field)
            class_candidates = [
                f".{field_var_name}",
                f".{field_var_name}_num",
                f".{field}",
            ]

            for candidate in class_candidates:
                elements = soup.select(candidate)
                if elements:
                    result["suggestions"].append({
                        "selector": candidate,
                        "reason": f"找到 {len(elements)} 个匹配元素"
                    })

    except Exception as e:
        result["reason"] = f"分析失败: {str(e)}"

    return result
