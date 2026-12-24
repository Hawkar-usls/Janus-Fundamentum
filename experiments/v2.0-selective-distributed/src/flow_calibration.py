"""Open calibration only. Not a blind holdout or a superiority claim."""
import json
import random
from sat_core import gen_planted, gen_unsat_core
from flow_search import GROUPS, search

def main():
    rows = []
    for seed in range(24):
        for family, generate in (("planted", gen_planted), ("unsat_core", gen_unsat_core)):
            inst = generate(20, 85, 3, random.Random(seed))
            initial = [random.Random(seed*100+i).randrange(2) for i in range(inst.n)]
            for group in GROUPS:
                result = search(inst, initial, 600, seed+1000, group)
                rows.append({"seed": seed, "family": family, "group": group,
                             "status": result.status, "work": result.work,
                             "best_satisfied": result.best_satisfied,
                             "witness": result.witness, "trace": result.trace})
    summary = {}
    for group in GROUPS:
        sub = [r for r in rows if r["group"] == group and r["family"] == "planted"]
        summary[group] = {"sat": sum(r["status"] == "SAT" for r in sub),
                          "total": len(sub), "work": sum(r["work"] for r in sub)}
    print(json.dumps({"scope":"OPEN_CALIBRATION_ONLY", "summary":summary, "rows":rows}, sort_keys=True))

if __name__ == "__main__":
    main()
