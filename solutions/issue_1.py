# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-12-01T07:11:51.579186Z
# Approach: Implement a simple add(a, b) function in agent/ style and save to solutions/issue_1.py.

import os
import sys
from pathlib import Path

def add(a, b):
    """두 수를 더하는 함수"""
    return a + b

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python solutions/issue_1.py <num1> <num2>")
        sys.exit(1)
    try:
        num1 = float(sys.argv[1])
        num2 = float(sys.argv[2])
    except ValueError:
        print("Error: Both arguments must be numbers")
        sys.exit(1)
    result = add(num1, num2)
    print(f"add({num1}, {num2}) = {result}")