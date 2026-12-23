# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-12-23T21:30:15.727076Z
# Approach: Implement a simple add(a, b) function in Python following the agent directory style.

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
    print(add(3, 5))
    print(add(-1, 1))
    print(add(0, 0))