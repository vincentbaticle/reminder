"""The A/B reading flags a sample ratio mismatch, a fading effect and an unsafe guardrail."""

import pytest
from ab_read import GUARDRAIL_MAX_INCREASE, diff_with_ci, srm_p_value

N_A, N_B = 20_000, 20_150


# Good: 20,000 against 20,150 is consistent with a 50/50 draw, 20,000 against 21,000 is not
def test_sample_ratio_check() -> None:
    assert srm_p_value(N_A, N_B) == pytest.approx(0.45, abs=0.01)
    assert srm_p_value(20_000, 21_000) < 0.001


# Good: the week 1 interval excludes 0, the week 2 one contains it, the effect has faded
def test_effect_fades_from_week_one_to_week_two() -> None:
    _, low_week_1, _ = diff_with_ci(N_A, 3_980, N_B, 4_513)
    diff_week_2, low_week_2, high_week_2 = diff_with_ci(N_A, 4_020, N_B, 4_191)
    assert low_week_1 > 0
    assert low_week_2 < 0 < high_week_2
    assert diff_week_2 == pytest.approx(0.70, abs=0.01)


# Good: the estimate is within the threshold, but the upper bound exceeds it, so the guardrail is not reassuring
def test_guardrail_upper_bound_breaks_the_threshold() -> None:
    diff, _, high = diff_with_ci(N_A, 600, N_B, 665)
    assert diff / 100 < GUARDRAIL_MAX_INCREASE < high / 100
