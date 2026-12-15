#include "app.h"
#include "shared.h"

/* core 1: motor control, bare metal */
void core1_main(void)
{
    Foc_Init();
    for (;;)
    {
        Foc_Step();
        g_cycleCount = g_cycleCount + 1;           /* also incremented by core 0 and core 2 */
        if (g_safeState != 0u) { g_motorSpeed = 0u; }
    }
}
