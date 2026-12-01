# Auto-generated for issue #2: 테스트: 합계를 구하는 sum_range 함수 (메모리 50MB 제한)
# Generated: 2026-12-01T07:12:06.278254Z
# Approach: Implement sum_range(n) using the arithmetic series formula n*(n+1)//2 to compute the sum in O(1) time and O(1) memory, ensuring memory usage stays well below 50MB for any n.

import os
import sys
import resource
import pytest

def sum_range(n: int) -> int:
    """1부터 n까지의 합을 산술 급수 공식으로 O(1) 시간, O(1) 메모리로 계산."""
    if n < 0:
        raise ValueError("n must be non-negative")
    return n * (n + 1) // 2

def get_memory_usage_mb() -> float:
    """현재 프로세스의 최대 RSS를 MB 단위로 반환."""
    usage = resource.getrusage(resource.RUSAGE_SELF)
    return usage.ru_maxrss / 1024.0  # Linux에서 ru_maxrss는 KB 단위

def check_memory_limit(limit_mb: int = 50) -> bool:
    """메모리 사용량이 제한 이내인지 확인."""
    current = get_memory_usage_mb()
    return current <= limit_mb

if __name__ == "__main__":
    # 실제 작업 수행 - 메모리 제한 내에서 실행
    test_values = [0, 1, 10, 1000000]
    for n in test_values:
        result = sum_range(n)
        print(f"sum_range({n}) = {result}")
    
    # 메모리 검증
    if check_memory_limit(50):
        print("메모리 제한 통과")
    else:
        print(f"메모리 제한 초과: {get_memory_usage_mb():.1f}MB")
        sys.exit(1)

# ── 테스트 ─────────────────────────────────────────────────────────────────────

def test_sum_range_zero():
    assert sum_range(0) == 0

def test_sum_range_one():
    assert sum_range(1) == 1

def test_sum_range_ten():
    assert sum_range(10) == 55

def test_sum_range_large():
    assert sum_range(1000000) == 500000500000

def test_memory_under_limit():
    # 함수 호출 후 메모리 확인
    sum_range(1000000)
    assert check_memory_limit(50), f"메모리 초과: {get_memory_usage_mb():.1f}MB"