# Auto-generated for issue #1: 테스트: 두 수를 더하는 add 함수 추가
# Generated: 2026-12-09T11:04:34.514069Z
# Approach: Implement a simple add(a, b) function in the agent directory style with basic unit tests.

import os
import json
import time
import subprocess
import requests
from datetime import datetime
from pathlib import Path

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
REPO = os.environ.get("GITHUB_REPO", "KANGSIK-SEO/autodev")

HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json",
}


def add(a, b):
    """두 수를 더하는 함수"""
    return a + b


def run_tests():
    """기본 단위 테스트 실행"""
    import unittest

    class TestAddFunction(unittest.TestCase):
        def test_add_positive(self):
            self.assertEqual(add(2, 3), 5)

        def test_add_negative(self):
            self.assertEqual(add(-1, -1), -2)

        def test_add_mixed(self):
            self.assertEqual(add(-1, 1), 0)

        def test_add_float(self):
            self.assertAlmostEqual(add(1.5, 2.5), 4.0)

    suite = unittest.TestLoader().loadTestsFromTestCase(TestAddFunction)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


if __name__ == "__main__":
    print("Running add function tests...")
    success = run_tests()
    if success:
        print("All tests passed!")
    else:
        print("Some tests failed!")
        exit(1)