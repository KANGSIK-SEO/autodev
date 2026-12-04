# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-12-04T14:33:42.800459Z
# Approach: agent 디렉토리 스타일에 맞춰 두 수를 더하는 add(a, b) 함수를 정의하고, 타입 힌트와 간단한 docstring을 추가한다.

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
    """두 수를 더한 결과를 반환한다.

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
    assert result == 8, f"Expected 8, got {result}"
    print("테스트 통과")