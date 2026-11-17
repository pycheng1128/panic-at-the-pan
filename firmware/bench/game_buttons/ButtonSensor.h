#ifndef BUTTON_SENSOR_H
#define BUTTON_SENSOR_H
#include "PeerLink.h"
#include "Inputs.h"
typedef struct {
    PeerLink link;
    Pic2Inputs inputs;
    uint8_t raw;
    bool lamp;
    PeerNowFn now;
    PeerSendFn send;
    void *context;
} ButtonSensor;
void ButtonSensor_Init(ButtonSensor *,PeerNowFn,PeerSendFn,void *);
uint8_t ButtonSensor_Sample(ButtonSensor *,uint8_t gpio);
bool ButtonSensor_Lamp(const ButtonSensor *);
#endif
