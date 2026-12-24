# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-12-24T08:31:54.169879Z
# Approach: agent 디렉토리 스타일에 맞춰 두 숫자를 더하는 add(a, b) 함수를 정의하고, 타입 힌트와 간단한 docstring을 포함하여 작성한다.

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


# ── 1. 이슈 읽기 ─────────────────────────────────────────────────────────────

def read_issue(issue_number: int) -> dict:
    """GitHub API로 이슈 상세 정보를 가져온다."""
    url = f"https://api.github.com/repos/{REPO}/issues/{issue_number}"
    resp = requests.get(url, headers=HEADERS)
    resp.raise_for_status()
    return resp.json()


# ── 2. add 함수 정의 ─────────────────────────────────────────────────────────

def add(a: float, b: float) -> float:
    """두 숫자를 더한 결과를 반환한다.

    Args:
        a: 첫 번째 숫자
        b: 두 번째 숫자

    Returns:
        a와 b의 합
    """
    return a + b


# ── 3. 자가 검증 ─────────────────────────────────────────────────────────────

def verify_add() -> bool:
    """add 함수의 동작을 간단한 테스트로 검증한다."""
    test_cases = [
        (1, 2, 3),
        (0, 0, 0),
        (-1, 1, 0),
        (1.5, 2.5, 4.0),
    ]
    for x, y, expected in test_cases:
        result = add(x, y)
        if result != expected:
            print(f"FAIL: add({x}, {y}) = {result}, expected {expected}")
            return False
    print("add 함수 검증 통과")
    return True


# ── 4. 메인 실행 ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    verify_add()