# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-12-10T16:36:58.871938Z
# Approach: Create a simple add(a, b) function in the solutions directory following the agent/ directory style, with basic type hints and a docstring.

from typing import Union

def add(a: Union[int, float], b: Union[int, float]) -> Union[int, float]:
    """두 수를 더한 결과를 반환합니다.

    Args:
        a: 첫 번째 숫자
        b: 두 번째 숫자

    Returns:
        a와 b의 합
    """
    return a + b