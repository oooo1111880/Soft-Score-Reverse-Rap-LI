import csv
import glob
import json
import os
import re
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction

def tokenize_simple(text: str):
    return re.findall(r"[A-Za-z0-9]+|[^\w\s]", (text or "").lower())

def lcs_length(a, b):
    n, m = len(a), len(b)
    if n == 0 or m == 0:
        return 0
    prev = [0] * (m + 1)
    for i in range(1, n + 1):
        curr = [0] * (m + 1)
        ai = a[i - 1]
        for j in range(1, m + 1):
            if ai == b[j - 1]:
                curr[j] = prev[j - 1] + 1
            else:
                curr[j] = prev[j] if prev[j] >= curr[j - 1] else curr[j - 1]
        prev = curr
    return prev[m]

def levenshtein_distance(a, b):
    n, m = len(a), len(b)
    if n == 0:
        return m
    if m == 0:
        return n
    prev = list(range(m + 1))
    for i in range(1, n + 1):
        curr = [i] + [0] * m
        ai = a[i - 1]
        for j in range(1, m + 1):
            cost = 0 if ai == b[j - 1] else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return prev[m]

def compute_text_metrics(samples):
    chencherry = SmoothingFunction()
    bleus, rouge_ls, ters, overlaps = [], [], [], []
    for s in samples:
        orig_toks = tokenize_simple(s.get("text", ""))
        pert_toks = tokenize_simple(s.get("perturbed_sentence", ""))
        if not orig_toks:
            continue
        bleu = sentence_bleu(
            [orig_toks], pert_toks,
            weights=(0.25, 0.25, 0.25, 0.25),
            smoothing_function=chencherry.method1,
        )
        bleus.append(bleu * 100.0)

        lcs = lcs_length(orig_toks, pert_toks)
        prec = lcs / len(pert_toks) if pert_toks else 0.0
        rec = lcs / len(orig_toks)
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        rouge_ls.append(f1 * 100.0)

        dist = levenshtein_distance(orig_toks, pert_toks)
        ters.append((dist / len(orig_toks)) * 100.0)

        c1, c2 = Counter(orig_toks), Counter(pert_toks)
        inter = sum((c1 & c2).values())
        overlaps.append((inter / len(orig_toks)) * 100.0)

    return (
        float(np.mean(bleus)),
        float(np.mean(rouge_ls)),
        float(np.mean(ters)),
        float(np.mean(overlaps)),
    )

