# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-12-23T02:01:01.729730Z
# Approach: agent 디렉토리 스타일에 맞춰 두 숫자를 더하는 add(a, b) 함수를 구현하고 기본 테스트 케이스를 포함한다.

import os
import sys
import json
import time
import subprocess
import requests
from datetime import datetime
from pathlib import Path

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
UPSTAGE_API_KEY = os.environ.get("UPSTAGE_API_KEY", "")
REPO = os.environ.get("GITHUB_REPO", "KANGSIK-SEO/autodev")

HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json",
}


def add(a, b):
    """두 수를 더하는 함수"""
    return a + b


def run_tests():
    """기본 테스트 케이스 실행"""
    tests = [
        (1, 2, 3),
        (0, 0, 0),
        (-1, 1, 0),
        (1.5, 2.5, 4.0),
        (-5, -3, -8),
    ]
    passed = 0
    failed = 0
    for a, b, expected in tests:
        result = add(a, b)
        if result == expected:
            passed += 1
            print(f"PASS: add({a}, {b}) = {result}")
        else:
            failed += 1
            print(f"FAIL: add({a}, {b}) = {result}, expected {expected}")
    print(f"\n결과: {passed} 통과, {failed} 실패")
    return failed == 0


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)