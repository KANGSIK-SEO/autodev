# Auto-generated for issue #2: 테스트: 합계를 구하는 sum_range 함수 (메모리 50MB 제한)
# Generated: 2026-11-30T16:02:35.554762Z
# Approach: Implement sum_range using the arithmetic series formula n*(n+1)//2 to achieve O(1) time and O(1) memory without iteration.

import sys
import resource

def sum_range(n: int) -> int:
    """1부터 n까지의 합을 산술 급수 공식으로 O(1) 시간, O(1) 메모리로 계산."""
    if n < 0:
        raise ValueError("n must be non-negative")
    return n * (n + 1) // 2

if __name__ == "__main__":
    # 메모리 제한 확인 (50MB)
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    if soft != resource.RLIM_INFINITY and soft < 50 * 1024 * 1024:
        print(f"Warning: memory limit {soft} bytes is below 50MB", file=sys.stderr)

    if len(sys.argv) > 1:
        try:
            n = int(sys.argv[1])
        except ValueError:
            print("Usage: python issue_2.py <n>", file=sys.stderr)
            sys.exit(1)
    else:
        n = 1000000

    result = sum_range(n)
    print(result)