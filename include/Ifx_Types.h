/* Stand-ins for the Infineon iLLD headers, so the demo parses without the iLLD installed */
#ifndef IFX_TYPES_H
#define IFX_TYPES_H
typedef unsigned char uint8; typedef unsigned short uint16; typedef unsigned int uint32; typedef int sint32; typedef float float32;
typedef volatile unsigned int IfxCpu_spinLock;
#define IFX_INTERRUPT(isr, vectabNum, prio) void isr(void)
#define IFX_ALIGN(n) __attribute__((aligned(n)))
#define NULL_PTR ((void *)0)
int  IfxCpu_acquireMutex(IfxCpu_spinLock *lock);
void IfxCpu_releaseMutex(IfxCpu_spinLock *lock);
uint32 IfxCpu_getCoreId(void);
void IfxCan_Node_sendMessage(uint32 id, const uint8 *data, uint32 len);
uint32 IfxCan_Node_readMessage(uint8 *data);
uint32 IfxVadc_getResult(uint32 ch);
void IfxGtm_Tom_setDuty(uint32 ch, float32 duty);
void IfxPort_togglePin(uint32 pin);
void IfxStm_waitTicks(uint32 ticks);
void __disable(void); void __enable(void);
#endif
