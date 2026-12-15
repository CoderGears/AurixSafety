/* Legacy helpers carried over from an older project (synthetic).
   Every function below breaks a well-known MISRA C rule on purpose: the comment names the rule.
   They are the "ordinary" findings that any MISRA checker reports; the AURIX findings are in shared/ipc.c. */
#include <stdlib.h>                                  /* R21.3 / R21.7: stdlib functions used below */
#include <setjmp.h>                                  /* R21.4 */
#include "app.h"

#define LOW_LIMIT  010                               /* R7.1: octal constant (looks like 10, is 8) */
#define ABS_S(x)   ((x) < 0 ? -(x) : (x))            /* D4.9: function-like macro */

static jmp_buf s_env;

sint32 Legacy_ParseGain(const char *txt)
{
    return atoi(txt);                                /* R21.7: atoi has no error reporting */
}

uint32 Legacy_Buffer(uint32 n)
{
    uint8 *p = (uint8 *)malloc(n);                   /* R21.3: dynamic memory */
    uint32 i;
    if (p == NULL_PTR) { return 0u; }
    for (i = 0u; i < n; i++) { p[i] = (uint8)LOW_LIMIT; }
    free(p);
    return n;
}

uint32 Legacy_Classify(uint32 v)
{
    uint32 r;
    switch (v)
    {
        case 0u: r = 1u; break;
        case 1u: r = 2u;                             /* R16.3: falls through */
        case 2u: r = 3u; break;
    }                                                /* R16.4: no default; r may be unset */
    return r;
}

void Legacy_Retry(uint32 *state)
{
    uint32 tries = 0u;
retry:                                               /* R15.1: goto */
    tries++;
    if ((*state == 0u) && (tries < 3u)) { goto retry; }
}

float32 Legacy_Ramp(float32 start)
{
    float32 x;
    for (x = start; x != 10.0f; x += 0.1f) { }       /* R14.1: float loop counter, == on floats */
    return x;
}

uint32 Legacy_Pun(float32 f)
{
    union { float32 f; uint32 u; } c;                /* R19.2: union */
    c.f = f;
    return c.u;
}

uint32 Legacy_Sum(const uint32 *a, uint32 n)
{
    const uint32 *end = a + n;                       /* R18.4: pointer arithmetic */
    uint32 s = 0u;
    while (a < end) { s += *a; a++; }
    return s;
}

void Legacy_Abort(void)
{
    longjmp(s_env, 1);                               /* R21.4 */
}

uint32 Legacy_Unused(uint32 a, uint32 b)             /* R2.7: parameter b is not used */
{
    return ABS_S((sint32)a), a;                      /* R12.3: comma operator */
}
