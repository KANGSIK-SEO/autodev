# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-12-12T16:42:50.011830Z
# Approach: agent 디렉토리 스타일에 맞춰 add(a, b) 함수를 정의하고 기본 테스트 케이스를 포함한다.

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

def read_issue(issue_number):
    """GitHub 이슈 번호로 이슈 내용 읽기"""
    url = f"https://api.github.com/repos/{REPO}/issues/{issue_number}"
    resp = requests.get(url, headers=HEADERS)
    resp.raise_for_status()
    return resp.json()


# ── 2. 코드 생성 ─────────────────────────────────────────────────────────────

def add(a, b):
    """두 수를 더하는 함수"""
    return a + b


# ── 3. 테스트 케이스 ─────────────────────────────────────────────────────────

def test_add():
    """add 함수 기본 테스트"""
    assert add(1, 2) == 3
    assert add(0, 0) == 0
    assert add(-1, 1) == 0
    assert add(1.5, 2.5) == 4.0
    print("✓ add 함수 테스트 통과")


# ── 4. 메인 실행 ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    test_add()