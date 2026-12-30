import argparse
import csv
import json
import os
import re
import time
from tqdm import tqdm

from _04black_llm.black_llm_interface import BlackLLMInterface

def extract_label(text: str):
    m = re.search(r"\{\s*[\"']label[\"']\s*:\s*(\d+)\s*\}", text or "")
    if m:
        return int(m.group(1))
    m2 = re.search(r"[\"']label[\"']\s*:\s*(\d+)", text or "")
    if m2:
        return int(m2.group(1))
    return -1

def find_result_json(task: str, dataset: str, eps: float, alpha_ms: float) -> str:
    base = os.path.join("NoiseResults_AttackResults", task, dataset)
    if alpha_ms == 0.0:
        p = os.path.join(base, f"Ours_epsilon_{eps}-8.0_EmbInver_1_MaskInfer_1.json")
        if os.path.exists(p):
            return p
    p = os.path.join(
        base, "Ours_Ablation",
        f"softrev_hs1.0_ms{alpha_ms}_Ours_epsilon_{eps}-8.0_EmbInver_1_MaskInfer_1.json",
    )
    if os.path.exists(p):
        return p
    raise FileNotFoundError(f"Could not find JSON for {dataset} eps={eps} alpha_ms={alpha_ms}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, default="llama3.1:8b")
    parser.add_argument("--base_url", type=str, default="http://localhost:11434/v1")
    parser.add_argument("--max_samples", type=int, default=50)
    args = parser.parse_args()

    configs = []
    for eps in (0.1, 1.0, 8.0):
        for alpha_ms in (0.0, 0.25, 0.5, 0.75, 1.0):
            configs.append(("topic_classification", "ag_news", eps, alpha_ms))
    for alpha_ms in (0.0, 0.25, 0.5, 0.75, 1.0):
        configs.append(("piidocs_classification", "piidocs", 1.0, alpha_ms))

    out_dir = "results_soft_reverse"
    os.makedirs(out_dir, exist_ok=True)
    out_csv = os.path.join(out_dir, "ollama_llama31_8b_accuracy.csv")

    rows = []
    done_keys = set()
    if os.path.exists(out_csv):
        with open(out_csv, encoding="utf-8-sig") as fp:
            for r in csv.DictReader(fp):
                rows.append(r)
                done_keys.add((r["dataset"], float(r["epsilon"]), float(r["alpha_ms"]), int(r["N"])))
        print(f"Resuming: found {len(done_keys)} completed configs in {out_csv}\n")

    print(f"Using Ollama model: {args.model} @ {args.base_url} (max_samples={args.max_samples})\n")

    for task, dataset, eps, alpha_ms in configs:
        if (dataset, float(eps), float(alpha_ms), int(args.max_samples)) in done_keys:
            print(f"[SKIP] {dataset} eps={eps} alpha={alpha_ms} N={args.max_samples} (already saved)")
            continue

        path = find_result_json(task, dataset, eps, alpha_ms)
        with open(path, encoding="utf-8") as fp:
            samples = json.load(fp)[: args.max_samples]

        llm = BlackLLMInterface(task=task, data=dataset, api_key="ollama", base_url=args.base_url)
        sys_prompt = llm.define_system_message()
        correct = 0
        invalid = 0
        t0 = time.time()

        desc = f"{dataset} eps={eps} alpha={alpha_ms}"
        for s in tqdm(samples, desc=desc):
            prompt = s["perturbed_sentence"]
            gt = int(s["ground_truth"])
            try:
                resp = llm.client.chat.completions.create(
                    model=args.model,
                    messages=[
                        {"role": "system", "content": sys_prompt},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.5,
                    max_tokens=320,
                    timeout=60,
                )
                reply = resp.choices[0].message.content.strip()
            except Exception as e:
                print(f"\n  [WARN] request error/timeout: {e}")
                reply = ""
            pred = extract_label(reply)
            if pred == -1:
                invalid += 1
            elif pred == gt:
                correct += 1

        elapsed = time.time() - t0
        n = len(samples)
        acc = (correct / n) * 100.0 if n else 0.0
        avg_t = elapsed / n if n else 0.0

        row = {
            "dataset": dataset,
            "epsilon": eps,
            "alpha_ms": alpha_ms,
            "N": n,
            "correct": correct,
            "invalid": invalid,
            "Accuracy_pct": round(acc, 2),
            "avg_infer_time_s": round(avg_t, 3),
        }
        rows.append(row)
        print(f"  -> Accuracy: {acc:.2f}% ({correct}/{n}, invalid={invalid}, avg={avg_t:.2f}s/sample)")

        with open(out_csv, "w", newline="", encoding="utf-8-sig") as fp:
            writer = csv.DictWriter(fp, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    print(f"\nAll done! Saved Ollama accuracy results to: {out_csv}")

if __name__ == "__main__":
    main()
