# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-12-02T04:53:21.875956Z
# Approach: Implement a simple add(a, b) function that returns the sum of two numbers, following the agent directory style with a docstring and type hints.

"""
두 수를 더하는 add 함수
"""

from typing import Union


def add(a: Union[int, float], b: Union[int, float]) -> Union[int, float]:
    """두 숫자를 더한 결과를 반환한다.

    Args:
        a: 첫 번째 숫자
        b: 두 번째 숫자

    Returns:
        a와 b의 합
    """
    return a + b