# CppDepend Server tour on the AurixSafety sample

A 30-minute walk through the CppDepend Server, using only the product: the desktop application (or console) analyses the sample, the result is uploaded to the server, and everything else happens in the web pages.
**All data is synthetic**: AurixSafety is a made-up AURIX TC375 firmware (3 cores, FreeRTOS on core 0). It is not a real project and nothing here is ISO 26262 evidence.

## The questions this tour answers
These are the questions a safety team asks of a code-analysis tool. Each one has a step below, with what to show and what we say honestly.

| # | Question | Step |
|---|---|---|
| 1 | How much of MISRA C is checked? | 4 |
| 2 | Is the tool qualified? What can be used as evidence? | 5 |
| 3 | Architecture as evidence for ISO 26262-6 (structure, interfaces, coupling) | 6 |
| 4 | "A prompt gives the same list": repeatability, baseline, audit | 7, 8 |
| 5 | Review portal: dashboards, review workflow, trends, central results | 2, 3, 8, 9 |
| 6 | RTOS: only FreeRTOS and Zephyr | 10 |
| 7 | Design rules become debt | 6 |
| 8 | Visualisation versus an actionable list | 11 |
| 9 | AI assistants, data security, deployment | 12 |

## Before you start
1. Get the sample: clone the AurixSafety repository (`git clone --recurse-submodules` if you want the third-party folders).
2. Open `compile_commands.json` paths: if the folder is not `/home/claude/AurixSafety`, run `python3 gen_build.py` once.
3. Start the CppDepend Server and sign in as the administrator.

## 1. Analyse the sample and upload the result
In the desktop application, create a **C** project from `compile_commands.json`, with the linker file `linker/Lcf_Gcc_Tricore_Tc.lsl` and the map `build/AurixDemo.map` (settings in `README.md`). Run the analysis. Upload the result to the server, to a project named `AurixSafety` (from the application, or with the console and an access token).
*Say:* the analysis runs where the code is built; the server keeps the results, the decisions and the history.

## 2. The team: users, roles, tokens (Administration)
Create four users: an administrator, two reviewers and a developer. Show the roles (administrator, reviewer, user, viewer) and create an access token for the build machine.
*Answers question 5:* who may upload, who may decide, who may only read.

## 3. Projects, trends and the review workflow
- **Projects**: the card of `AurixSafety` with its result and trend.
- **Project settings** (administrator): the source folder, who can reach the project, the shared configuration, the quality rules.
- **Findings**: filter by category and owner, search `AURIX`, `RTOS`, `MISRA`.
- Open one finding. Set an owner, change its status (*To fix*, *Justified*, *Not a defect*), and write a comment that mentions a colleague with `@name`. The finding keeps its history: who decided what and when.
- **My findings** (as the developer): the badge counts the findings assigned and the mentions.
- **Source viewer**: "open code" shows the file with the markers of every finding in it.
*Answers question 5:* review collaboration and central result management in a web portal.

## 4. MISRA C coverage, shown as a table
Open **Compliance** for the sample. Findings of `src/util/legacy.c` give one MISRA C:2025 finding per planted rule (R2.7, R7.1, R9.1, R12.3, R14.1, R15.1, R16.3, R16.4, R18.4, R19.2, R21.3, R21.4, R21.7, D4.9) and `crc.c` adds R17.2 and R20.7. Show the list of guidelines of the product (checked, partly checked, not decidable by a tool).
*Say:* the number of rules checked is whatever the table shows today. Rules checked only partly are listed as such, and what a tool cannot decide stays with manual review. We do not call the coverage complete unless the table says so. If the safety team needs a rule that is missing, that is the input that decides what we build next.

## 5. Qualification: what we say
CppDepend is **not a qualified tool**, and this tour does not claim it. ISO 26262-6 (Table 7, 1h) lists static code analysis and compliance with coding guidelines as recommended methods, and an additional checker that finds defects and rule violations has a value of its own. The Compliance page states it on its first lines.
*Offer:* qualification support as a joint step with a partner who knows the customers' needs and the assessment practice.

