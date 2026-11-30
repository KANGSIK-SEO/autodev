import pytest
from solutions import issue_2 as solution


def test_sum_range_1():
    assert solution.sum_range(1) == 1


def test_sum_range_100():
    assert solution.sum_range(100) == 5050


def test_sum_range_1000000():
    assert solution.sum_range(1000000) == 500000500000