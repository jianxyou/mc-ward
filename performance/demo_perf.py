# To test just one script

import argparse
import sys
from pathlib import Path
import time
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from demo import deliver, grade, reset
from llm_nurse import ask, AI
from ward import Bot, Rcon
# ------------------ Impot Script ------------------
from llm_nurse_perf import *

import json

with open("scenarios.json", "r", encoding="utf-8") as f:
    scenarios = json.load(f)

script = next((item for item in scenarios if item.get("id") == "SCRIPT3"), None) # Change here

if __name__ == "__main__":
    bot, rc = Bot(), Rcon()
    print('resetting the ward')
    reset(rc)
    expected = {}
    
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=AI)
    ap.add_argument("--runs", type=int, default=1, help="ask each memory this many times")
    args = ap.parse_args()

    from demo import Memory
    for name, rewrite in [("memory rewritten on cancel", True)] :
        mem = Memory(rewrite)
        mem.clear()
        
        print('\n--- doctor speaks, agent listens ---')
        
        # Expected
        for patient, drugs in script["expected"]:
            expected.setdefault(patient, []).extend(drugs)
        
        # Orders
        for kind, patient, drug, text in script["orders"]:
            mem.hear(kind, patient, drug, text)
            
        
        print(f"\n== {name} ==")
        for n in mem.notes:
            print("   memory:", n)
        for i in range(args.runs):
            pred =  ask(mem.notes, args.model)
            # Remove empty list (if there is any)
            pred = [(patient, drug) for patient, drug in pred if drug]
            
            print(f"   nurse says ({args.model}):", pred)
            
        print('\n--- agent acts ---')
        for patient, drug in pred:
            t = time.time()
            if isinstance(drug,str):
                drug = [drug]
            deliver(bot, patient, drug)
            print(f'  delivered {drug} to patient {patient}  ({time.time() - t:.0f}s)')
        print('\n--- grader reads the world ---')
    
        counts = grade(rc, expected)
        print(f'\nsummary: {counts}')    
