#!/usr/bin/env python3
"""Run scraper agent with Douban movie task"""
import sys
sys.path.insert(0, '/Users/chenxing/projects/test/lc-deepagents')

from scraper_agent.main import create_scraper_agent, print_streaming_response

# Create agent
agent = create_scraper_agent()

# User's request
user_message = "爬取 https://movie.douban.com/top250 这个链接下的所有电影数据, 保存到db_movie.json 文件中"

# Run with streaming output
print_streaming_response(agent, user_message)
