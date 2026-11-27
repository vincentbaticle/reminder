from math import comb, sqrt

Z_95 = 1.96


# Good: unbiased estimator of pass@k, at least one success among k tries drawn from the n runs
def pass_at_k(n: int, c: int, k: int) -> float:
    if n - c < k:
        return 1.0
    return 1 - comb(n - c, k) / comb(n, k)


# Good: pass^k, the k tries drawn from the n runs all succeed
def pass_hat_k(n: int, c: int, k: int) -> float:
    return comb(c, k) / comb(n, k)


# Good: 95% Wilson interval, honest even with few runs or 10 out of 10
def wilson_interval(c: int, n: int, z: float = Z_95) -> tuple[float, float]:
    p = c / n
    denominator = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denominator
    margin = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return max(0.0, centre - margin), min(1.0, centre + margin)


# Example: two prompt versions, 10 runs each on the same case
if __name__ == "__main__":
    for name, successes in {"prompt v1": 9, "prompt v2": 10}.items():
        low, high = wilson_interval(successes, 10)
        print(
            f"{name}: {successes}/10  pass@3={pass_at_k(10, successes, 3):.2f}"
            f"  pass^3={pass_hat_k(10, successes, 3):.2f}  CI95=[{low:.2f}, {high:.2f}]"
        )
