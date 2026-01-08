#!/usr/bin/env python3
"""
豆瓣电影Top250爬虫，爬取电影名称、评分、评价人数、导演、主演、年份、国家/地区、类型、电影简介和详情页链接

Generated: 2026-01-08 08:20:03
Target: https://movie.douban.com/top250
"""

import time
import csv
import json
from pathlib import Path
from typing import List, Dict

import requests
from bs4 import BeautifulSoup


# 配置
TARGET_URL = "https://movie.douban.com/top250"
OUTPUT_FILE = "output.csv"
DELAY = 2.0  # 请求延迟（秒）
MAX_PAGES = 10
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
    container_selector = ".grid_view li"
    elements = soup.select(container_selector)

    for elem in elements:
        item = {}
        try:
            电影名称_elem = elem.select_one(".title")
            item["电影名称"] = 电影名称_elem.get_text(strip=True) if 电影名称_elem else ""
        except Exception as e:
            item["电影名称"] = ""
            print(f"提取 电影名称 失败: {e}")
        try:
            评分_elem = elem.select_one(".rating_num")
            item["评分"] = 评分_elem.get_text(strip=True) if 评分_elem else ""
        except Exception as e:
            item["评分"] = ""
            print(f"提取 评分 失败: {e}")
        try:
            评价人数_elem = elem.select_one(".star span:last-child")
            item["评价人数"] = 评价人数_elem.get_text(strip=True) if 评价人数_elem else ""
        except Exception as e:
            item["评价人数"] = ""
            print(f"提取 评价人数 失败: {e}")
        try:
            其他信息_elem = elem.select_one(".bd p:first-child")
            item["其他信息"] = 其他信息_elem.get_text(strip=True) if 其他信息_elem else ""
        except Exception as e:
            item["其他信息"] = ""
            print(f"提取 其他信息 失败: {e}")
        try:
            电影简介_elem = elem.select_one(".quote .inq")
            item["电影简介"] = 电影简介_elem.get_text(strip=True) if 电影简介_elem else ""
        except Exception as e:
            item["电影简介"] = ""
            print(f"提取 电影简介 失败: {e}")
        try:
            详情页链接_elem = elem.select_one(".hd a")
            item["详情页链接"] = 详情页链接_elem.get_text(strip=True) if 详情页链接_elem else ""
        except Exception as e:
            item["详情页链接"] = ""
            print(f"提取 详情页链接 失败: {e}")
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


def get_next_page_url(soup: BeautifulSoup, current_url: str) -> str:
    """获取下一页的 URL

    支持多种方式查找下一页链接：
    1. 使用指定的选择器
    2. 查找包含"下一页"、"next"等文字的链接
    """
    from urllib.parse import urljoin

    # 方法1：使用指定的选择器
    next_selector = ".next a"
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
def main():
    """主函数"""
    all_data = []
    current_url = TARGET_URL
    page = 1

    print(f"开始爬取: {TARGET_URL}")
    while current_url:
        print(f"正在爬取第 {page} 页: {current_url}")

        html = fetch_page(current_url)
        if not html:
            print(f"第 {page} 页获取失败")
            break

        items = parse_item(html)
        print(f"第 {page} 页找到 {len(items)} 条数据")
        all_data.extend(items)
        # 获取下一页
        if MAX_PAGES and page >= MAX_PAGES:
            print(f"已达到最大页数限制: {MAX_PAGES}")
            break

        soup = BeautifulSoup(html, "lxml")
        current_url = get_next_page_url(soup, current_url)
        page += 1

        if current_url:
            time.sleep(DELAY)

    # 保存数据
    save_to_csv(all_data, OUTPUT_FILE)


if __name__ == "__main__":
    main()