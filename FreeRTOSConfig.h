#ifndef FREERTOS_CONFIG_H
#define FREERTOS_CONFIG_H
/* FreeRTOS on core 0 of the TC375, tick from STM0 */
#define configUSE_PREEMPTION               1
#define configUSE_TIME_SLICING             1
#define configCPU_CLOCK_HZ                 300000000
#define configTICK_RATE_HZ                 1000
#define configMAX_PRIORITIES               8
#define configMINIMAL_STACK_SIZE           128
#define configTOTAL_HEAP_SIZE              12288
#define configUSE_MUTEXES                  1
#define configUSE_RECURSIVE_MUTEXES        0
#define configUSE_TIMERS                   1
#define configCHECK_FOR_STACK_OVERFLOW     0   /* stack overflow goes unnoticed */
#define configUSE_MALLOC_FAILED_HOOK       0
#define configASSERT(x)
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 10
#endif
