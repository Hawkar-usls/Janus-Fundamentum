"""FLOW R1 SAT search pilot using the existing SATState implementation.

Local, bounded, non-proof search. The environment is not made predictable;
operators compete using observed progress. No external resources are called.
"""
from dataclasses import dataclass
import random
from sat_core import SATInstance, SATState, touched_variables


@dataclass(frozen=True)
class Result:
    status: str
    witness: tuple[int, ...] | None
    best_satisfied: int
    work: int
    trace: tuple[tuple, ...]


MODES = ("greedy", "novel", "random")
GROUPS = ("fixed", "forecast", "reactive", "flow")


def verified(inst, assignment):
    return (len(assignment) == inst.n and all(v in (0, 1) for v in assignment)
            and all(any(assignment[abs(l)-1] == int(l > 0) for l in c)
                    for c in inst.clauses))


def search(inst: SATInstance, initial: list[int], budget: int, seed: int,
           group: str = "flow", *, cancelled=lambda: False) -> Result:
    """Budget charges every delta evaluation and committed flip, not wall time."""
    if group not in GROUPS or type(budget) is not int or budget < 0:
        raise ValueError("invalid group or budget")
    if len(initial) != inst.n or any(v not in (0, 1) for v in initial):
        raise ValueError("invalid initial assignment")
    rng = random.Random(seed)
    st = SATState(inst, initial)
    best = st.satisfied
    work = stagnation = 0
    trace = []
    last = [-inst.n-1] * inst.n
    gain = {m: 0.0 for m in MODES}
    counts = {m: 0 for m in MODES}
    while True:
        if cancelled():
            return Result("STOPPED", None, best, work, tuple(trace))
        if not st.unsat:
            witness = tuple(st.a)
            if not verified(inst, witness):
                raise RuntimeError("invalid SAT witness")
            return Result("SAT", witness, best, work, tuple(trace))
        if budget-work < 2:
            return Result("UNKNOWN", None, best, work, tuple(trace))
        pool = sorted(touched_variables(inst, st.unsat))
        if not pool:  # empty clause: not a proof-producing solver
            return Result("UNKNOWN", None, best, work, tuple(trace))
        sample = sorted(rng.sample(pool, min(4, len(pool), budget-work-1)))
        values = {v: st.delta(v) for v in sample}
        work += len(sample)
        if group == "fixed":
            mode = "greedy"
        elif group == "forecast":  # one-step local delta + recency tie break
            mode = "novel" if max(values.values()) <= 0 else "greedy"
        elif group == "reactive":
            mode = "random" if stagnation >= 4 else "greedy"
        else:
            # Explore each operator; thereafter discount past reward and allow
            # periodic exploration, even if all observed gains are negative.
            untried = [m for m in MODES if counts[m] == 0]
            if untried:
                mode = untried[0]
            elif len(trace) % 5 == 0:
                mode = rng.choice(MODES)
            else:
                mode = max(MODES, key=lambda m: (gain[m], -counts[m]))
        if cancelled():
            trace.append(("STOP_BEFORE_FLIP", tuple(sample), work))
            return Result("STOPPED", None, best, work, tuple(trace))
        if mode == "greedy":
            v = max(sample, key=lambda v: (values[v], -v))
        elif mode == "novel":
            v = max(sample, key=lambda v: (values[v], -last[v], -v))
            if stagnation >= 4:
                v = min(sample, key=lambda v: (last[v], -values[v], v))
        else:
            v = rng.choice(sample)
        old = st.satisfied
        new = st.flip(v)
        work += 1
        last[v] = len(trace)
        counts[mode] += 1
        gain[mode] = 0.75 * gain[mode] + 0.25 * (new-old)/(len(sample)+1)
        stagnation = 0 if new > best else stagnation+1
        best = max(best, new)
        trace.append((mode, v, old, new, best, work, tuple(sample)))
