#ifndef HEAT_AUDIO_H
#define HEAT_AUDIO_H

#include <stdint.h>

void heat_audio_start(void);
void heat_audio_play_startup_cue(void);
const char *heat_audio_update(uint32_t distance_mm);

#endif
