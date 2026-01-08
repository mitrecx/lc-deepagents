"""
网页获取和分析工具
"""

import os
import re
from typing import Optional
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup
from langchain_core.tools import tool


@tool
def fetch_page(url: str, timeout: int = 10, headers: Optional[dict] = None) -> str:
    """获取网页内容 (使用 requests)

    Args:
        url: 目标网址
        timeout: 请求超时时间（秒）
        headers: 自定义请求头

    Returns:
        网页 HTML 内容或错误信息
    """
    default_headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    if headers:
        default_headers.update(headers)

    try:
        response = requests.get(url, timeout=timeout, headers=default_headers)
        response.raise_for_status()
        response.encoding = response.apparent_encoding
        return response.text
    except requests.RequestException as e:
        return f"请求失败: {str(e)}"


@tool
def fetch_page_with_browser(url: str, timeout: int = 30000) -> dict:
    """使用浏览器获取网页内容 (处理 JavaScript 渲染)

    注意: 需要先安装 playwright: uv add playwright && playwright install

    Args:
        url: 目标网址
        timeout: 超时时间（毫秒）

    Returns:
        {
            "html": "网页内容",
            "screenshot": "截图路径（可选）",
            "error": "错误信息（如果有）"
        }
    """
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, timeout=timeout)
            # 等待页面加载完成
            page.wait_for_load_state("networkidle")
            html = page.content()
            browser.close()

        return {"html": html, "error": None}
    except ImportError:
        return {
            "html": None,
            "error": "playwright 未安装，请运行: uv add playwright && playwright install"
        }
    except Exception as e:
        return {"html": None, "error": str(e)}


@tool
def analyze_page_structure(html: str) -> dict:
    """分析网页结构，识别关键元素

    Args:
        html: 网页 HTML 内容

    Returns:
        {
            "title": "页面标题",
            "headings": ["h1", "h2", ...],
            "lists": ["列表项"],
            "tables": ["表格信息"],
            "links": ["链接信息"],
            "images": ["图片信息"],
            "forms": ["表单信息"],
            "scripts": "是否包含大量脚本",
            "potential_data_containers": ["可能包含数据的容器"]
        }
    """
    soup = BeautifulSoup(html, "lxml")

    result = {
        "title": soup.title.string if soup.title else "",
        "headings": [],
        "lists": [],
        "tables": [],
        "links": [],
        "images": [],
        "forms": [],
        "scripts": len(soup.find_all("script")),
        "potential_data_containers": [],
    }

    # 分析标题
    for level in [1, 2, 3]:
        headings = soup.find_all(f"h{level}")
        if headings:
            result["headings"].append({
                "level": f"h{level}",
                "count": len(headings),
                "examples": [h.get_text(strip=True)[:50] for h in headings[:3]]
            })

    # 分析列表
    for ul in soup.find_all("ul", limit=10):
        items = [li.get_text(strip=True)[:30] for li in ul.find_all("li", limit=3)]
        if items:
            result["lists"].append({"items": items, "class": ul.get("class")})

    # 分析表格
    for table in soup.find_all("table", limit=5):
        headers = [th.get_text(strip=True) for th in table.find_all("th")[:5]]
        rows = len(table.find_all("tr"))
        result["tables"].append({"headers": headers, "rows": rows})

    # 分析链接
    links = soup.find_all("a", href=True, limit=20)
    result["links"] = {
        "count": len(links),
        "examples": [a.get_text(strip=True)[:30] for a in links[:5]]
    }

    # 分析图片
    imgs = soup.find_all("img", src=True, limit=10)
    result["images"] = {
        "count": len(imgs),
        "examples": [img.get("src", "")[:50] for img in imgs[:3]]
    }

    # 分析表单
    for form in soup.find_all("form", limit=3):
        inputs = [inp.get("name") for inp in form.find_all("input") if inp.get("name")]
        result["forms"].append({"action": form.get("action"), "inputs": inputs})

    # 识别可能的数据容器
    common_data_classes = ["item", "card", "post", "article", "product", "entry", "row"]
    for class_name in common_data_classes:
        elements = soup.find_all(class_=re.compile(class_name, re.I))
        if elements:
            result["potential_data_containers"].append({
                "pattern": class_name,
                "count": len(elements),
                "tag": elements[0].name if elements else ""
            })

    return result


@tool
def detect_content_type(url: str) -> dict:
    """检测网站内容类型

    Args:
        url: 目标网址

    Returns:
        {
            "is_static": True/False,
            "has_captcha": True/False,
            "requires_login": True/False,
            "recommended_framework": "requests/playwright/scrapy"
        }
    """
    try:
        response = requests.get(url, timeout=10, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
        html = response.text
        soup = BeautifulSoup(html, "lxml")

        # 检测是否需要 JavaScript 渲染
        has_react = "react" in html.lower() or "data-reactroot" in html.lower()
        has_vue = "vue" in html.lower() and "mounted" in html.lower()
        has_angular = "ng-app" in html or "ng-controller" in html
        script_count = len(soup.find_all("script"))

        is_static = not (has_react or has_vue or has_angular or script_count > 15)

        # 检测验证码
        has_captcha = bool(soup.find_all(class_=re.compile(r"captcha|recaptcha", re.I)))

        # 检测登录
        has_login = bool(soup.find("input", {"type": "password"}))

        # 推荐框架
        if is_static:
            recommended = "requests"
        else:
            recommended = "playwright"

        return {
            "is_static": is_static,
            "has_captcha": has_captcha,
            "requires_login": has_login,
            "recommended_framework": recommended,
            "analysis": {
                "has_react": has_react,
                "has_vue": has_vue,
                "has_angular": has_angular,
                "script_count": script_count
            }
        }
    except Exception as e:
        return {
            "is_static": True,
            "has_captcha": False,
            "requires_login": False,
            "recommended_framework": "requests",
            "error": str(e)
        }


@tool
def check_robots_txt(url: str) -> dict:
    """检查 robots.txt 是否允许爬取

    Args:
        url: 目标网址

    Returns:
        {
            "allowed": True/False,
            "crawl_delay": 延迟时间,
            "sitemap": sitemap 地址
        }
    """
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"

    rp = RobotFileParser()
    rp.set_url(robots_url)

    try:
        rp.read()
        allowed = rp.can_fetch("*", url)
        return {
            "allowed": allowed,
            "crawl_delay": rp.crawl_delay("*"),
            "sitemap": rp.site_maps()
        }
    except Exception as e:
        # 无法获取 robots.txt，假定允许
        return {
            "allowed": True,
            "crawl_delay": None,
            "sitemap": None,
            "error": str(e)
        }
