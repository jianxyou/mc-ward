import json, re
from pathlib import Path

import pandas as pd

# AI Model could be :
# llama3.2:latest
# smollm2:1.7b
# deepseek-r1:1.5b
# qwen3.5:4b
# qwen3:1.7b
AI = "llama3.2:latest"

NAME = re.sub(r"[-:.]", "_", AI)
SRC = Path("performance") / f"result_{NAME}"
OUT = Path("performance/result")
COLS = ["exact", "precision", "recall", "group_score", "latency"]


def main():
    df = pd.concat(
        [pd.read_json(f, lines=True).assign(scenario=f.stem.removeprefix("result_")) for f in SRC.glob("result_scenario*.jsonl")],
        ignore_index=True,
    )
    summary = {
        "model": AI,
        "runs": len(df),
        "errors": int(df.error.notna().sum()),
        "overall": df[COLS].mean().round(3).to_dict(),
        "by_category": df.groupby("category")[COLS].mean().round(3).to_dict("index"),
        "by_scenario": df.groupby("scenario")[COLS].mean().round(3).to_dict("index"),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"result_{NAME}.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary["overall"], indent=2))


if __name__ == "__main__":
    main()