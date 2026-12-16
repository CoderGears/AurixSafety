#ifndef SHARED_H
#define SHARED_H
#include "Ifx_Types.h"
/* data exchanged between the three cores */
extern volatile uint32 g_motorSpeed;     /* written by core 1, read by core 0 and core 2 */
extern uint32 g_faultFlags;              /* written by core 1 and core 2 */
extern uint32 g_speedSetpoint;           /* written by core 0 (CAN command), read by core 1 */
extern uint32 g_safeState;               /* written by core 2, read by core 0 and core 1 */
extern uint32 g_cycleCount;              /* incremented by the three cores */
extern uint32 g_diagCounter;
extern uint32 g_brakeRequest;             /* CHANGE: written by a CAN command (core 0), read by the monitor (core 2) */
extern uint32 g_statusWord;
void Ipc_PostEvent(uint32 id);
void Ipc_SetSetpoint(uint32 v);
uint32 Ipc_GetSetpoint(void);
void Ipc_ReportFault(uint32 bit);
#endif
