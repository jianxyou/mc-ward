import json, re, sys, time
from collections import Counter
from pathlib import Path
from difflib import SequenceMatcher
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from llm_nurse import ask


# AI Model could be :
# llama3.2:latest
# smollm2:1.7b
# deepseek-r1:1.5b
# qwen3.5:4b
# qwen3:1.7b
AI = "llama3.2:latest"


N_RUNS = 2
# folder with 25 Scenarios
SCENARIOS = Path("performance/scenarios")

# To have correct folder names
OUT = Path("performance") / f"result_{re.sub(r'[-:.]', '_', AI)}"

# ------ Count pairs ------
# Example : [("one", ["regeneration, regeneration, strength"])] 
# -> [("one", "regeneration") : 2, ("one", "strength") : 1]
def flat(orders):
    return Counter((patient, drug) for patient, drugs in orders for drug in drugs)


# ------ Metrics ------
def evaluate(routine, run):
    
    expected = [(patient, tuple(drug)) for patient, drug in routine["expected"]]
    start, pred, error = time.perf_counter(), [], None
    
    try:
        notes = ask([order[3] for order in routine["orders"]])
        pred = [(patient, tuple(drug)) for patient, drug in (notes or []) if drug]
    except Exception as e:
        error = type(e).__name__
        
    got  = flat(pred)
    want = flat(expected)     
    true_positive = sum((got & want).values())
    
    return {
        "id": routine["id"], "category": routine["category"], "run": run,
        "exact": error is None and pred == expected,
        "precision": true_positive / sum(got.values())  if got  else 0,
        "recall":    true_positive / sum(want.values()) if want else 0,
        "group_score": SequenceMatcher(None, pred, expected, autojunk = False).ratio(),
        "latency": round(time.perf_counter() - start, 2),
        "error": error, "pred": pred, "expected": expected,
    }


# ------ Main ------
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cols = ["exact", "precision", "recall", "group_score", "latency"]
    dfs = []
    for f in sorted(SCENARIOS.glob("scenario*.json"), key=lambda f: int(re.search(r"\d+", f.stem).group())):
        df = pd.DataFrame([evaluate(r, i) for r in json.loads(f.read_text(encoding="utf-8")) for i in range(1, N_RUNS + 1)])
        df.to_json(OUT / f"result_{f.stem}.jsonl", orient="records", lines=True, force_ascii=False)
        print(f"{f.stem}: {df[cols].mean().round(2).to_dict()}")
        dfs.append(df)
    df = pd.concat(dfs)
    print("\n== OVERALL ==\n", df[cols].mean().round(3), "\nErrors:", df.error.value_counts().to_dict())


if __name__ == "__main__":
    main()