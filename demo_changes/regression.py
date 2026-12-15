#!/usr/bin/env python3
"""Simulates one more change to the firmware, to demonstrate baselines and 'what is new since the last release'.

   python3 demo_changes/regression.py apply     # adds g_brakeRequest: written by a CAN command on core 0, read by the monitor on core 2
   python3 demo_changes/regression.py revert    # back to the reviewed state

Workflow for the demo: analyse -> keep that result as the baseline -> apply -> analyse again -> compare with the baseline.
Expected difference: ONE new shared variable (g_brakeRequest) with a new cross-core finding, nothing else changes."""
import os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
EDITS = [
 ("include/shared.h", "extern uint32 g_diagCounter;\n", "extern uint32 g_diagCounter;\nextern uint32 g_brakeRequest;             /* CHANGE: written by a CAN command (core 0), read by the monitor (core 2) */\n"),
 ("src/shared/ipc.c", "uint32 g_cycleCount;\n", "uint32 g_cycleCount;\nuint32 g_brakeRequest __attribute__((section(\".lmubss_cpu0\")));          /* CHANGE: LMU, cached window, no lock */\n"),
 ("src/app/comm.c", "        default:\n            result = 0xFFu;\n", "        case 0x07:\n            g_brakeRequest = frame[1];                        /* CHANGE: new command */\n            result = 7u;\n            break;\n        default:\n            result = 0xFFu;\n"),
 ("src/safety/monitor.c", "    uint32 sp = Ipc_GetSetpoint();\n", "    uint32 sp = Ipc_GetSetpoint();\n    if (g_brakeRequest != 0u) { g_safeState = 1u; }          /* CHANGE: brake request forces the safe state */\n"),
]
def run(mode):
    for rel, old, new in EDITS:
        p = os.path.join(R, rel); s = open(p, newline="").read()
        a, b = (old, new) if mode == "apply" else (new, old)
        if mode == "apply" and new in s: print("already applied:", rel); continue
        if a not in s: print("not found (skipped):", rel); continue
        open(p, "w", newline="").write(s.replace(a, b, 1)); print(mode + ":", rel)
if len(sys.argv) != 2 or sys.argv[1] not in ("apply", "revert"): sys.exit(__doc__)
run(sys.argv[1])
