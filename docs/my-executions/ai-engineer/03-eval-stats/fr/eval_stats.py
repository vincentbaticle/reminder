from math import comb, sqrt

Z_95 = 1.96


# Bien : estimateur sans biais de pass@k, au moins un succès parmi k essais tirés des n lancés
def pass_at_k(n: int, c: int, k: int) -> float:
    if n - c < k:
        return 1.0
    return 1 - comb(n - c, k) / comb(n, k)


# Bien : pass^k, les k essais tirés parmi les n lancés réussissent tous
def pass_hat_k(n: int, c: int, k: int) -> float:
    return comb(c, k) / comb(n, k)


# Bien : intervalle de Wilson à 95 %, honnête même avec peu de lancements ou 10 sur 10
def wilson_interval(c: int, n: int, z: float = Z_95) -> tuple[float, float]:
    p = c / n
    denominator = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denominator
    margin = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return max(0.0, centre - margin), min(1.0, centre + margin)


# Exemple : deux versions de prompt, 10 lancements chacune sur le même cas
if __name__ == "__main__":
    for name, successes in {"prompt v1": 9, "prompt v2": 10}.items():
        low, high = wilson_interval(successes, 10)
        print(
            f"{name}: {successes}/10  pass@3={pass_at_k(10, successes, 3):.2f}"
            f"  pass^3={pass_hat_k(10, successes, 3):.2f}  IC95=[{low:.2f}, {high:.2f}]"
        )
