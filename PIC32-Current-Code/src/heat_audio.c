#include "board.h"
#include "heat_audio.h"
#include "sizzle.h"
#include <stddef.h>

#define AUDIO_PIN (1u << 15) /* RB15, DIP 26 */
#define PWM_COUNTS 256u
#define PWM_CENTER (PWM_COUNTS / 2u)
#define SAMPLE_COUNTS (20000000u / SIZZLE_SAMPLE_HZ)
#define HOT_BELOW_MM 150u
#define COOL_ABOVE_MM 280u
#define ZONE_CONFIRM_SAMPLES 3u

static volatile HeatZone heat_zone;
static HeatZone pending_zone;
static unsigned pending_samples;

void heat_audio_start(void)
{
    ANSELBCLR = AUDIO_PIN;
    LATBCLR = AUDIO_PIN;
    TRISBCLR = AUDIO_PIN;
    pps_unlock();
    RPB15R = 5u; /* OC1 */
    pps_lock();

    T2CON = 0;
    TMR2 = 0;
    PR2 = PWM_COUNTS - 1u; /* 78.125 kHz at 20 MHz PBCLK. */
    OC1CON = 0;
    OC1R = PWM_CENTER;
    OC1RS = PWM_CENTER;
    OC1CONbits.OCM = 6u; /* PWM on Timer2 with the fault input disabled. */
    T2CONbits.ON = 1;
    OC1CONbits.ON = 1;

    T3CON = 0;
    TMR3 = 0;
    PR3 = SAMPLE_COUNTS - 1u; /* 12.5 kHz audio sample rate. */
    IPC3bits.T3IP = 2;
    IPC3bits.T3IS = 0;
    IFS0CLR = _IFS0_T3IF_MASK;
    IEC0SET = _IEC0_T3IE_MASK;
    INTCONSET = _INTCON_MVEC_MASK;
    T3CONbits.ON = 1;
    __builtin_enable_interrupts();
}

void heat_audio_play_startup_cue(void)
{
    heat_zone = HEAT_RIGHT;
    delay_us((1000000u / SIZZLE_SAMPLE_HZ) * CUE_TOTAL_SAMPLES);
    heat_zone = HEAT_SILENT;
}

const char *heat_audio_update(uint32_t distance_mm)
{
    static const char *const messages[] = {
        "HEAT: no valid distance\r\n", "HEAT: not enough\r\n",
        "HEAT: just right\r\n", "HEAT: too much\r\n"
    };
    HeatZone next = HEAT_SILENT;
    if (distance_mm != 0u) {
        if (distance_mm < HOT_BELOW_MM) {
            next = HEAT_HIGH;
        } else if (distance_mm > COOL_ABOVE_MM) {
            next = HEAT_LOW;
        } else {
            next = HEAT_RIGHT;
        }
    }

    /* Require several agreeing readings before switching the sound. */
    if (next == heat_zone) {
        pending_samples = 0;
        return NULL;
    }
    if (next != pending_zone) {
        pending_zone = next;
        pending_samples = 0;
    }
    if (++pending_samples < ZONE_CONFIRM_SAMPLES) {
        return NULL;
    }
    heat_zone = next;
    pending_samples = 0;
    return messages[next];
}

void __ISR(_TIMER_3_VECTOR, IPL2SOFT) heat_audio_sample(void)
{
    static SizzleState state = SIZZLE_INITIAL_STATE;
    OC1RS = (unsigned)((int)PWM_CENTER + sizzle_sample(&state, heat_zone));
    IFS0CLR = _IFS0_T3IF_MASK;
}
