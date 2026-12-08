import pytest
from solutions import issue_1 as solution

def test_add_positive_integers():
    assert solution.add(1, 2) == 3

def test_add_negative_and_positive():
    assert solution.add(-1, 1) == 0

def test_add_zeros():
    assert solution.add(0, 0) == 0

def test_add_floats():
    assert solution.add(1.5, 2.5) == 4.0