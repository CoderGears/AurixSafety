#!/usr/bin/env python3
"""Writes coverage/lcov.info for the AurixDemo (invented numbers: a test run on the target that only exercised the normal path)."""
import os, re, glob
R = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
DEF = re.compile(r"^(?:static\s+)?(?:void|uint32|uint8|float32)\s+\**(\w+)\s*\(")
ISR = re.compile(r"^IFX_INTERRUPT\((\w+)\s*,")
cold = {"Util_Fact", "fact", "Ipc_ReportFault", "Diag_Snapshot_unused"}          # never called in the test run
cold_lines = {"comm.c": ("case 0x02", "default:"), "ipc.c": None}                  # branches never taken
out = []
for f in sorted(glob.glob(R + "/src/**/*.c", recursive=True)):
    rel = os.path.relpath(f, R).replace("\\", "/"); L = open(f).read().split("\n")
    fns = []
    for i, ln in enumerate(L):
        m = ISR.match(ln) or DEF.match(ln)
        if m and not ln.rstrip().endswith(";") and ("{" in ln or (i + 1 < len(L) and L[i + 1].startswith("{"))): fns.append((m.group(1), i + 1))
    out.append("TN:AurixDemo\nSF:" + rel)
    hit = {}
    for n, a in fns: out.append("FN:%d,%s" % (a, n))
    for n, a in fns: hit[n] = 0 if n in cold else (40 if "Handler" in n else 12)
    for n, a in fns: out.append("FNDA:%d,%s" % (hit[n], n))
    out.append("FNF:%d\nFNH:%d" % (len(fns), sum(1 for v in hit.values() if v)))
    lf = lh = 0; bf = bh = 0
    cur = None; cold_on = False; b = os.path.basename(rel)
    spans = cold_lines.get(b)
    for i, ln in enumerate(L, 1):
        for n, a in fns:
            if a == i: cur = n
        s = ln.strip()
        if cur is None or s in ("", "{", "}") or s.startswith("/*") or s.startswith("#") or s.startswith("//"): continue
        if spans and spans[0] in ln: cold_on = True
        if spans and spans[1] in ln: cold_on = False
        h = 0 if (cur in cold or cold_on) else hit[cur]
        out.append("DA:%d,%d" % (i, h)); lf += 1; lh += 1 if h else 0
        if re.search(r"\b(if|case|for|while)\b|\?", s):
            for k in (0, 1):
                bf += 1; t = h if (k == 0 or not cold_on) and h else 0
                if k == 1 and h and "frame == NULL_PTR" in s: t = 0       # the error exits are never taken
                if k == 1 and "mtx" in s: t = 0
                out.append("BRDA:%d,0,%d,%s" % (i, k, t if t else "-")); bh += 1 if t else 0
    out.append("BRF:%d\nBRH:%d\nLF:%d\nLH:%d\nend_of_record" % (bf, bh, lf, lh))
os.makedirs(R + "/coverage", exist_ok=True)
open(R + "/coverage/lcov.info", "w", newline="\n").write("\n".join(out) + "\n")
print("lines", sum(1 for x in out if x.startswith("DA:")), "hit", sum(1 for x in out if x.startswith("DA:") and not x.endswith(",0")))
