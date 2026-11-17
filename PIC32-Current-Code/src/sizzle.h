#ifndef SIZZLE_H
#define SIZZLE_H

#include <stdint.h>

typedef enum {
    HEAT_SILENT, HEAT_LOW, HEAT_RIGHT, HEAT_HIGH
} HeatZone;

#define SIZZLE_VOICES 8u
#define SIZZLE_INITIAL_STATE {.noise = 0x963DB54Du}
#define SIZZLE_SAMPLE_HZ 12500u
enum {
    CUE_NOTE_SAMPLES = 1550, CUE_GAP_SAMPLES = 220, CUE_RAMP_SAMPLES = 40,
    CUE_TOTAL_SAMPLES = 2 * CUE_NOTE_SAMPLES + CUE_GAP_SAMPLES
};

typedef struct {
    uint16_t phase;
    uint16_t rate;
    uint16_t envelope;
    uint8_t decay;
    uint8_t age;
} OilDrop;

typedef struct {
    uint32_t noise;
    int fast;
    int slow;
    int level;
    int flare;
    int steam;
    int steam_target;
    HeatZone last_zone;
    unsigned cue_age;
    uint16_t cue_phase;
    OilDrop drops[SIZZLE_VOICES];
} SizzleState;

static inline int sine_sample(uint16_t phase)
{
    static const int8_t sine[] = {
          0,  25,  49,  71,  90,  106,  117,  125,
        127, 125, 117, 106,  90,   71,   49,   25,
          0, -25, -49, -71, -90, -106, -117, -125,
       -127,-125,-117,-106, -90,  -71,  -49,  -25
    };
    return sine[phase >> 11];
}

/* Each drop starts with a snap and falls into a short, lower bubble sound. */
static inline int oil_drop_sample(OilDrop *drop, int snap, int bubble)
{
    if (drop->envelope < 256u) {
        return 0;
    }

    int amplitude = drop->envelope >> 8;
    int ring = sine_sample(drop->phase);
    /* The dry attack gives way to a damped, descending bubble. */
    int texture = (2 * bubble + ring) / 3;
    if (drop->age < 16u) {
        texture += 2 * snap * (16 - (int)drop->age) / 16;
        if (drop->age < 4u) {
            amplitude = amplitude * (int)drop->age / 4;
        }
        ++drop->age;
    }
    drop->phase += drop->rate;
    drop->rate -= drop->rate >> 6;
    drop->envelope -= (drop->envelope * (unsigned)drop->decay >> 8) + 1u;
    return texture * amplitude / 128;
}

static inline int heat_cue_sample(SizzleState *state, HeatZone zone)
{
    static const struct {
        unsigned hz[2];
        int volume;
    } cues[] = {
        {{   0,    0},  0},
        {{ 587,  392}, 32},
        {{ 523,  784}, 39},
        {{ 880,  880}, 45}
    };

    if (zone != state->last_zone) {
        state->last_zone = zone;
        state->cue_age = 0;
        state->cue_phase = 0;
    }
    if (zone == HEAT_SILENT || state->cue_age >= CUE_TOTAL_SAMPLES) {
        return 0;
    }

    const unsigned age = state->cue_age++;
    const unsigned note = age >= CUE_NOTE_SAMPLES + CUE_GAP_SAMPLES;
    const unsigned position = note ? age - CUE_NOTE_SAMPLES - CUE_GAP_SAMPLES : age;
    if (position >= CUE_NOTE_SAMPLES) {
        return 0;
    }
    if (position == 0u) {
        state->cue_phase = 0;
    }
    /* A quick strike excites the upper partials, which fade before the fundamental. */
    const int remaining = (int)(CUE_NOTE_SAMPLES - position) * 256 / CUE_NOTE_SAMPLES;
    const int decay = remaining * remaining / 256;
    const int attack = position < CUE_RAMP_SAMPLES ? (int)position * 256 / CUE_RAMP_SAMPLES : 256;
    state->cue_phase += (uint16_t)(cues[zone].hz[note] * 65536u / SIZZLE_SAMPLE_HZ);
    const int fundamental = sine_sample(state->cue_phase);
    const int partials = sine_sample((uint16_t)(2u * state->cue_phase)) / 4
                       + sine_sample((uint16_t)(3u * state->cue_phase)) / 8;
    const int bell = fundamental + partials * decay / 256;
    return bell * cues[zone].volume * (attack * decay / 256) / (128 * 256);
}

