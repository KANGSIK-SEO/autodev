# Auto-generated for issue #2: 테스트: 합계를 구하는 sum_range 함수 (메모리 50MB 제한)
# Generated: 2026-12-02T04:53:27.208562Z
# Approach: Use a simple iterative loop to accumulate the sum from 1 to n, avoiding large intermediate data structures to stay well within the 50MB memory limit.

import sys
import tracemalloc
import pytest


def sum_range(n: int) -> int:
    """1부터 n까지의 합을 반복문으로 계산"""
    total = 0
    for i in range(1, n + 1):
        total += i
    return total


if __name__ == "__main__":
    tracemalloc.start()
    n = 1000000
    result = sum_range(n)
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"sum_range({n}) = {result}")
    print(f"peak memory: {peak / 1024 / 1024:.2f} MB")
    if peak > 50 * 1024 * 1024:
        print("ERROR: memory limit exceeded")
        sys.exit(1)
    else:
        print("OK: within 50MB limit")