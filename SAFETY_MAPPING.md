# AurixSafety: the safety questions of the Hitex review, and what this sample shows

AurixSafety = the AurixDemo (3 cores, FreeRTOS on core 0) **plus** the changes below. **All data is synthetic.** It is not a real AURIX project and it is not
ISO 26262 evidence. It exists to answer, with something you can open, the questions a safety engineer asks. Status words: **Checked** = the AURIX analyzer
was run on exactly these sources and linker file; **Expected** = planted on purpose, run the analysis once before presenting and strike what you do not see.

## What was added to the AurixDemo
| Change | Where | Purpose |
|---|---|---|
| ASIL monitor (core 2) calls the QM logger | `src/safety/monitor.c` (`Log_Write("safe state")`) | **Freedom from interference.** A safety function depends on a QM function that takes a FreeRTOS lock of core 0 and writes buffers of core 0 |
| Ordinary MISRA C cases, one per rule, rule named in the comment | `src/util/legacy.c` (9 functions) | **Standards coverage:** R2.7, R7.1, R12.3, R14.1, R15.1, R16.3/16.4, R18.4, R19.2, R21.3, R21.4, R21.7, D4.9 |
| A change that can be replayed | `demo_changes/regression.py apply / revert` | **Baseline and trend:** one new shared variable between two analyses |
| Partition of the firmware | table below | **Architecture as evidence** (design rules) |

Existing planted issues (see `README.md`) stay: three cross-core data races, cached-window data, priority inversion, stack, heap, 82 % coverage with a risky parser, MISRA/CERT cases in `crc.c`/`diag.c`, SBOM and vulnerability samples.

## Partition used in the demo (the design intent)
| Partition | Folders | May depend on |
|---|---|---|
| **ASIL** (safety) | `src/safety/`, `src/Cpu2_Main.c` | `include/shared.h` only (the agreed interface) |
| **QM** (application) | `src/app/`, `src/drivers/`, `src/motor/` | ASIL interface, drivers, util |
| **Common** | `src/shared/`, `src/util/`, `include/` | nothing above |

Design rules to enter in the rule editor (they are written here in words; **create and test them in your CppDepend version before the demo**):
1. Nothing in `src/safety/` may call anything in `src/app/` (today: `Monitor_Step` calls `Log_Write`; the rule must fail).
2. Nothing in `src/app/` may write data owned by `src/safety/` except through `Ipc_*` (today: `Comm_ParseCommand` reaches `g_faultFlags` through `Ipc_ReportFault`).

## The questions, one by one
| # | Question (Hitex review) | Show | Status | What to say, and the honest limit |
|---|---|---|---|---|
| 1 | MISRA C: 99 rules, about 56 %, against 175 | New project for C; the MISRA rule list. Analyse `legacy.c`: one finding per planted rule | Expected | Show the real list from the product. Present coverage as a table (rule/directive, covered, partly, not decidable by a tool). Do not say "complete" unless the table says so |
| 2 | Tool qualification, ISO 26262 evidence | Not demonstrable here | n/a | CppDepend is **not qualified**. Say so. Offer: additional checker now, qualification support as a joint step. Ask what Hitex does for its own tools |
| 3 | Architecture as evidence for ISO 26262-6 (hierarchical structure, interfaces, coupling) | Dependency graph; design rule 1 fails on `Monitor_Step -> Log_Write`; the AURIX table shows `s_head`, `s_ring`, `mtx_bus` now touched by core 0 **and** core 2 | **Checked** (AURIX part: 9 -> 15 findings, 8 shared variables), rule 1 Expected | A report that shows an ASIL function reaching a QM function and the data it drags in is the kind of evidence the architecture review asks for. Not a certificate |
| 4 | "A Copilot prompt gives the same list" | Run the analysis twice on the same sources: identical result. Then apply the regression: exactly one new shared variable | **Checked** (`g_brakeRequest`: 15 -> 17 findings) | Repeatability, rules, baseline, CI gate. A prompt gives a different answer each time and no baseline |
| 5 | Baseline, trends, audit | `python3 demo_changes/regression.py apply`, analyse, compare with the first result. `revert` to go back | **Checked** | Show what exists in the product today (compare with baseline, history, quality gate). Where there is no web review portal, say so |
| 6 | RTOS: only FreeRTOS and Zephyr | RTOS findings on core 0 (blocking call in the ISR, lock held while sleeping, stack, heap) | Expected | Safety-certified RTOS (SafeRTOS, AUTOSAR OS, others) are not covered. Ask which ones Hitex customers use: that decides what to build |
| 7 | Design enforcement becomes debt | Two rules above: small, versioned, reviewed. Show them failing today and passing after the fix | Expected | Start with 2 to 3 rules per partition, keep them in the repository, review them like code |
| 8 | Smart Code City / technical debt | Use as navigation. Then the ranked list: complexity x no coverage (`Comm_ParseCommand`) | Expected | The ranked list is the actionable part, the city is how you explore it |
| 9 | AI assistants and data security | Show the AI features **off**; then on with a local or company-approved model | Expected | Say what leaves the machine and what does not. MCP runs where the customer decides |

## Replay (10 minutes)
1. Analyse `AurixSafety` (settings as in `README.md`). Keep the result as the baseline.
2. `python3 demo_changes/regression.py apply`, analyse again, compare: `g_brakeRequest` is new.
3. `python3 demo_changes/regression.py revert`.
4. If the paths in `compile_commands.json` are wrong: `python3 gen_build.py`.
