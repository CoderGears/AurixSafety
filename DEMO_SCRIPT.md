# AURIX demo – running order (35 minutes)

Audience: embedded engineers and managers of an AURIX house (functional safety, MISRA, multicore). Goal of the session: they see that CppDepend
**connects** what they have today in separate tools (source, build, linker, trace, coverage, SBOM) and adds what is missing on AURIX: the multicore view.
Say once at the start: *all data is synthetic, the point is what CppDepend finds.*

Before the session: run the analysis once, look at every screen below, and strike from this script what you do not see (see "Expected" in the README).

| Min | Screen | What to show | What to say |
|---|---|---|---|
| 0-3 | **Dashboard, quality gate** | Project overview, the gate with a few red lines (stack, cross-core, vulnerabilities) | "One page for the whole firmware: code, build, memory, RTOS, security. The gate is yours: you decide what blocks a merge." |
| 3-8 | **AURIX multicore** | Core table (3 cores, entry points, the interrupts with their priority), then the table of data used by more than one core. Open `g_faultFlags`: two writers on two cores, no lock, lands in core 0 scratchpad | "Your tools show one core at a time. Here the tool follows the calls from `core1_main`, `core2_main`, the interrupts, and shows which data is touched by more than one core. `volatile` does not help, `__disable()` only stops one core." |
| | | `g_safeState`: **cached LMU window**. Then `g_speedSetpoint`: correctly locked, but still cached | "The lock is right, the cache is not. The cores do not keep their caches coherent. Use the non-cached alias, or manage the cache. A review does not see this." |
| 8-12 | **Trace explorer** | Three lanes (core 0, 1, 2), zoom to 1.300 s. Show the two writes of `g_faultFlags` one microsecond apart, then the line "bit 1 lost" | "Same bug, now in the trace. The static finding told you where to look, the trace shows it happened. The code and the timeline are one click apart." |
| | | Core 0 lane: Logger holds `mtx_bus` sleeping, Comm waits. Statistics: worst response 10.5 ms against 5 ms | "Priority inversion with the real timeline: who held the lock, who waited, for how long." |
| 12-17 | **RTOS** | Findings: blocking call in the CAN interrupt, `vTaskDelay` holding a lock, binary semaphore instead of a mutex, 480 byte buffer in a 512 byte task, stack check off in `FreeRTOSConfig.h` | "FreeRTOS on core 0 is checked as an RTOS, not as plain C: interrupts, locks, priorities, stacks, configuration." Stack: static worst case vs the measured watermark from the statistics. |
| 17-21 | **Memory** | Per core: DSPR/PSPR/LMU use from the map. Core 2: **94 % used** with the snapshot buffer. Stack next to it | "The map is a text file with 1 000 lines. Here: which core runs out first, which variable is the biggest, what the stacks add. Linker file and map together." |
| 21-25 | **Build health** | Ninja log: full build 28.5 s, the two incremental builds (6 s), critical path, slowest files. Time trace: costliest headers (`FreeRTOS.h`) and which files include them | "Your build takes 28 seconds here, in real projects 20 minutes. Which edge is on the critical path, which header costs the most across all files, what a change in `app.h` costs to rebuild." |
| 25-28 | **SBOM and vulnerabilities** | SBOM: four conan components, two submodules, licence column. Vulnerabilities: mbedTLS 2.16.6 with the Critical sample, zlib, lwIP | "What is in the firmware, in one list. The cyber resilience act and ISO 21434 ask for exactly this. Offline here (sample advisories, marked DEMO); online CppDepend asks OSV.dev for the real tags." Do **not** present a `DEMO-` id as a real CVE. |
| 28-31 | **Coverage and risk** | 82 % of lines, but `Comm_ParseCommand`: many branches, one tested. Risk list = complexity x no coverage | "Coverage as a percentage hides this. The parser is the place to test next. The LCOV comes from your target run." |
| 31-33 | **MISRA / CERT, architecture, AI** | MISRA C findings (macro without parentheses in `crc.c`, recursion), a CERT finding in `diag.c`. Dependency graph: the three cores and what they share. AI assistant / MCP: ask "why can `g_faultFlags` lose a bit?" | "Compliance runs on the same model: MISRA C and CERT C first, C++ too. The assistant answers from the finding, the code and the trace, not from a guess." |
| 33-35 | **Close** | One slide: what CppDepend adds on AURIX (multicore view, build, memory, trace, SBOM, compliance in one place) and what to test next | "Next step: your own TC375 firmware, your linker file, one real trace. An hour." |

## Questions you will get
* **"Is this a real AURIX project?"** No. Synthetic, to show the findings. The cross-core analysis ran on 72 Infineon iLLD examples without crash; a real customer firmware is the next test.
* **"Does it replace the compiler warnings / our static analysis?"** No: it adds the multicore, memory, build, trace and SBOM views and brings the findings of the other tools into one list.
* **"TASKING or HighTec?"** The linker reader handles both (GNU/HighTec `.lsl`/`.ld` and TASKING `.lsl`); the TASKING symbol names are approximated, check on a real project.
* **"Is the memory placement from the ELF?"** Not yet: from the linker rules and the map.
* **"Can it follow tasks started with xTaskCreate?"** The RTOS analysis does; the core analysis follows direct calls and interrupts. A real firmware may need an `*.aurix.json` file listing the entry points per core.
