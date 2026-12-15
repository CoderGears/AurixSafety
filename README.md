> **AurixSafety:** this copy adds a safety layer (ASIL/QM coupling, MISRA cases, a replayable change). Start with `SAFETY_MAPPING.md`. To show the CppDepend Server on this sample, follow `SERVER_TOUR.md`.

# AurixDemo – CppDepend demo for an Infineon AURIX TC375 (3 cores, FreeRTOS on core 0)

A small, deliberately flawed firmware ("motor drive with CAN command interface") with everything CppDepend needs to show **all its
embedded features in one session**: source, build data, memory map, linker script, third-party components, coverage and runtime traces of three cores.

> **All data is synthetic.** The C code is not meant to run on a board (the iLLD and FreeRTOS headers are small stand-ins), the traces come
> from a scheduler simulation, the map, the Ninja log, the compile-time traces and the vulnerability answers are written by a script.
> The advisories in `sbom-osv-cache.json` are marked `DEMO-xxxx` on purpose: they are **not real CVEs**. Say so in the demo: the point is what
> CppDepend finds and how it connects the views, not the device.

## The firmware
| Core | What runs | Files |
|---|---|---|
| 0 | FreeRTOS: `Comm` (prio 5), `Logger` (3), `Diag` (2), CAN receive interrupt (`Can0Rx_Handler`, prio 20) | `Cpu0_Main.c`, `app/*.c`, `drivers/can_drv.c` |
| 1 | Bare metal motor control `core1_main` + 2 kHz interrupt `GtmTom_Handler` (prio 50) | `Cpu1_Main.c`, `motor/foc.c` |
| 2 | Bare metal safety monitor `core2_main` (every 10 ms) | `Cpu2_Main.c`, `safety/monitor.c` |
| all | Shared data and spin lock | `shared/ipc.c`, `include/shared.h` |

## Contents
| File / folder | What it is | Feature it feeds |
|---|---|---|
| `src/` (11 .c), `include/`, `FreeRTOSConfig.h` | Firmware, stand-in headers, FreeRTOS config (stack check off) | Code, RTOS, MISRA / CERT, dependency graph |
| `compile_commands.json` | HighTec-style (`tricore-clang`) commands, `-fstack-usage -ftime-trace` | Compilation database |
| `linker/Lcf_Gcc_Tricore_Tc.lsl` | GNU linker description of the TC375 (22 regions: DSPR, PSPR, LMU cached / not cached, flash) | **AURIX multicore view**, memory |
| `build/AurixDemo.map` | GNU ld style map (per core `.bss`, `.bss_cpuN`, `.lmubss_cpu0`, one stack per core) | Memory (needs the small fix to `MapAndLinker.cs` for the AURIX section names) |
| `build/obj/*.su` | Stack usage per function | Worst-case stack per task |
| `build/obj/*.d` | Header dependencies of each file | Build health: header fan-in |
| `build/.ninja_log` | 3 builds: full (28.5 s), then two incremental (5.9 s, 6.1 s) | Build health: critical path, slow edges, trend |
| `build/obj/*.c.json` | `-ftime-trace` of each file (frontend, backend, headers) | Build health: costly headers |
| `conanfile.txt`, `.gitmodules` | Four conan components (FreeRTOS kernel, lwIP, mbedTLS, zlib) and two git submodules | SBOM |
| `sbom-osv-cache.json` | Offline answer of the vulnerability check (synthetic advisories `DEMO-0001..0006`) | Vulnerabilities without internet |
| `coverage/lcov.info` | Test run on target: 82 % of lines (only the normal path) | Coverage |
| `traces/aurix_events.csv` | Tracealyzer-style event log, 3 s, **3 cores** (`Context switch on CPU n`) | Trace explorer |
| `traces/aurix_statistics.csv` | Statistics report (CPU load, response time, stack watermark) | Measured vs static |
| `traces/aurix_heap_soak.csv` | 60 s heap capture (FreeRTOS heap 12 288 bytes) | Leak detection |
| `traces/aurix_trace_event.json` | Trace Event JSON of core 0 (250 ms window) | Open-format import |
| `gen_build.py`, `gen_trace.py`, `gen_cov.py` | The generators of all data above | Re-create with your own folder path |
| `DEMO_SCRIPT.md` | 35-minute running order | Presenter |

## Setup (5 minutes)
1. Unzip. Run `python3 gen_build.py` once: it rewrites `compile_commands.json` with the real path of the folder. (`gen_trace.py` and `gen_cov.py` only if you want other numbers.)
2. New CppDepend project: code folder = the AurixDemo folder (or load `compile_commands.json`).
3. Settings:
   * **RTOS**: profile FreeRTOS (Auto finds it). Deadlines: **Comm = 5 ms**. Heap size 12288.
   * **Memory** (Settings > Embedded Memory): set **Map file** = `build/AurixDemo.map`. There is no ELF in the kit, so the map alone is used (the Memory pages then show regions, sections, components and symbols from the map). Leave *Linker script* empty (the region list comes from the map; the `.lsl` is read by the AURIX analysis on its own and is not a GNU `.ld`). The `.su` files in `build/obj/` are found by themselves for the stack pages. If a Memory page says that no ELF and no map file was found, the map is not set: the automatic search only looks a few folders deep from the project folder, so set it explicitly.
   * **Build health**: add `build/.ninja_log` and the `build/obj/*.c.json` files.
   * **Dependency manifests**: on. Leave the online check **off** for the offline demo and copy `sbom-osv-cache.json` next to the analysis result (or into the project folder); with internet, switch the online check on to ask OSV.dev for real answers (they will differ from the sample).
   * **Coverage**: `coverage/lcov.info`.
   * **Runtime traces**: the four files in `traces/`.
