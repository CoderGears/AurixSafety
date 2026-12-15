#include "app.h"
#include "shared.h"

static float32 s_duty;

void Foc_Init(void) { s_duty = 0.0f; }

void Foc_Step(void)
{
    uint32 sp = Ipc_GetSetpoint();                  /* written by the CAN task on core 0 */
    uint32 raw = IfxVadc_getResult(3u);
    s_duty = (float32)Util_Scale(sp, raw) / 1000.0f;
    IfxGtm_Tom_setDuty(1u, s_duty);
}

/* 2 kHz current loop (demo timing), core 1 */
IFX_INTERRUPT(GtmTom_Handler, 1, 50)
{
    g_motorSpeed = IfxVadc_getResult(7u);           /* read by core 0 and core 2 */
    if (g_motorSpeed > 5000u) { Ipc_ReportFault(1u); }
    g_cycleCount++;
}
