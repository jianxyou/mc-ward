import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

data = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(Path("performance/result").glob("*.json"))]
metrics = ["precision", "recall", "group_score", "latency"]
x, w = np.arange(len(data)), 0.2

for i, m in enumerate(metrics):
    v = np.array([d["overall"][m] for d in data])
    
    # 1.5 to center group of four elements
    plt.bar(x + (i - 1.5) * w, v / v.max() if m == "latency" else v, w, label=m)

plt.xticks(x, [d["model"] for d in data], rotation=15)
plt.ylim(0, 1.1)
plt.legend()
plt.tight_layout()
plt.savefig("global_performance.png", dpi=300)
plt.show()