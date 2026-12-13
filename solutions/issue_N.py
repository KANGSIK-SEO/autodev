# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-12-13T22:42:56.985611Z
# Approach: agent/ 디렉토리 스타일에 맞춰 두 숫자를 더하는 add(a, b) 함수를 작성하고 간단한 테스트 코드를 포함한다.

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


def test_add():
    """add 함수 테스트"""
    assert add(2, 3) == 5
    assert add(-1, 1) == 0
    assert add(0, 0) == 0
    assert add(1.5, 2.5) == 4.0
    print("All tests passed!")


if __name__ == "__main__":
    test_add()