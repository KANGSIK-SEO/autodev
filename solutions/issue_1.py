# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-12-17T16:50:15.831529Z
# Approach: agent 디렉토리 스타일에 맞춰 add(a, b) 함수를 정의하고 기본 docstring을 포함한 Python 파일을 생성한다.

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
    """두 수를 더한 결과를 반환한다."""
    return a + b