4. Run the analysis. The AURIX analysis starts by itself because the code has `core0_main`, `core1_main`, `core2_main`.

## What you should see (planted issues)
**Checked** = the AURIX analyzer was run on this exact source and linker file. **Expected** = produced by the same rules as in the Keil demo, but not run on this kit: run the analysis once before you present and adjust the script to what you see.

| # | Issue | Where | Finding | Status |
|---|---|---|---|---|
| 1 | `g_motorSpeed` written by core 1, read by cores 0 and 2, no lock, `volatile` only | `ipc.c`, `foc.c`, `monitor.c` | AURIX-XCORE-01 (High) + XCORE-02 (core 1 scratchpad) | Checked |
| 2 | `g_faultFlags` read-modify-write from core 1 (`Ipc_ReportFault`) and core 2 (`Monitor_Step`), no lock, no section: lands in core 0 scratchpad | `ipc.c`, `monitor.c` | AURIX-XCORE-01 + XCORE-02 | Checked |
| 3 | `g_safeState` shared by three cores, in the **cached** LMU window | `ipc.c` | AURIX-XCORE-01 + XCORE-03 (cached window) | Checked |
| 4 | `g_speedSetpoint` correctly locked (`IfxCpu_acquireMutex`) but still in the cached window | `ipc.c` | AURIX-XCORE-03 only | Checked |
| 5 | `g_cycleCount` incremented by three cores | `Cpu1_Main.c`, `Cpu2_Main.c`, `comm.c` | AURIX-XCORE-01 | Checked |
| 6 | Blocking `xSemaphoreTake` and `Log_Write` in the CAN interrupt | `can_drv.c` | RTOS-ISR-01 (High) | Expected |
| 7 | `vTaskDelay` while holding `mtx_bus` (Logger) | `logger.c` | RTOS-PRIO-03 (High) | Expected |
| 8 | `mtx_bus` is a binary semaphore (no priority inheritance); `mtx_cfg` is a mutex | `Cpu0_Main.c` | priority inversion Comm (5) / Diag (2) / Logger (3) | Expected |
| 9 | 480 byte buffer in `DiagTask` (128 words = 512 bytes of stack) | `diag.c` | RTOS-STACK-01 (High) | Expected |
| 10 | `pvPortMalloc` in a loop, never freed (96 bytes / 500 ms) | `diag.c` | RTOS-HEAP-01, runtime RUN-HEAP-01/02 | Expected |
| 11 | Stack check, malloc-failed hook off | `FreeRTOSConfig.h` | RTOS-CFG-* (High) | Expected |
| 12 | Core 2 scratchpad nearly full (88 000 byte snapshot in 96 KB) | `monitor.c`, map | memory: core 2 DSPR about 94 % with its stack | Expected |
| 13 | `Comm_ParseCommand`: many branches, only the SET path tested | `comm.c` | coverage x complexity: top of the risk list | Expected |
| 14 | Macro `SQUARE(x) x * x` without parentheses, recursion, unchecked `strcpy`, multiple returns | `crc.c`, `diag.c`, `comm.c` | MISRA C / CERT C findings (R20.7, R17.2, STR31-C...) | Expected |
| 15 | Third-party components with known problems | `conanfile.txt` | SBOM: 4 components + 2 submodules; vulnerabilities: 6 sample advisories (1 Critical, 3 High, 2 Medium) | Expected |
| 16 | Slow files and costly headers | `build/` | build health: full build 28.5 s, slowest files `Ifx_Gtm`, `Ifx_Can`, `tasks`; `FreeRTOS.h` is the costliest header | Expected |

Runtime (traces, simulation):
* **Priority inversion on core 0.** Logger takes `mtx_bus` and sleeps 5 ms holding it; Comm (burst 3.2 ms) is delayed: **worst response 10.5 ms against the 5 ms deadline, 4 of 180 jobs late**.
* **Long interrupts:** `Can0Rx_Handler` runs 10 ms three times when the lock is contended (1.3 s, 2.1 s, 2.8 s). Average 130 µs.
* **Heap leak:** grows about 190 bytes/s from 5.2 KB, hits the 12 KB heap after about 37 s.
* **Stack:** Diag watermark 512/512 matches finding 9; Logger 520/768 is fine.
* **The lost update, on the timeline (1.300 s):** core 2 sets bit 1 of `g_faultFlags`, core 1 writes its own bit over it 1 µs later; bit 1 is gone. The event log shows both writes on two cores. This is the **link between the trace and AURIX-XCORE-01**: static finding in the code, proof in the trace.
* Cores 1 and 2 show as separate lanes (`Context switch on CPU 1`, `CPU 2`).

## Not in this demo (be honest if asked)
* **No real AURIX project.** The cross-core analysis was also run on 72 Infineon iLLD example projects without crash and without findings, but not on a customer TC375 firmware: ask Hitex for one before promising anything.
* **Memory is read from the map and the linker file.** Placement is computed from the linker rules, not from the ELF. The size of the map is synthetic.
* **No AURIX page in the GUI yet:** the cross-core findings show as issues (tool "AURIX") and in the report files (`aurix.md`, `shared.csv`, `memory.csv`).
* **Task functions started with `xTaskCreate` are not followed** by the core analysis (it follows direct calls): the demo calls the parser and the setpoint function from `core0_main` so that core 0 appears in the sharing table.
* **Vulnerability answers are samples.** Online, OSV.dev answers for the real tags; the numbers will differ.
* **Trace data is simulated**, not from a Hitex trace tool. A real capture (Tracealyzer, Lauterbach, UDE) must be tested before promising a match.
