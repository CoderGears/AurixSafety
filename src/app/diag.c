#include <string.h>
#include "app.h"
#include "shared.h"

uint32 g_diagCounter;
uint32 g_statusWord;

void Diag_Snapshot(char *dst, uint32 n)
{
    char tmp[480];                                  /* 480 bytes on a 512 byte stack */
    memset(tmp, 0, sizeof(tmp));
    strcpy(tmp, "snapshot");                        /* unchecked copy */
    memcpy(dst, tmp, n);
}

void DiagTask(void *arg)
{
    char out[64];
    for (;;)
    {
        uint8 *p = (uint8 *)pvPortMalloc(96u);      /* never freed */
        if (p != NULL_PTR) { p[0] = 1u; }
        Diag_Snapshot(out, sizeof(out));
        g_diagCounter++;
        vTaskDelay(pdMS_TO_TICKS(500));
    }
}
