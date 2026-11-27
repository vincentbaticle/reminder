import pytest
from eval_stats import pass_at_k, pass_hat_k, wilson_interval


# Good: values that can be computed by hand
def test_pass_at_1_is_the_success_rate():
    assert pass_at_k(10, 7, 1) == pytest.approx(0.7)


def test_pass_hat_1_is_the_success_rate_too():
    assert pass_hat_k(10, 7, 1) == pytest.approx(0.7)


def test_more_tries_help_pass_at_k_and_hurt_pass_hat_k():
    assert pass_at_k(10, 7, 3) > 0.7 > pass_hat_k(10, 7, 3)


def test_ten_out_of_ten_is_not_a_proof_of_one_hundred_percent():
    low, high = wilson_interval(10, 10)
    assert high == 1.0
    assert low < 0.75
