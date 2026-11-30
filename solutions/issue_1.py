# Auto-generated for issue #2: 테스트: 합계를 구하는 sum_range 함수 (메모리 50MB 제한)
# Generated: 2026-11-30T13:49:35.499754Z
# Approach: Implement sum_range(n) using the arithmetic formula n*(n+1)//2 to achieve O(1) time and O(1) memory, ensuring memory usage stays well below 50MB for any n.

import os
import sys
import resource


def sum_range(n: int) -> int:
    """1부터 n까지의 합을 산술 공식으로 O(1) 시간, O(1) 메모리로 계산."""
    if n < 0:
        raise ValueError("n must be non-negative")
    return n * (n + 1) // 2


def check_memory_limit(mb: int = 50) -> bool:
    """현재 프로세스의 메모리 사용량이 mb 미만인지 확인."""
    usage_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    usage_mb = usage_kb / 1024.0
    return usage_mb < mb


if __name__ == "__main__":
    n = 1000000000
    result = sum_range(n)
    print(f"sum_range({n}) = {result}")

    if check_memory_limit(50):
        print("메모리 사용량 50MB 미만 — 임계치 통과")
    else:
        print("메모리 사용량 50MB 초과 — 임계치 실패")
        sys.exit(1)