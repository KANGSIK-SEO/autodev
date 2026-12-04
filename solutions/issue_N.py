# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-12-04T05:48:09.115810Z
# Approach: Implement a simple add(a, b) function that returns the sum of two numbers, following the agent directory style.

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


def add(a, b):
    """두 수를 더하는 함수"""
    return a + b


if __name__ == "__main__":
    result = add(3, 5)
    print(f"add(3, 5) = {result}")
    assert result == 8, "테스트 실패: 3 + 5 는 8 이어야 합니다"
    print("테스트 통과")