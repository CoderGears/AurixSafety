#include "app.h"

#define SQUARE(x)  x * x                            /* parameter not in parentheses */
#define MAX_U(a, b) ((a) > (b) ? (a) : (b))

uint32 crc16(const uint8 *data, uint32 len)
{
    uint32 crc = 0xFFFFu;
    for (uint32 i = 0u; i < len; i++)
    {
        crc ^= (uint32)data[i] << 8;
        for (uint32 b = 0u; b < 8u; b++) { crc = (crc & 0x8000u) ? ((crc << 1) ^ 0x1021u) : (crc << 1); }
    }
    return crc & 0xFFFFu;
}

uint32 Util_Scale(uint32 v, uint32 gain)
{
    uint32 a = SQUARE(v + 1u);                      /* expands to v + 1u * v + 1u */
    return MAX_U(a, gain);
}

static uint32 fact(uint32 n) { return (n <= 1u) ? 1u : n * fact(n - 1u); }    /* recursion */
uint32 Util_Fact(uint32 n) { return fact(n); }
