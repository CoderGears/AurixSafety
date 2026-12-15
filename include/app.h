#ifndef APP_H
#define APP_H
#include "FreeRTOS.h"
#include "semphr_compat.h"
extern SemaphoreHandle_t mtx_bus, mtx_cfg;
extern QueueHandle_t q_can;
void Log_Write(const char *msg);
void CommTask(void *arg); void LoggerTask(void *arg); void DiagTask(void *arg);
uint32 Comm_ParseCommand(const uint8 *frame, uint32 len);
void Can_Init(void); void Foc_Init(void); void Foc_Step(void); void Monitor_Step(void);
uint32 crc16(const uint8 *data, uint32 len);
uint32 Util_Scale(uint32 v, uint32 gain);
#endif
