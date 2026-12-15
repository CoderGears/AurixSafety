#include "app.h"
#include "shared.h"

/* core 2: safety monitor, bare metal */
void core2_main(void)
{
    for (;;)
    {
        Monitor_Step();
        g_cycleCount++;
        IfxStm_waitTicks(3000u);
    }
}