## 6. Architecture as evidence, and design rules that stay small
The partition of the sample is in `SAFETY_MAPPING.md`: ASIL (`src/safety`), QM (`src/app`, `src/drivers`, `src/motor`) and common code.
- Open the finding `AURIX-FFI-01`: `Monitor_Step` (ASIL, core 2) calls `Log_Write`, a QM function that takes a FreeRTOS lock of core 0. Show it in the dependency graph of the desktop application.
- In the rule editor, create the two design rules of `SAFETY_MAPPING.md`: nothing in `src/safety` calls `src/app`, and nothing in `src/app` writes data owned by `src/safety` except through `Ipc_*`. The first one fails today.
- Show the AURIX tables: `s_head`, `s_ring` and `mtx_bus` are now touched by core 0 **and** core 2.
*Say:* this is the kind of report an architecture review asks for (hierarchical structure, interfaces, coupling). It supports the argument, it is not a certificate. Keep the rules few: two or three per partition, in the repository, reviewed like code, so the rule set does not become debt of its own.

## 7. Repeatability, baseline and pull request checks
1. Analyse the same sources twice and upload both: the results are identical. A prompt gives a different answer at each run and keeps no baseline.
2. Set the first analysis as the **baseline**. Run `python3 demo_changes/regression.py apply` (one new shared variable, `g_brakeRequest`), analyse and upload again. The server shows exactly one new cross-core finding.
3. Open **PR checks**. The limits (Mandatory 0, Required 0, other standards and tools 0) make the check fail on that change. Show the GitHub Actions or GitLab CI snippet on the page: the build calls the server, and the pull request gets the verdict and a comment.
4. Run `python3 demo_changes/regression.py revert`.

## 8. Trends, activity and audit
- **Trends** and **Compliance**: open findings over time, by category, by decision.
- **Activity**: who decided what, when.
- **Administration**: the audit log and a backup of the server.
*Answers questions 4 and 5:* trend analysis, baselining and audit support, with the history in one place.

## 9. Dashboards for management
The **Dashboard** page shows all projects together: how many are open, how many are decided, how the gate stands. Export the compliance overview as a report or CSV for an audit.

## 10. RTOS findings on core 0
Search `RTOS` in Findings: a blocking call in the CAN interrupt (`RTOS-ISR-01`), a lock held while sleeping (`RTOS-PRIO-03`), a 480 byte buffer on a 512 byte stack (`RTOS-STACK-01`), a heap that is never freed (`RTOS-HEAP-01`), and the configuration findings of `FreeRTOSConfig.h` (stack check and malloc-failed hook off).
*Say:* FreeRTOS and Zephyr are covered. Safety-certified RTOS (SafeRTOS, AUTOSAR OS and others) are not. Which ones the customers use decides what we build.

## 11. From a picture to a list
Use Smart Code City only to find your way around. The actionable part is the ranked list: complexity x missing coverage puts `Comm_ParseCommand` (many branches, only the SET path tested) at the top (`COV-RISK-01`). Open it in the source viewer.
*Say:* the city is how you explore, the list is what you act on.

## 12. AI assistants and data security
Show the AI features **switched off**, which is the default state to start with, then switched on with a model that your company has approved. Say precisely what leaves the machine and what does not, and where the MCP server runs: it is the customer who decides, inside their own network.
*Say:* the value is not another chat window, it is the analysis result (rules, baseline, traceability) that the assistant can use. Check these statements against the settings of your version before the demo.

## What this tour does not show
- Tool qualification and ISO 26262 evidence: not available today (step 5).
- Safety-certified RTOS support (step 10).
- The AURIX tables are in the desktop application; the web server shows the findings.
- The vulnerability samples are synthetic (`DEMO-0001` to `DEMO-0006`, not real CVEs); a live check uses the real advisory database.
