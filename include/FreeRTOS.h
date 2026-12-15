#ifndef FREERTOS_H
#define FREERTOS_H
#include "Ifx_Types.h"
typedef void *TaskHandle_t; typedef void *SemaphoreHandle_t; typedef void *QueueHandle_t; typedef sint32 BaseType_t; typedef uint32 TickType_t; typedef uint32 UBaseType_t;
#define pdTRUE 1
#define pdFALSE 0
#define pdMS_TO_TICKS(x) ((TickType_t)(x))
#define portMAX_DELAY 0xFFFFFFFFu
#define tskIDLE_PRIORITY 0
#include "FreeRTOSConfig.h"
BaseType_t xTaskCreate(void (*fn)(void *), const char *name, uint16 stackWords, void *arg, UBaseType_t prio, TaskHandle_t *h);
void vTaskStartScheduler(void);
void vTaskDelay(TickType_t t);
SemaphoreHandle_t xSemaphoreCreateBinary(void);
SemaphoreHandle_t xSemaphoreCreateMutex(void);
BaseType_t xSemaphoreTake(SemaphoreHandle_t s, TickType_t t);
BaseType_t xSemaphoreGive(SemaphoreHandle_t s);
BaseType_t xSemaphoreGiveFromISR(SemaphoreHandle_t s, BaseType_t *woken);
QueueHandle_t xQueueCreate(UBaseType_t n, UBaseType_t size);
BaseType_t xQueueSend(QueueHandle_t q, const void *item, TickType_t t);
BaseType_t xQueueSendFromISR(QueueHandle_t q, const void *item, BaseType_t *woken);
BaseType_t xQueueReceive(QueueHandle_t q, void *item, TickType_t t);
void *pvPortMalloc(unsigned int size);
void vPortFree(void *p);
void portYIELD_FROM_ISR(BaseType_t woken);
#endif
