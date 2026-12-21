# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-12-21T19:43:41.547066Z
# Approach: agent/ 디렉토리 스타일에 맞춰 add(a, b) 함수를 정의하고 기본 테스트 케이스를 포함한 Python 파일을 생성한다.

import os
import sys
from pathlib import Path

def add(a, b):
    """두 수를 더하는 함수"""
    return a + b

def run_tests():
    """기본 테스트 케이스"""
    assert add(1, 2) == 3, "add(1, 2) should be 3"
    assert add(-1, 1) == 0, "add(-1, 1) should be 0"
    assert add(0, 0) == 0, "add(0, 0) should be 0"
    assert add(1.5, 2.5) == 4.0, "add(1.5, 2.5) should be 4.0"
    print("All tests passed!")
    return True

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)