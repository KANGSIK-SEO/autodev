# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-11-30T13:21:40.227445Z
# Approach: agent 디렉토리 코딩 에이전트 스타일에 맞춰 add(a, b) 함수를 정의하고, 타입 힌트와 간단한 docstring을 포함한 단일 파일로 작성한다.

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

def add(a: float, b: float) -> float:
    """두 수를 더한 결과를 반환한다.

    Args:
        a: 첫 번째 숫자
        b: 두 번째 숫자

    Returns:
        a와 b의 합
    """
    return a + b