#include "app.h"
#include "shared.h"

/* plausibility check of the motor speed, core 2 */
void Monitor_Step(void)
{
    uint32 speed = g_motorSpeed;
    uint32 sp = Ipc_GetSetpoint();
    if (g_brakeRequest != 0u) { g_safeState = 1u; }          /* CHANGE: brake request forces the safe state */
    if (speed > sp + 500u) { g_faultFlags |= 2u; g_safeState = 1u; Log_Write("safe state"); }   /* ASIL code calls the QM logger (takes a FreeRTOS lock of core 0) */
    else if (g_faultFlags == 0u) { g_safeState = 0u; }
    IfxPort_togglePin(13u);
}

/* snapshot of the last 4 s of measurements, kept in the scratchpad of core 2 */
static uint8 s_snapshot[88000] __attribute__((section(".bss_cpu2")));
void Monitor_Capture(uint32 index, uint8 value) { s_snapshot[index % sizeof(s_snapshot)] = value; }
