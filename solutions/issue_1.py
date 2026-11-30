# Auto-generated for issue #2: 테스트: 합계를 구하는 sum_range 함수 (메모리 50MB 제한)
# Generated: 2026-11-30T13:38:21.862409Z
# Approach: Use the O(1) arithmetic series formula n*(n+1)//2 to compute the sum without iteration, ensuring constant memory usage well below the 50MB limit.

import sys

def sum_range(n):
    """1부터 n까지의 합을 O(1) 산술 급수 공식으로 계산"""
    if n < 1:
        return 0
    return n * (n + 1) // 2

if __name__ == "__main__":
    if len(sys.argv) > 1:
        n = int(sys.argv[1])
    else:
        n = 1000000
    result = sum_range(n)
    print(f"sum_range({n}) = {result}")