"""Read an A/B test result: sample ratio, confidence interval per week, guardrail."""

from math import sqrt
from statistics import NormalDist

Z_95 = NormalDist().inv_cdf(0.975)
GUARDRAIL_MAX_INCREASE = 0.005


# Bien : le déséquilibre d'échantillon est vérifié avant de lire l'effet
def srm_p_value(n_a: int, n_b: int, expected_share_a: float = 0.5) -> float:
    """Return the p-value of a chi-squared test (1 degree of freedom) on the group sizes."""
    total = n_a + n_b
    expected_a = total * expected_share_a
    z = (n_a - expected_a) / sqrt(total * expected_share_a * (1 - expected_share_a))
    return 2 * (1 - NormalDist().cdf(abs(z)))


# Bien : un écart avec son intervalle à 95 %, pas un pourcentage seul
def diff_with_ci(n_a: int, x_a: int, n_b: int, x_b: int) -> tuple[float, float, float]:
    """Return the difference B minus A in points, with its 95% confidence interval."""
    p_a, p_b = x_a / n_a, x_b / n_b
    se = sqrt(p_a * (1 - p_a) / n_a + p_b * (1 - p_b) / n_b)
    diff = p_b - p_a
    return 100 * diff, 100 * (diff - Z_95 * se), 100 * (diff + Z_95 * se)


# Bien : chaque semaine est lue à part, pour repérer un effet de nouveauté
def report() -> None:
    """Print the checks in the order they must be read."""
    n_a, n_b = 20_000, 20_150
    print(f"répartition : p = {srm_p_value(n_a, n_b):.2f}")
    weeks = {"semaine 1": (3_980, 4_513), "semaine 2": (4_020, 4_191)}
    for label, (x_a, x_b) in weeks.items():
        diff, low, high = diff_with_ci(n_a, x_a, n_b, x_b)
        print(f"{label} : {diff:+.2f} points, intervalle {low:+.2f} à {high:+.2f}")
    diff, low, high = diff_with_ci(n_a, 600, n_b, 665)
    ok = high / 100 <= GUARDRAIL_MAX_INCREASE
    print(f"garde-fou notifications : {diff:+.2f} points, borne haute {high:+.2f}, ok={ok}")


if __name__ == "__main__":
    report()
