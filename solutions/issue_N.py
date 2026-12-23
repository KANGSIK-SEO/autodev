# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-12-23T16:29:40.057811Z
# Approach: agent/ 디렉토리 스타일에 맞춰 두 숫자를 더하는 add(a, b) 함수를 구현하고 간단한 테스트 코드를 포함한다.

import os
import sys
import unittest
from pathlib import Path

def add(a, b):
    """두 수를 더하는 함수"""
    return a + b

class TestAddFunction(unittest.TestCase):
    def test_add_integers(self):
        self.assertEqual(add(2, 3), 5)
        self.assertEqual(add(-1, 1), 0)
        self.assertEqual(add(0, 0), 0)

    def test_add_floats(self):
        self.assertAlmostEqual(add(1.5, 2.5), 4.0)
        self.assertAlmostEqual(add(-1.5, 1.5), 0.0)

    def test_add_mixed(self):
        self.assertEqual(add(2, 3.5), 5.5)
        self.assertEqual(add(-2, 3), 1)

if __name__ == "__main__":
    unittest.main()