#include "ButtonSensor.h"
static uint32_t clock_ms(void *context) {
    ButtonSensor *s=context; return s->now(s->context);
}
static bool send_bytes(const uint8_t *data,size_t length,void *context) {
    ButtonSensor *s=context; return s->send(data,length,s->context);
}
static void event(const PeerEvent *e,void *context) {
    ButtonSensor *sensor=context;
    if(e->kind==PEER_STATUS) {
        Pic2Inputs_Reset(&sensor->inputs,sensor->raw,sensor->link.now(sensor->link.user));
        if(!e->synchronized) sensor->lamp=false;
    } else if(e->kind==PEER_CONTROL) sensor->lamp=e->control.lamp;
}
void ButtonSensor_Init(ButtonSensor *s,PeerNowFn now,PeerSendFn send,void *context) {
    s->raw=0xff; s->lamp=false; s->now=now; s->send=send; s->context=context;
    Pic2Inputs_Reset(&s->inputs,s->raw,now(context));
    PeerLink_Init(&s->link,PEER_SENSOR,1,clock_ms,send_bytes,event,s);
}
uint8_t ButtonSensor_Sample(ButtonSensor *s,uint8_t gpio) {
    s->raw=gpio;
    uint8_t edges=Pic2Inputs_Update(&s->inputs,gpio,s->link.now(s->link.user),PeerLink_IsSynchronized(&s->link));
    for(unsigned i=0;i<8;i++) if(edges&(1u<<i)) {
        if(!PeerLink_SendInput(&s->link,(uint8_t)i,s->inputs.changed[i])) {
            PeerLink_Fault(&s->link); break;
        }
    }
    return edges;
}
bool ButtonSensor_Lamp(const ButtonSensor *s) {
    return s->lamp && PeerLink_IsSynchronized(&s->link);
}
