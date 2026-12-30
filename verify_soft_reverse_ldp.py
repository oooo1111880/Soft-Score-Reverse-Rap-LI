import csv
import numpy as np

def soft_score_reverse(scores: np.ndarray, alpha: float) -> np.ndarray:
    if not (0.0 <= alpha <= 1.0):
        raise ValueError(f"alpha must be in [0.0, 1.0], got {alpha}")
    arr = np.asarray(scores, dtype=np.float64)
    if alpha == 0.0:
        return arr.copy()
    if alpha == 1.0:
        return arr[::-1].copy()
    return (1.0 - alpha) * arr + alpha * arr[::-1]

def exponential_mechanism_probs(scores: np.ndarray, epsilon: float, delta_u: float = 1.0) -> np.ndarray:
    exponents = np.exp((epsilon * scores) / (2.0 * delta_u))
    return exponents / np.sum(exponents)

def verify_token_level_ldp(num_trials: int = 200, k_size: int = 20, seed: int = 42):
    rng = np.random.default_rng(seed)
    eps_values = [0.1, 1.0, 8.0]
    alphas = [0.0, 0.25, 0.5, 0.75, 1.0]

    rows = []
    all_passed = True

    print("=== Token-Level epsilon_(t,t')-LDP & P_keep Verification ===")
    print(f"{'eps_t':>6} {'eps_t2':>6} {'alpha':>6} | {'P_keep(avg)':>11} | {'max_ratio':>12} {'bound':>12} {'pass':>6}")
    print("-" * 74)

    for eps_t in eps_values:
        for eps_t2 in eps_values:
            if eps_t2 < eps_t:
                continue
            eps_pair = 0.5 * (eps_t + eps_t2)
            bound = float(np.exp(eps_pair))
            for alpha in alphas:
                max_ratio = 0.0
                p_keep_list = []
                for _ in range(num_trials):
                    u_t = np.sort(rng.random(k_size))[::-1]
                    u_t[0] = 1.0
                    u_t[-1] = 0.0
                    u_t2 = np.sort(rng.random(k_size))[::-1]
                    u_t2[0] = 1.0
                    u_t2[-1] = 0.0

                    u_star_t = soft_score_reverse(u_t, alpha)
                    u_star_t2 = soft_score_reverse(u_t2, alpha)

                    assert 0.0 <= u_star_t.min() and u_star_t.max() <= 1.0
                    assert 0.0 <= u_star_t2.min() and u_star_t2.max() <= 1.0

                    p_t = exponential_mechanism_probs(u_star_t, eps_t, delta_u=1.0)
                    p_t2 = exponential_mechanism_probs(u_star_t2, eps_t2, delta_u=1.0)

                    p_keep_list.append(p_t[0])
                    ratio = float(np.max(p_t / p_t2))
                    ratio_rev = float(np.max(p_t2 / p_t))
                    max_ratio = max(max_ratio, ratio, ratio_rev)

                passed = max_ratio <= bound + 1e-12
                all_passed = all_passed and passed
                avg_p_keep = float(np.mean(p_keep_list))

                rows.append({
                    "eps_t": eps_t,
                    "eps_t2": eps_t2,
                    "eps_pair": eps_pair,
                    "alpha": alpha,
                    "avg_p_keep": round(avg_p_keep, 6),
                    "max_ratio": round(max_ratio, 6),
                    "theoretical_bound": round(bound, 6),
                    "passed": passed,
                })
                if eps_t == eps_t2:
                    print(f"{eps_t:6.2f} {eps_t2:6.2f} {alpha:6.2f} | {avg_p_keep:11.6f} | {max_ratio:12.6f} {bound:12.6f} {str(passed):>6}")

    out_csv = "soft_reverse_ldp_verification.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nAll {len(rows)} configurations passed Theorem V.1 bound: {all_passed}")
    print(f"Saved results to: {out_csv}")
    return all_passed

if __name__ == "__main__":
    verify_token_level_ldp()
