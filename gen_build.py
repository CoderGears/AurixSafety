#!/usr/bin/env python3
"""Writes the synthetic build data of the AurixDemo: compile_commands.json, .su files, .d files, .map, .ninja_log, -ftime-trace JSONs.
   All numbers are invented for the demo, nothing here comes from a real build.   python3 gen_build.py"""
import os, re, json, glob, random
R = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
random.seed(7)
def w(p, s):
    p = os.path.join(R, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", newline="\n").write(s)
srcs = sorted(os.path.relpath(f, R).replace("\\", "/") for f in glob.glob(R + "/src/**/*.c", recursive=True))
stem = lambda r: os.path.basename(r)[:-2]
# ---- compile_commands.json (HighTec LLVM TriCore compiler) ----
inc = ["src", "include", "."]
defs = ["DEVICE_TC375", "__TRICORE__", "FREERTOS_ON_CORE0"]
cc = []
for r in srcs:
    cmd = ["tricore-clang", "--target=tricore", "-mcpu=tc37xx", "-c", "-std=gnu11", "-Os", "-g", "-Wall", "-fstack-usage", "-ftime-trace", "-MMD"] + ["-D" + d for d in defs] + ["-I" + R + "/" + i for i in inc] + ["-o", "build/obj/" + stem(r) + ".o", r]
    cc.append({"directory": R, "command": " ".join(cmd), "file": r, "output": "build/obj/" + stem(r) + ".o"})
json.dump(cc, open(R + "/compile_commands.json", "w"), indent=2)
# ---- functions and their frame sizes (.su) ----
stack = {"core0_main": 64, "core1_main": 48, "core2_main": 32, "CommTask": 120, "Comm_ParseCommand": 296, "LoggerTask": 40, "Log_Write": 32, "DiagTask": 160,
         "Diag_Snapshot": 504, "Can_Init": 8, "Can0Rx_Handler": 72, "Foc_Init": 8, "Foc_Step": 40, "GtmTom_Handler": 56, "Monitor_Step": 24, "Monitor_Capture": 16,
         "Ipc_SetSetpoint": 24, "Ipc_GetSetpoint": 24, "Ipc_ReportFault": 16, "crc16": 24, "Util_Scale": 24, "fact": 16, "Util_Fact": 16,
         "Legacy_ParseGain": 16, "Legacy_Buffer": 32, "Legacy_Classify": 24, "Legacy_Retry": 16, "Legacy_Ramp": 24, "Legacy_Pun": 16, "Legacy_Sum": 24, "Legacy_Abort": 8, "Legacy_Unused": 16}
DEF = re.compile(r"^(?:static\s+)?(?:void|uint32|uint8|float32)\s+\**(\w+)\s*\(")
ISR = re.compile(r"^IFX_INTERRUPT\((\w+)\s*,")
funcs = {}
for r in srcs:
    L = open(R + "/" + r).read().split("\n"); out = []
    for i, ln in enumerate(L):
        m = ISR.match(ln) or DEF.match(ln)
        if m and m.group(1) in stack and "(" in ln and not ln.rstrip().endswith(";"): out.append((m.group(1), i + 1, ln.find(m.group(1)) + 1))
    funcs[r] = out
os.makedirs(R + "/build/obj", exist_ok=True)
for r, fl in funcs.items():
    with open(R + "/build/obj/" + stem(r) + ".su", "w", newline="\n") as f:
        for n, line, col in fl: f.write("%s:%d:%d:%s\t%d\tstatic\n" % (r, line, col, n, stack[n]))
# ---- .d files (headers of each translation unit) ----
sysh = ["include/Ifx_Types.h", "include/FreeRTOS.h", "FreeRTOSConfig.h", "include/app.h", "include/semphr_compat.h", "include/shared.h"]
for r in srcs:
    txt = open(R + "/" + r).read(); hs = [h for h in re.findall(r'#include\s+"([^"]+)"', txt)]
    allh = ["include/Ifx_Types.h"]
    for h in hs:
        if h == "app.h": allh += ["include/app.h", "include/FreeRTOS.h", "FreeRTOSConfig.h", "include/semphr_compat.h"]
        elif h == "shared.h": allh += ["include/shared.h"]
    seen = []
    for h in allh:
        if h not in seen: seen.append(h)
    w("build/obj/" + stem(r) + ".d", "build/obj/%s.o: %s \\\n  %s\n" % (stem(r), r, " \\\n  ".join(seen)))
# ---- memory map (GNU ld style, TC375) ----
KB = 1024
bss0 = [(".bss.ucHeap", 0x70000000, 12288, "heap_4.o"), (".bss.s_ring", 0x70003000, 2048, "logger.o"), (".bss.s_rx", 0x70003800, 8, "comm.o"), (".bss.xIdleStack", 0x70003808, 512, "tasks.o"),
        (".bss.xTimerStack", 0x70003a08, 1024, "timers.o"), (".bss.pxReadyLists", 0x70003e08, 256, "tasks.o"), (".bss.g_faultFlags", 0x70003f08, 4, "ipc.o"), (".bss.g_cycleCount", 0x70003f0c, 4, "ipc.o"),
        (".bss.g_diagCounter", 0x70003f10, 4, "diag.o"), (".bss.g_statusWord", 0x70003f14, 4, "diag.o"), (".bss.s_head", 0x70003f18, 4, "logger.o"), (".bss.s_lock", 0x70003f1c, 4, "ipc.o"),
        (".bss.mtx_bus", 0x70003f20, 4, "Cpu0_Main.o"), (".bss.mtx_cfg", 0x70003f24, 4, "Cpu0_Main.o"), (".bss.q_can", 0x70003f28, 4, "Cpu0_Main.o")]
cpu0_stack = (0x70003f2c, 0x1000)
lmu = [(".lmubss_cpu0.g_speedSetpoint", 0x90000000, 4, "ipc.o"), (".lmubss_cpu0.g_safeState", 0x90000004, 4, "ipc.o")]
bss1 = [(".bss_cpu1.g_motorSpeed", 0x60000000, 4, "ipc.o"), (".bss.s_duty", 0x60000004, 4, "foc.o")]
bss2 = [(".bss_cpu2.s_snapshot", 0x50000000, 88000, "monitor.o")]
text = 0x1c4a8
with open(R + "/build/AurixDemo.map", "w", newline="\n") as f:
    f.write("Memory Configuration\n\nName             Origin             Length             Attributes\n")
    for n, o, l, a in [("pfls0", 0x80000000, 3 * 1024 * KB, "xr"), ("dsram0", 0x70000000, 240 * KB, "rw"), ("dsram1", 0x60000000, 240 * KB, "rw"), ("dsram2", 0x50000000, 96 * KB, "rw"),
                       ("cpu0_dlmu", 0x90000000, 64 * KB, "rw"), ("psram0", 0x70100000, 64 * KB, "x")]:
        f.write("%-16s 0x%016x 0x%016x %s\n" % (n, o, l, a))
    f.write("\nLinker script and memory map\n\n")
    f.write(".text           0x0000000080000020    0x%x\n *(.text*)\n .text          0x0000000080000020    0x%x main.o\n\n" % (text, text))
    f.write(".data           0x0000000070000000       0x40 load address 0x000000008001c4c8\n *(.data*)\n .data.__libc_state\n                0x0000000070000000       0x40 libc.a\n\n")
    def sec(name, items, start):
        end = max(a + s for _, a, s, _ in items)
        f.write("%s 0x%016x 0x%x\n *(.bss*)\n" % (name, start, end - start))
        for n, a, s, o in items: f.write(" %s\n                0x%016x %10s %s\n" % (n, a, hex(s), o))
        f.write("\n")
    sec(".bss", bss0, 0x70000000)
    f.write(".cpu0_stack     0x%016x     0x%x\n *(.cpu0_stack)\n .cpu0_stack\n                0x%016x     0x%x crt0.o\n\n" % (cpu0_stack[0], cpu0_stack[1], cpu0_stack[0], cpu0_stack[1]))
    sec(".lmubss_cpu0", lmu, 0x90000000)
    sec(".bss_cpu1", bss1, 0x60000000)
    f.write(".cpu1_stack     0x0000000060000008     0x1000\n *(.cpu1_stack)\n .cpu1_stack\n                0x0000000060000008     0x1000 crt0.o\n\n")
    sec(".bss_cpu2", bss2, 0x50000000)
    f.write(".cpu2_stack     0x0000000050015760     0x1000\n *(.cpu2_stack)\n .cpu2_stack\n                0x0000000050015760     0x1000 crt0.o\n\n")
# ---- .ninja_log: three builds, the slow one first (full) then incremental ----
objs = [stem(r) for r in srcs]
third = ["third_party/freertos/tasks", "third_party/freertos/queue", "third_party/freertos/list", "third_party/freertos/timers", "third_party/freertos/heap_4", "third_party/freertos/port",
         "illd/Ifx_Cpu", "illd/Ifx_Can", "illd/Ifx_Gtm", "illd/Ifx_Vadc", "illd/Ifx_Stm", "illd/Ifx_Port"]
dur = {"tasks": 5400, "queue": 3100, "list": 640, "timers": 2200, "heap_4": 900, "port": 1300, "Ifx_Cpu": 2600, "Ifx_Can": 7900, "Ifx_Gtm": 9800, "Ifx_Vadc": 4100, "Ifx_Stm": 800, "Ifx_Port": 700,
       "comm": 3600, "logger": 900, "diag": 1100, "can_drv": 1500, "foc": 1300, "monitor": 900, "ipc": 700, "crc": 600, "legacy": 700, "Cpu0_Main": 1200, "Cpu1_Main": 500, "Cpu2_Main": 500}
def build(lines, items, t0=0, jobs=2):
    free = [t0] * jobs; ent = []
    for out, d in items:
        k = free.index(min(free)); s = free[k]; e = s + d; free[k] = e
        ent.append((e, s, out))
    for e, s, out in sorted(ent):                       # ninja writes an edge when it finishes
        lines.append("%d\t%d\t%d\t%s\t%08x" % (s, e, 1760000000, out, random.getrandbits(32)))
    return max(free)
L = ["# ninja log v5"]
full = [("build/obj/%s.o" % o, dur[o.split("/")[-1]]) for o in third + objs]
t = build(L, full)
L.append("%d\t%d\t%d\tbuild/AurixDemo.elf\t%08x" % (t, t + 2300, 1760000000, 7))
inc1 = [("build/obj/%s.o" % o, dur[o]) for o in ["comm", "ipc", "monitor"]]
t = build(L, inc1); L.append("%d\t%d\t%d\tbuild/AurixDemo.elf\t%08x" % (t, t + 2250, 1760000100, 8))
inc2 = [("build/obj/%s.o" % o, dur[o] + random.randint(-100, 150)) for o in ["comm", "ipc", "foc", "diag"]]
t = build(L, inc2); L.append("%d\t%d\t%d\tbuild/AurixDemo.elf\t%08x" % (t, t + 2400, 1760000200, 9))
w("build/.ninja_log", "\n".join(L) + "\n")
# ---- -ftime-trace per translation unit ----
hdr = {"include/Ifx_Types.h": 90, "include/FreeRTOS.h": 410, "FreeRTOSConfig.h": 60, "include/app.h": 120, "include/semphr_compat.h": 10, "include/shared.h": 40}
def trace(r):
    txt = open(R + "/" + r).read(); base = dur.get(stem(r), 800) * 1000
    ev = []; ts = 0
    ev.append({"pid": 1, "tid": 0, "ph": "X", "ts": 0, "dur": base, "name": "Total ExecuteCompiler", "args": {"detail": ""}})
    fe = int(base * 0.62); be = base - fe
    ev.append({"pid": 1, "tid": 0, "ph": "X", "ts": 0, "dur": fe, "name": "Total Frontend", "args": {"detail": ""}})
    ev.append({"pid": 1, "tid": 0, "ph": "X", "ts": fe, "dur": be, "name": "Total Backend", "args": {"detail": ""}})
    ev.append({"pid": 1, "tid": 0, "ph": "X", "ts": 0, "dur": fe, "name": "Source", "args": {"detail": R + "/" + r}})
    cur = 100
    used = ["include/Ifx_Types.h"] + (["include/app.h", "include/FreeRTOS.h", "FreeRTOSConfig.h", "include/semphr_compat.h"] if '"app.h"' in txt else []) + (["include/shared.h"] if '"shared.h"' in txt else [])
    for h in used:
        d = hdr[h] * (1 + (len(txt) % 5) / 10.0) * 1000 / 100
        ev.append({"pid": 1, "tid": 0, "ph": "X", "ts": cur, "dur": int(d), "name": "Source", "args": {"detail": R + "/" + h}}); cur += int(d) + 10
    ev.append({"pid": 1, "tid": 0, "ph": "M", "name": "process_name", "args": {"name": "clang"}})
    return {"traceEvents": ev, "beginningOfTime": 1760000000000000}
for r in srcs: json.dump(trace(r), open(R + "/build/obj/" + stem(r) + ".c.json", "w"))
print("srcs", len(srcs), "su", sum(len(v) for v in funcs.values()))
