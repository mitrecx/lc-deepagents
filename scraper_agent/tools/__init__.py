"""
工具模块
"""

from .web_tools import (
    fetch_page,
    fetch_page_with_browser,
    analyze_page_structure,
    check_robots_txt,
    detect_content_type,
)
from .code_tools import (
    generate_scraper_code,
    save_scraper_file,
    generate_requirements_txt,
    generate_run_command,
    validate_python_code,
    test_run_scraper,
    fix_code_syntax,
    validate_csv_data,
    validate_json_data,
    analyze_data_quality,
    diagnose_empty_field,
    suggest_better_selector,
)
from .selector_tools import (
    suggest_selectors,
    validate_selector,
    extract_sample_data,
    find_list_container,
    generate_xpath_by_text,
)

__all__ = [
    # web_tools
    "fetch_page",
    "fetch_page_with_browser",
    "analyze_page_structure",
    "check_robots_txt",
    "detect_content_type",
    # code_tools
    "generate_scraper_code",
    "save_scraper_file",
    "generate_requirements_txt",
    "generate_run_command",
    "validate_python_code",
    "test_run_scraper",
    "fix_code_syntax",
    "validate_csv_data",
    "validate_json_data",
    "analyze_data_quality",
    "diagnose_empty_field",
    "suggest_better_selector",
    # selector_tools
    "suggest_selectors",
    "validate_selector",
    "extract_sample_data",
    "find_list_container",
    "generate_xpath_by_text",
]