def main():
    base = "NoiseResults_AttackResults"
    out_dir = "results_soft_reverse"
    os.makedirs(out_dir, exist_ok=True)

    avg_files = sorted(glob.glob(os.path.join(base, "**", "*_avg_attack_results.json"), recursive=True))
    rows = []

    for f in avg_files:
        rel = os.path.relpath(f, base)
        parts = rel.split(os.sep)
        dataset = parts[1]
        fname = os.path.basename(f)
        m_eps = re.search(r"epsilon_([0-9.]+)-", fname)
        eps = float(m_eps.group(1))
        m_ms = re.search(r"_ms([0-9.]+)_", fname)
        alpha_ms = float(m_ms.group(1)) if m_ms else 0.0

        with open(f, encoding="utf-8") as fp:
            atk = json.load(fp)
        eps_file = f.replace("_avg_attack_results.json", "_avg_epsilon_S.json")
        avg_eps_s = json.load(open(eps_file, encoding="utf-8"))["avg_epsilon_S"] if os.path.exists(eps_file) else 0.0
        time_file = f.replace("_avg_attack_results.json", "_avg_pii_risk_addnoise_attack_time.json")
        t_dict = json.load(open(time_file, encoding="utf-8")) if os.path.exists(time_file) else {}
        data_file = f.replace("_avg_attack_results.json", ".json")
        samples = json.load(open(data_file, encoding="utf-8")) if os.path.exists(data_file) else []

        bleu, rouge_l, ter, overlap = compute_text_metrics(samples)
        rows.append({
            "dataset": dataset,
            "epsilon": eps,
            "alpha_ms": alpha_ms,
            "N": len(samples),
            "EmbInv_pct": round(atk["avg_embExpStop_rate"] * 100.0, 2),
            "MaskInf_pct": round(atk["avg_mask_rate_ExpStop"] * 100.0, 2),
            "EmbAll_pct": round(atk["avg_embInver_rate"] * 100.0, 2),
            "MaskAll_pct": round(atk["avg_mask_rate"] * 100.0, 2),
            "BLEU": round(bleu, 2),
            "ROUGE_L": round(rouge_l, 2),
            "TER": round(ter, 2),
            "TokenOverlap_pct": round(overlap, 2),
            "avg_epsilon_S": round(avg_eps_s, 3),
            "pii_time_s": round(t_dict.get("pii_detection_avg_time", 0.0), 4),
            "noise_time_s": round(t_dict.get("noise_adder_avg_time", 0.0), 4),
        })

    rows.sort(key=lambda r: (r["dataset"], r["epsilon"], r["alpha_ms"]))
    csv_path = os.path.join(out_dir, "summary.csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"{'Dataset':<9} {'eps':>4} {'alpha':>5} {'N':>4} | {'EmbInv%':>7} {'MaskInf%':>8} | {'BLEU':>6} {'ROUGE-L':>7} {'TER%':>6} | {'eps_S':>5} {'t_sec':>6}")
    print("-" * 88)
    for r in rows:
        print(
            f"{r['dataset']:<9} {r['epsilon']:4.1f} {r['alpha_ms']:5.2f} {r['N']:4d} | "
            f"{r['EmbInv_pct']:7.2f} {r['MaskInf_pct']:8.2f} | "
            f"{r['BLEU']:6.2f} {r['ROUGE_L']:7.2f} {r['TER']:6.2f} | "
            f"{r['avg_epsilon_S']:5.2f} {r['noise_time_s']:6.3f}"
        )

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), dpi=180)
    colors = {0.1: "#1f77b4", 1.0: "#ff7f0e", 8.0: "#2ca02c"}
    markers = {0.1: "o", 1.0: "s", 8.0: "^"}
    for eps in [0.1, 1.0, 8.0]:
        sub = [r for r in rows if r["dataset"] == "ag_news" and r["epsilon"] == eps]
        if not sub:
            continue
        xs = [r["alpha_ms"] for r in sub]
        axes[0].plot(xs, [r["EmbInv_pct"] for r in sub], marker=markers[eps], color=colors[eps], linewidth=2, label=f"ε = {eps}")
        axes[1].plot(xs, [r["MaskInf_pct"] for r in sub], marker=markers[eps], color=colors[eps], linewidth=2, label=f"ε = {eps}")
    axes[0].set_title("AGNews: EmbInv Attack Success Rate (%) ↓")
    axes[0].set_xlabel("Soft Score-Reverse α (medium-risk)")
    axes[0].set_ylabel("Attack Success Rate (%)")
    axes[0].grid(True, linestyle="--", alpha=0.4)
    axes[0].legend()

    axes[1].set_title("AGNews: MaskInf Attack Success Rate (%) ↓")
    axes[1].set_xlabel("Soft Score-Reverse α (medium-risk)")
    axes[1].set_ylabel("Attack Success Rate (%)")
    axes[1].grid(True, linestyle="--", alpha=0.4)
    axes[1].legend()

    fig.suptitle("Soft Score-Reverse Effect on Privacy Attacks (AGNews, N=200)", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "fig1_agnews_attacks_vs_alpha.png"))
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), dpi=180)
    for eps in [0.1, 1.0, 8.0]:
        sub = [r for r in rows if r["dataset"] == "ag_news" and r["epsilon"] == eps]
        if not sub:
            continue
        xs = [r["alpha_ms"] for r in sub]
        axes[0].plot(xs, [r["ROUGE_L"] for r in sub], marker=markers[eps], color=colors[eps], linewidth=2, label=f"ε = {eps}")
        axes[1].plot(xs, [r["BLEU"] for r in sub], marker=markers[eps], color=colors[eps], linewidth=2, label=f"ε = {eps}")
    axes[0].set_title("AGNews: ROUGE-L (%) ↑")
    axes[0].set_xlabel("Soft Score-Reverse α (medium-risk)")
    axes[0].set_ylabel("ROUGE-L (%)")
    axes[0].grid(True, linestyle="--", alpha=0.4)
    axes[0].legend()

    axes[1].set_title("AGNews: BLEU (%) ↑")
    axes[1].set_xlabel("Soft Score-Reverse α (medium-risk)")
    axes[1].set_ylabel("BLEU (%)")
    axes[1].grid(True, linestyle="--", alpha=0.4)
    axes[1].legend()

    fig.suptitle("Soft Score-Reverse Effect on Text Quality (AGNews, N=200)", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "fig2_agnews_quality_vs_alpha.png"))
    plt.close(fig)

    sub_pii = [r for r in rows if r["dataset"] == "piidocs" and r["epsilon"] == 1.0]
    if sub_pii:
        fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), dpi=180)
        xs = [r["alpha_ms"] for r in sub_pii]
        axes[0].plot(xs, [r["EmbInv_pct"] for r in sub_pii], marker="o", linewidth=2, label="EmbInv (%) ↓")
        axes[0].plot(xs, [r["MaskInf_pct"] for r in sub_pii], marker="s", linewidth=2, label="MaskInf (%) ↓")
        axes[0].set_title("PIIDocs (ε=1.0): Attack Success Rate ↓")
        axes[0].set_xlabel("Soft Score-Reverse α (medium-risk)")
        axes[0].set_ylabel("Rate (%)")
        axes[0].grid(True, linestyle="--", alpha=0.4)
        axes[0].legend()

        axes[1].plot(xs, [r["ROUGE_L"] for r in sub_pii], marker="^", color="#2ca02c", linewidth=2, label="ROUGE-L (%) ↑")
        axes[1].plot(xs, [r["BLEU"] for r in sub_pii], marker="D", color="#9467bd", linewidth=2, label="BLEU (%) ↑")
        axes[1].set_title("PIIDocs (ε=1.0): Text Quality ↑")
        axes[1].set_xlabel("Soft Score-Reverse α (medium-risk)")
        axes[1].set_ylabel("Score (%)")
        axes[1].grid(True, linestyle="--", alpha=0.4)
        axes[1].legend()

        fig.suptitle("Soft Score-Reverse on Sensitive Dataset (PIIDocs, N=200, ε=1.0)", fontsize=12, fontweight="bold")
        fig.tight_layout()
        fig.savefig(os.path.join(out_dir, "fig3_piidocs_tradeoff.png"))
        plt.close(fig)

    ldp_csv = "soft_reverse_ldp_verification.csv"
    if os.path.exists(ldp_csv):
        with open(ldp_csv, encoding="utf-8") as fp:
            ldp_rows = list(csv.DictReader(fp))
        fig, ax = plt.subplots(figsize=(6.8, 4.2), dpi=180)
        for eps in [0.1, 1.0, 8.0]:
            s = [r for r in ldp_rows if float(r["eps_t"]) == eps and float(r["eps_t2"]) == eps]
            s.sort(key=lambda r: float(r["alpha"]))
            ax.plot(
                [float(r["alpha"]) for r in s],
                [float(r["avg_p_keep"]) * 100.0 for r in s],
                marker=markers[eps], color=colors[eps], linewidth=2, label=f"ε = {eps}",
            )
        ax.set_title("Average Top-1 Retention Probability P_keep(α) ↓")
        ax.set_xlabel("Soft Score-Reverse α")
        ax.set_ylabel("P_keep (%)")
        ax.grid(True, linestyle="--", alpha=0.4)
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(out_dir, "fig4_ldp_pkeep_curve.png"))
        plt.close(fig)

    print(f"\nSaved summary CSV and PNG figures to: {out_dir}/")

if __name__ == "__main__":
    main()
