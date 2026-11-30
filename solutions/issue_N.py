# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-11-30T16:02:35.225144Z
# Approach: agent/ 디렉토리 스타일에 맞춰 두 숫자를 더하는 add(a, b) 함수를 구현하고 기본 테스트 케이스를 포함한다.

import os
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
    ]
    passed = 0
    for a, b, expected in tests:
        result = add(a, b)
        if result == expected:
            passed += 1
        else:
            print(f"FAIL: add({a}, {b}) = {result}, expected {expected}")
    print(f"Tests passed: {passed}/{len(tests)}")
    return passed == len(tests)


if __name__ == "__main__":
    success = run_tests()
    exit(0 if success else 1)