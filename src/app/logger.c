#include "app.h"
#include "shared.h"

static char s_ring[2048];
static uint32 s_head;

/* takes the bus lock: must not be called from an interrupt */
void Log_Write(const char *msg)
{
    xSemaphoreTake(mtx_bus, 20u);
    for (uint32 i = 0u; msg[i] != 0 && s_head < sizeof(s_ring); i++) { s_ring[s_head++] = msg[i]; }
    xSemaphoreGive(mtx_bus);
}

void LoggerTask(void *arg)
{
    for (;;)
    {
        xSemaphoreTake(mtx_bus, portMAX_DELAY);
        s_head = 0u;
        vTaskDelay(pdMS_TO_TICKS(5));              /* sleeps while holding the bus lock */
        xSemaphoreGive(mtx_bus);
        vTaskDelay(pdMS_TO_TICKS(95));
    }
}