/* Returns a signed 8-bit sample for the PWM output or the Mac preview. */
static inline int sizzle_sample(SizzleState *state, HeatZone zone)
{
    static const struct {
        unsigned drops;
        unsigned clusters;
        unsigned steam_bursts;
        int strength;
        unsigned rate;
        unsigned decay;
        int bed;
        int hiss;
    } profiles[] = {
        {   0,  0, 0,  0,    0,  0,  0,  0 },
        {  44,  0, 0, 19, 2200,  6,  0,  0 },
        { 410, 20, 4, 34, 3300,  7, 17,  4 },
        {1030, 35, 9, 42, 4700,  9, 26,  9 }
    };

    uint32_t noise = state->noise;
    noise ^= noise << 13;
    noise ^= noise >> 17;
    noise ^= noise << 5;
    state->noise = noise;
    const int raw = (int)(noise >> 24) - 128;
    state->fast += (raw * 256 - state->fast) / 3;
    state->slow += (raw * 256 - state->slow) / 12;
    const int snap = raw - state->fast / 256;
    const int bubble = (state->fast - state->slow) / 128;

    /* Short clusters of bubbles sit under longer swells of steam. */
    if (((noise >> 8) & 0xffffu) < profiles[zone].clusters) {
        state->flare = 24576 + (int)(noise >> 24) * 96;
    }
    state->flare -= (state->flare + 2047) / 2048;
    if (((noise >> 16) ^ (noise & 0xffffu)) < profiles[zone].steam_bursts) {
        state->steam_target = 24576 + (int)(noise & 0xffu) * 128;
    }
    state->steam_target -= (state->steam_target + 4095) / 4096;
    state->steam += (state->steam_target - state->steam) / 320;

    const unsigned activity = profiles[zone].drops;
    const unsigned steam = (unsigned)state->steam >> 8;
    const unsigned cluster = (unsigned)state->flare >> 8;
    if ((noise & 0xffffu) < activity + activity * (cluster + steam) / 96u) {
        OilDrop *quietest = &state->drops[0];
        for (unsigned i = 1; i < SIZZLE_VOICES; ++i) {
            if (state->drops[i].envelope < quietest->envelope) {
                quietest = &state->drops[i];
            }
        }
        const unsigned variation = noise >> 24;
        if (quietest->envelope < 512u) {
            quietest->phase = 0;
            quietest->rate = profiles[zone].rate + variation * 28u;
            quietest->envelope = (profiles[zone].strength + (variation >> 3)) * 256;
            quietest->decay = profiles[zone].decay + (variation & 7u);
            quietest->age = 0;
        }
    }

    int pops = 0;
    for (unsigned i = 0; i < SIZZLE_VOICES; ++i) {
        pops += oil_drop_sample(&state->drops[i], snap, bubble);
    }

    /* Steam lifts the brighter frequencies above the low bubbling bed. */
    const int bed_gain = profiles[zone].bed;
    const int hiss_gain = profiles[zone].hiss;
    const int bed = (bubble * (bed_gain + bed_gain * (int)cluster / 192)
                    + snap * (hiss_gain + hiss_gain * (int)steam / 48)) / 128;
    const int target = zone == HEAT_SILENT ? 0 : 256 * 256;
    state->level += (target - state->level) / 128;
    const int cue = heat_cue_sample(state, zone);
    const int during_cue = state->cue_age > 0u && state->cue_age < CUE_TOTAL_SAMPLES;
    const int texture = (bed + pops) * (state->level / 256) / 256;
    int sample = cue + (during_cue ? texture / 2 : texture);
    if (sample > 88) {
        sample = 88 + (sample - 88) / 6;
    } else if (sample < -88) {
        sample = -88 + (sample + 88) / 6;
    }
    if (sample < -128) {
        return -128;
    }
    if (sample > 127) {
        return 127;
    }
    return sample;
}

#endif
