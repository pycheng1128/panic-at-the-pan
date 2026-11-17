#include "PeerLink.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
typedef struct Endpoint Endpoint;
struct Endpoint { PeerLink link; Endpoint *peer; uint8_t wire[8192]; size_t length; unsigned inputs,sensors,statuses; uint32_t event_time; PeerControl control; bool drop; };
static uint32_t ms;
static uint32_t clock_fn(void *v) { (void)v; return ms; }
static bool send_fn(const uint8_t *b,size_t n,void *v) {
    Endpoint *e=v;
    if(e->drop) return true;
    assert(e->length+n<=sizeof e->wire); memcpy(e->wire+e->length,b,n); e->length+=n; return true;
}
static void event_fn(const PeerEvent *event,void *v) {
    Endpoint *e=v;
    if(event->kind==PEER_INPUT) { ++e->inputs; e->event_time=event->time_ms; }
    if(event->kind==PEER_SENSOR_READING) ++e->sensors;
    if(event->kind==PEER_CONTROL) e->control=event->control;
    if(event->kind==PEER_STATUS) ++e->statuses;
}
static void deliver(Endpoint *e) { size_t i,n=e->length; e->length=0; for(i=0;i<n;i++) PeerLink_ReceiveByte(&e->peer->link,e->wire[i]); }
static void init(Endpoint *a,Endpoint *b) {
    memset(a,0,sizeof *a); memset(b,0,sizeof *b); a->peer=b; b->peer=a;
    PeerLink_Init(&a->link,PEER_CONTROLLER,1,clock_fn,send_fn,event_fn,a);
    PeerLink_Init(&b->link,PEER_SENSOR,1,clock_fn,send_fn,event_fn,b);
}
static void run(Endpoint *a,Endpoint *b,unsigned ticks) {
    while(ticks--) { PeerLink_Service(&a->link); PeerLink_Service(&b->link); deliver(a); deliver(b); ++ms; }
}
static void synchronized(Endpoint *a,Endpoint *b) { run(a,b,850); assert(PeerLink_IsSynchronized(&a->link)); assert(PeerLink_IsSynchronized(&b->link)); }
int main(void) {
    Endpoint a,b; PeerControl control={true,3,true}; unsigned i;
    ms=0; init(&a,&b);
    run(&a,&b,300); assert(!PeerLink_IsSynchronized(&a.link));
    synchronized(&a,&b);
    PeerLink_SendControl(&a.link,&control); run(&a,&b,120);
    assert(b.control.lamp&&b.control.audio_enabled&&b.control.audio_zone==3);
    assert(PeerLink_SendSensor(&b.link,250,true,ms)); deliver(&b); assert(a.sensors==1);
    /* CRC damage is rejected; exact event retries once with original timestamp. */
    assert(PeerLink_SendInput(&b.link,5,ms)); uint32_t detected=ms;
    PeerLink_Service(&b.link); assert(b.length>10); b.wire[5]^=0x10; deliver(&b);
    assert(a.inputs==0); run(&a,&b,90); assert(a.inputs==1); assert((int32_t)(a.event_time-detected)<=0);
    /* Lost ACK causes replay, never duplicate input. */
    a.drop=true; assert(PeerLink_SendInput(&b.link,7,ms)); run(&a,&b,200);
    assert(a.inputs==2); a.drop=false; run(&a,&b,100); assert(a.inputs==2); assert(b.link.count==0);
    /* Delivery delay does not replace the physical detection timestamp. */
    detected=ms; assert(PeerLink_SendInput(&b.link,5,detected)); PeerLink_Service(&b.link);
    ms+=200; deliver(&b); assert(a.inputs==3); assert((int32_t)(a.event_time-detected)<=0);
    run(&a,&b,100);
    /* Queued old-round input is flushed by authoritative generation change. */
    assert(PeerLink_SendInput(&b.link,0,ms)); PeerLink_ResetSession(&a.link);
    PeerLink_Service(&a.link); deliver(&a); assert(b.link.count==0);
    run(&a,&b,200); assert(a.inputs==3);
    assert(!PeerLink_SendInput(&b.link,5,detected)); /* pre-session edge cannot be relabelled */
    /* Overflow is a visible safe fault, not silent event loss. */
    for(i=0;i<PEER_EVENT_CAPACITY;i++) assert(PeerLink_SendInput(&b.link,1,ms));
    assert(!PeerLink_SendInput(&b.link,1,ms)); assert(!PeerLink_IsSynchronized(&b.link)); assert(b.link.faults>0);
    PeerLink_SendControl(&a.link,&control); PeerLink_Service(&a.link); deliver(&a);
    assert(!b.link.synchronized); /* buffered live heartbeat must not conceal fault */
    synchronized(&a,&b);
    a.drop=b.drop=true; run(&a,&b,650); assert(!a.link.synchronized&&!b.link.synchronized);
    assert(!PeerLink_SendInput(&b.link,7,ms)); a.drop=b.drop=false; synchronized(&a,&b);
    /* Controller reset reusing epoch cannot consume pre-reset pending input. */
    assert(PeerLink_SendInput(&b.link,5,ms));
    PeerLink_Init(&a.link,PEER_CONTROLLER,b.link.epoch,clock_fn,send_fn,event_fn,&a);
    unsigned prior=a.inputs; run(&a,&b,300); assert(a.inputs==prior&&!a.link.synchronized);
    synchronized(&a,&b); assert(a.inputs==prior);
    /* Sensor reboot initiates a new controller epoch and fresh release gate. */
    uint32_t epoch=a.link.epoch;
    PeerLink_Init(&b.link,PEER_SENSOR,1,clock_fn,send_fn,event_fn,&b);
    synchronized(&a,&b); assert(a.link.epoch!=epoch);
    /* Bounded malformed frames recover at delimiter. */
    for(i=0;i<1000;i++) PeerLink_ReceiveByte(&a.link,0x11);
    PeerLink_ReceiveByte(&a.link,0x7e); run(&a,&b,200); assert(a.link.synchronized);
    ms=0xffffff00u; init(&a,&b); synchronized(&a,&b);
    assert(PeerLink_SendInput(&b.link,2,ms)); run(&a,&b,100); assert(a.inputs==1);
    puts("link tests: sync, CRC, retries, dedup, timestamp, epoch, overflow, disconnect, both reboots, framing, clock wrap passed");
    return 0;
}
