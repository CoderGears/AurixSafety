#include "app.h"
#include "shared.h"

/* where the data lives: some of it has a section, some takes the linker default */
volatile uint32 g_motorSpeed __attribute__((section(".bss_cpu1")));      /* private scratchpad of core 1 */
uint32 g_faultFlags;                                                      /* no section: default (core 0 scratchpad) */
uint32 g_speedSetpoint __attribute__((section(".lmubss_cpu0")));          /* LMU, cached window */
uint32 g_safeState __attribute__((section(".lmubss_cpu0")));              /* LMU, cached window */
uint32 g_cycleCount;
uint32 g_brakeRequest __attribute__((section(".lmubss_cpu0")));          /* CHANGE: LMU, cached window, no lock */
static volatile IfxCpu_spinLock s_lock;

void Ipc_SetSetpoint(uint32 v)
{
    if (IfxCpu_acquireMutex(&s_lock)) { g_speedSetpoint = v; IfxCpu_releaseMutex(&s_lock); }
}

uint32 Ipc_GetSetpoint(void)
{
    uint32 v = 0u;
    if (IfxCpu_acquireMutex(&s_lock)) { v = g_speedSetpoint; IfxCpu_releaseMutex(&s_lock); }
    return v;
}

void Ipc_ReportFault(uint32 bit)
{
    g_faultFlags = g_faultFlags | bit;              /* no lock: core 1 and core 2 */
}
