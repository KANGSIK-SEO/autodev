import pytest
from solutions import issue_2 as solution

def test_sum_range_1():
    assert solution.sum_range(1) == 1

def test_sum_range_10():
    assert solution.sum_range(10) == 55

def test_sum_range_1000000():
    assert solution.sum_range(1000000) == 500000500000

def test_sum_range_0():
    assert solution.sum_range(0) == 0