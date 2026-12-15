#include "app.h"
#include "shared.h"

SemaphoreHandle_t mtx_bus;     /* CAN / log bus */
SemaphoreHandle_t mtx_cfg;
QueueHandle_t     q_can;

/* core 0 owns the communication stack and runs FreeRTOS */
void core0_main(void)
{
    IfxCpu_getCoreId();
    /* the bus lock is a binary semaphore: no priority inheritance (a mutex would have it) */
    mtx_bus = xSemaphoreCreateBinary();
    mtx_cfg = xSemaphoreCreateMutex();
    q_can   = xQueueCreate(16, 8);

    Can_Init();
    Ipc_SetSetpoint(0u);                            /* default setpoint at boot */
    { static const uint8 selftest[4] = { 0x02u, 0x00u, 0u, 0u }; (void)Comm_ParseCommand(selftest, 4u); }   /* boot self test of the parser */
    xTaskCreate(CommTask,   "Comm",   256, NULL_PTR, 5, NULL_PTR);
    xTaskCreate(LoggerTask, "Logger", 192, NULL_PTR, 3, NULL_PTR);
    xTaskCreate(DiagTask,   "Diag",   128, NULL_PTR, 2, NULL_PTR);
    vTaskStartScheduler();
    for (;;) { }
}
