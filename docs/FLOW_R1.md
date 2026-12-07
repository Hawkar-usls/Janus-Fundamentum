# FLOW R1 — bounded navigation in SAT search

FLOW is an experimental search policy, not a proof calculus. Uses existing SATState and local feedback, accepts occasional non-improving moves, preserves per-action trace, validates every SAT witness, returns UNKNOWN on exhaustion. The existing R5 chaos diagnostic and A3/C023 claims remain unchanged.

Run from experiments/v2.0-selective-distributed/src: python -m unittest test_flow_search -v; python flow_calibration.py > flow-calibration.json

Four matched groups, same inputs and charged evaluation/flip budget. Open calibration seeds are not a blind holdout. No superiority claim, theorem claim or GS admission. Independent holdout and comparison with existing adaptive_v03 remain required.

Companion: [AIFC FLOW branch](https://github.com/Hawkar-usls/AIFC/tree/flow/r1-adaptive-flight). Sources are pinned by blob SHA in research/FLOW_R1_SAT_PILOT.json.
