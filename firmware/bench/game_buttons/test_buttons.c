/* Real GameSM + IngredientSM + ScoreSM + UART adapter; fake hardware and ES queue/timers.
 * Dispatch the same higher-priority-first ordering as the course framework.
 */
#include "BenchIO.h"
#include "GameButtons.h"
#include "ButtonSensor.h"
#include "PeerUart.h"
#include "GameSM.h"
#include "IngredientSM.h"
#include "ScoreSM.h"
#include <string.h>
#include "GameConfig.h"
#include "ScoreTimerDisplay.h"
#include "ES_Framework.h"
#include "xc.h"
#include <assert.h>
#include <stdio.h>

#if NUM_SERVICES != 3
#error "This integration fixture requires the three-service bench configuration."
#endif
HostUARTStatus U1STAbits;
uint32_t U1STACLR, U1RXREG;
static uint32_t clock_ms;
static struct { ES_Event_t events[32]; unsigned head, count; } queues[3];
static struct { bool active; uint32_t due; } timers[16];
static int reject_priority = -1;
static unsigned remaining, score;
static bool banner_mode;
uint16_t ES_Timer_GetTime(void) { return (uint16_t)clock_ms; }
uint8_t Terminal_ReadByte(void)
{
    assert(U1STAbits.URXDA); U1STAbits.URXDA = 0; return (uint8_t)U1RXREG;
}
void Terminal_MoveBuffer2UART(void) {}
bool ScoreTimerDisplay_Init(const ScoreTimerDisplay_Config *c) { return c != 0; }
ScoreTimerDisplay_State ScoreTimerDisplay_Service(void) { return SCORE_TIMER_IDLE; }
bool ScoreTimerDisplay_ShowLabels(void) { banner_mode = false; return true; }
bool ScoreTimerDisplay_SetScore(int32_t n) { assert(!banner_mode && n >= 0 && n <= 50); score = (unsigned)n; return true; }
bool ScoreTimerDisplay_SetTimerSeconds(uint32_t n) { assert(n <= 60); remaining = n; return true; }
bool ScoreTimerDisplay_SetBanner(const char *s, int16_t x)
{
    assert(s && x >= -(int)strlen(s) * 8 && x <= 32); banner_mode = true; return true;
}
bool ES_PostToService(uint8_t priority, ES_Event_t event)
{
    assert(priority < 3);
    if (priority == reject_priority || queues[priority].count == 32) return false;
    queues[priority].events[(queues[priority].head + queues[priority].count++) % 32] = event;
    return true;
}
ES_TimerReturn_t ES_Timer_InitTimer(uint8_t timer, uint16_t delay)
{
    assert(timer < 16 && delay > 0);
    timers[timer].active = true; timers[timer].due = clock_ms + delay;
    return ES_Timer_OK;
}
ES_TimerReturn_t ES_Timer_StopTimer(uint8_t timer)
{
    assert(timer < 16); timers[timer].active = false; return ES_Timer_OK;
}
static bool dispatch(unsigned p)
{
    assert(queues[p].count);
    ES_Event_t event = queues[p].events[queues[p].head];
    queues[p].head = (queues[p].head + 1) % 32; --queues[p].count;
    ES_Event_t result = p == 2 ? SERV_2_RUN(event) : p == 1 ? SERV_1_RUN(event) : SERV_0_RUN(event);
    if (result.EventType == ES_ERROR) return false;
    assert(result.EventType == ES_NO_EVENT);
    return true;
}
static bool drain(void)
{
    unsigned guard = 200;
    while (queues[0].count || queues[1].count || queues[2].count) {
        assert(guard--);
        unsigned p = queues[2].count ? 2 : queues[1].count ? 1 : 0;
        if (!dispatch(p)) return false;
    }
    return true;
}
static void tick(void)
{
    ++clock_ms;
    /* Deliberately queue idle before game tick at simultaneous expiration. */
    for (int t = 15; t >= 0; --t) {
        if (timers[t].active && clock_ms == timers[t].due) {
            timers[t].active = false;
            assert(PostGameSM((ES_Event_t){ES_TIMEOUT, (uint16_t)t}));
        }
    }
}
static ButtonSensor sensor;
static uint8_t gpio=0xff;
static bool connected=true;
static struct { uint8_t bytes[4096]; unsigned count; } to_pic1,to_pic2;
static uint32_t sensor_now(void *unused) { (void)unused; return clock_ms; }
static bool sensor_send(const uint8_t *data,size_t size,void *unused) {
    (void)unused;
    if(!connected) return true;
    assert(size+to_pic1.count<=sizeof to_pic1.bytes);
    memcpy(to_pic1.bytes+to_pic1.count,data,size); to_pic1.count+=(unsigned)size; return true;
}
void PeerUart_Init(void) {}
PeerUartStats PeerUart_GetStats(void) { return (PeerUartStats){0}; }
bool PeerUart_Send(const uint8_t *data,size_t size,void *unused) {
    (void)unused;
    if(!connected) return true;
    assert(size+to_pic2.count<=sizeof to_pic2.bytes);
    memcpy(to_pic2.bytes+to_pic2.count,data,size); to_pic2.count+=(unsigned)size; return true;
}
void PeerUart_Service(PeerLink *controller) {
    for(unsigned i=0;i<to_pic2.count;i++) PeerLink_ReceiveByte(&sensor.link,to_pic2.bytes[i]);
    to_pic2.count=0;
    for(unsigned i=0;i<to_pic1.count;i++) PeerLink_ReceiveByte(controller,to_pic1.bytes[i]);
    to_pic1.count=0;
}
static bool cycle(void) {
    tick();
    ButtonSensor_Sample(&sensor,gpio);
    PeerLink_Service(&sensor.link);
    CheckGameBenchIO();
    return drain();
}
static void step(uint32_t duration) { while(duration--) assert(cycle()); }
static void send_key(char c) { U1STAbits.URXDA=1; U1RXREG=(uint8_t)c; CheckGameBenchIO(); }
static void key(char c) { send_key(c); assert(drain()); }
static void press(uint8_t bit) { gpio&=(uint8_t)~bit; step(150); }
static void release(uint8_t bit) { gpio|=bit; step(150); }
static uint32_t cooking_start;
static void begin(void) {
    assert(QueryGameSM()==GAME_WELCOME);
    assert(!ButtonSensor_Lamp(&sensor));
    release(0xa0); press(0x80);
    assert(QueryGameSM()==GAME_DISH_INTRO);
    assert(!ButtonSensor_Lamp(&sensor));
    release(0x80);
    while(QueryGameSM()==GAME_DISH_INTRO) step(1);
    assert(QueryGameSM()==GAME_COOKING_EARLY && remaining==60);
    cooking_start=clock_ms;
    step(400); /* Session sync then a stable release arms new physical edges. */
    assert(PeerLink_IsSynchronized(&sensor.link));
}
static void elapsed(uint32_t ms) {
    assert(clock_ms-cooking_start<=ms);
    step(ms-(clock_ms-cooking_start));
}
int main(void) {
    ButtonSensor_Init(&sensor,sensor_now,sensor_send,0);
    gpio=0x7f; /* Held Start while both processors boot. */
    assert(GameBenchIO_Init());
    assert(SERV_0_INIT(0)); assert(SERV_1_INIT(1)); assert(SERV_2_INIT(2)); assert(drain());
    step(2000);
    assert(PeerLink_IsSynchronized(&sensor.link));
    assert(QueryGameSM()==GAME_WELCOME && !ButtonSensor_Lamp(&sensor));
    key('b'); key('f'); assert(QueryGameSM()==GAME_WELCOME); /* Physical-only Start/Finish. */
    release(0x80);
    gpio=0x7f; step(5); gpio=0xff; step(5); gpio=0x7f; step(5); gpio=0xff; step(100);
    assert(QueryGameSM()==GAME_WELCOME); /* Contact bounce has no edge. */
    begin();
    elapsed(10000); key('1'); assert(score==10);
    elapsed(20000); key('a');
    elapsed(29000); press(0x20); /* Early Finish is ignored, but is activity. */
    assert(QueryGameSM()==GAME_COOKING_EARLY && !ButtonSensor_Lamp(&sensor));
    elapsed(29999); assert(!ButtonSensor_Lamp(&sensor));
    elapsed(30000); assert(QueryGameSM()==GAME_COOKING_FINISHABLE);
    step(150); assert(ButtonSensor_Lamp(&sensor));
    step(2000); assert(QueryGameSM()==GAME_COOKING_FINISHABLE); /* Holding cannot auto-finish. */
    release(0x20); press(0x20);
    assert(QueryGameSM()==GAME_OVER && !ButtonSensor_Lamp(&sensor));
    assert(score==10);
    step(10100); assert(QueryGameSM()==GAME_WELCOME && !ButtonSensor_Lamp(&sensor));

    begin(); elapsed(20000);
    assert(QueryGameSM()==GAME_TIMED_OUT); step(150); assert(!ButtonSensor_Lamp(&sensor));
    step(5100);
    begin();
    for(unsigned t=10000;t<=50000;t+=10000) { elapsed(t); key('a'); }
    elapsed(60000); assert(QueryGameSM()==GAME_OVER && remaining==0);
    step(150); assert(!ButtonSensor_Lamp(&sensor)); step(10100);

    begin(); elapsed(10000); key('a'); elapsed(20000); key('a'); elapsed(30150);
    assert(ButtonSensor_Lamp(&sensor));
    connected=false;
    bool failed=false;
    for(unsigned n=0;n<800;n++) if(!cycle()) failed=true;
    assert(failed && QueryGameSM()==GAME_FAULT && !ButtonSensor_Lamp(&sensor));
    puts("Physical GameSM integration passed: boot hold, bounce, physical-only start, intro, 30s lamp, early hold/repress, idle, 60s completion, link loss.");
    return 0;
}
