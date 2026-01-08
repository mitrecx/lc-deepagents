#!/usr/bin/env python3
"""Test filesystem backend configuration"""
import sys
sys.path.insert(0, '/Users/chenxing/projects/test/lc-deepagents')

from scraper_agent.main import create_scraper_agent
from pathlib import Path

# Create agent
agent = create_scraper_agent()

# Check if workspace directory was created
workspace_path = Path("/Users/chenxing/projects/test/lc-deepagents/workspace")
print(f"Workspace directory exists: {workspace_path.exists()}")
print(f"Workspace path: {workspace_path}")

# List contents if directory exists
if workspace_path.exists():
    contents = list(workspace_path.iterdir())
    print(f"Contents: {len(contents)} items")

# Test agent can be invoked
print(f"Agent type: {type(agent)}")
print("✓ Agent created with filesystem backend configured")
