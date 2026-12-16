#include "app.h"
#include "shared.h"

static uint8 s_rx[8];

/* decodes one CAN command frame: many branches, only the SET path is tested */
uint32 Comm_ParseCommand(const uint8 *frame, uint32 len)
{
    uint32 result = 0u;
    if (frame == NULL_PTR || len < 2u) { return 0xFFu; }
    switch (frame[0])
    {
        case 0x01:
            if (len == 4u && crc16(frame, 2u) == ((uint32)frame[2] << 8 | frame[3])) { Ipc_SetSetpoint((uint32)frame[1] * 10u); result = 1u; }
            else { result = 0xE1u; }
            break;
        case 0x02:
            if (frame[1] == 0u) { result = g_motorSpeed; }
            else if (frame[1] == 1u) { result = g_faultFlags; }
            else if (frame[1] == 2u) { result = g_safeState; }
            else { result = 0xE2u; }
            break;
        case 0x03:
            if (frame[1] > 100u) { result = 0xE3u; }
            else if (frame[1] > 80u && g_safeState != 0u) { result = 0xE4u; }
            else { g_statusWord = frame[1]; result = 3u; }
            break;
        case 0x04:
            for (uint32 i = 0u; i < len && i < 8u; i++) { if (frame[i] == 0xFFu) { result++; } else if (frame[i] == 0xAAu) { result += 2u; } }
            break;
        case 0x05:
            if (len > 6u) { Ipc_ReportFault(frame[1]); result = 5u; } else { result = 0xE5u; }
            break;
        case 0x06:
            result = (frame[1] != 0u) ? ((frame[2] != 0u) ? 6u : 7u) : ((frame[3] != 0u) ? 8u : 9u);
            break;
        case 0x07:
            g_brakeRequest = frame[1];                        /* CHANGE: new command */
            result = 7u;
            break;
        default:
            result = 0xFFu;
            break;
    }
    return result;
}

void CommTask(void *arg)
{
    for (;;)
    {
        if (xQueueReceive(q_can, s_rx, portMAX_DELAY) == pdTRUE)
        {
            xSemaphoreTake(mtx_bus, portMAX_DELAY);
            (void)Comm_ParseCommand(s_rx, 8u);
            xSemaphoreGive(mtx_bus);
            g_cycleCount = g_cycleCount + 1u;
            Log_Write("command");
        }
    }
}
