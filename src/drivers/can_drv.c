#include "app.h"
#include "shared.h"

void Can_Init(void) { }

/* CAN receive interrupt of core 0 */
IFX_INTERRUPT(Can0Rx_Handler, 0, 20)
{
    uint8 frame[8];
    BaseType_t woken = pdFALSE;
    (void)IfxCan_Node_readMessage(frame);
    xSemaphoreTake(mtx_bus, 10u);                   /* blocking call in an interrupt */
    Log_Write("rx");                                /* takes the same lock */
    xSemaphoreGive(mtx_bus);
    xQueueSendFromISR(q_can, frame, &woken);
    g_statusWord = frame[0];                        /* also written by a task */
    portYIELD_FROM_ISR(woken);
}
