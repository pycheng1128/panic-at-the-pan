/* Optional physical-input adapter for the original three-service GameSMBench. */
#include "GameButtons.h"
#include "GameSM.h"
#include "IngredientSM.h"
#include "GameConfig.h"
#include "PeerLink.h"
#include "PeerUart.h"
#include <stdio.h>
static PeerLink peer;
static PeerControl control;
static uint32_t (*clock_ms)(void);
static uint32_t generation, sync_started, last_report;
static bool stopped, synchronized, expected_sync;
static uint32_t now(void *unused) { (void)unused; return clock_ms(); }
static bool active(void) {
    GameSMState_t s=QueryGameSM();
    return s==GAME_DISH_INTRO || s==GAME_COOKING_EARLY || s==GAME_COOKING_FINISHABLE;
}
void GameButtons_Stop(void) {
    if(stopped) return;
    stopped=true; control=(PeerControl){false,0,false};
    PeerLink_SendControl(&peer,&control);
}
static void event(const PeerEvent *e,void *unused) {
    (void)unused;
    if(e->kind==PEER_STATUS) {
        bool lost=synchronized && !e->synchronized;
        synchronized=e->synchronized;
        if(synchronized) expected_sync=false;
        if(lost && !expected_sync && active()) GameButtons_Stop();
        printf("Link: %s\r\n",synchronized?"READY":"WAIT");
        return;
    }
    if(stopped || !synchronized || generation!=GameSM_InputGeneration() || e->kind!=PEER_INPUT) return;
    ES_EventType_t type;
    if(e->input_id==7) type=START_PRESSED;
    else if(e->input_id==5) type=FINISH_PRESSED;
    else if(e->input_id<INGREDIENT_COUNT) type=USER_ACTIVITY;
    else return;
    printf("[MCP] %s %u\r\n",e->input_id==7?"Start":e->input_id==5?"Finish":"Ingredient",e->input_id);
    if(!GameSM_PostInput(type,e->time_ms,generation) ||
       (e->input_id<INGREDIENT_COUNT && !IngredientSM_PostSwitch(e->input_id,e->time_ms,generation)))
        GameButtons_Stop();
}
void GameButtons_Init(uint32_t (*clock)(void)) {
    clock_ms=clock; stopped=synchronized=expected_sync=false;
    generation=sync_started=last_report=0; control=(PeerControl){false,0,false};
    PeerUart_Init(); PeerLink_Init(&peer,PEER_CONTROLLER,1,now,PeerUart_Send,event,0);
}
void GameButtons_Boundary(void) {
    expected_sync=true; sync_started=clock_ms();
    generation=GameSM_InputGeneration(); control.lamp=false;
    PeerLink_ResetSession(&peer); PeerLink_SendControl(&peer,&control);
}
void GameButtons_Lamp(bool on) {
    control.lamp=on && !stopped; PeerLink_SendControl(&peer,&control);
}
bool GameButtons_Service(void) {
    PeerUart_Service(&peer); PeerLink_Service(&peer);
    if(expected_sync && active() && (uint32_t)(clock_ms()-sync_started)>=PEER_SYNC_TIMEOUT_MS)
        GameButtons_Stop();
    if((uint32_t)(clock_ms()-last_report)>=10000u) {
        last_report=clock_ms(); GameButtons_Status();
    }
    return !stopped;
}
void GameButtons_Status(void) {
    PeerUartStats u=PeerUart_GetStats();
    printf("Buttons: link=%s lamp-command=%s state=%u fault=%u\r\n",
        synchronized?"READY":"WAIT",control.lamp?"ON":"OFF",(unsigned)QueryGameSM(),stopped);
    printf("PIC1 UART2 tx=%lu rx=%lu overrun=%lu errors=%lu txfull=%lu frames=%lu bad=%lu faults=%lu\r\n",
        (unsigned long)u.tx_bytes,(unsigned long)u.rx_bytes,(unsigned long)u.overruns,
        (unsigned long)u.rx_errors,(unsigned long)u.tx_full,(unsigned long)peer.valid_frames,
        (unsigned long)peer.bad_frames,(unsigned long)peer.faults);
}
