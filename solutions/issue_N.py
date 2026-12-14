# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-12-14T10:35:05.556499Z
# Approach: Implement a simple add(a, b) function in Python following the agent directory style with basic docstring and type hints.

import os
import json
import time
import subprocess
import requests
from datetime import datetime
from pathlib import Path

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
REPO = os.environ.get("GITHUB_REPO", "KANGSIK-SEO/autodev")

HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json",
}


def add(a: float, b: float) -> float:
    """두 수를 더하는 함수.

    Args:
        a: 첫 번째 숫자
        b: 두 번째 숫자

    Returns:
        a와 b의 합
    """
    return a + b


if __name__ == "__main__":
    result = add(3, 5)
    print(f"add(3, 5) = {result}")