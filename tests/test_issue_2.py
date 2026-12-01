from solutions import issue_2 as solution

def test_sum_range_zero():
    assert solution.sum_range(0) == 0

def test_sum_range_one():
    assert solution.sum_range(1) == 1

def test_sum_range_ten():
    assert solution.sum_range(10) == 55

def test_sum_range_million():
    assert solution.sum_range(1000000) == 500000500000