#include "ButtonSensor.h"
#include "PeerUart.h"
#include "McpInputs.h"
#include <xc.h>
#include <stdio.h>
#include <string.h>
static uint32_t last_tick,milliseconds;
static char debug_tx[512];
static unsigned head,tail,count;
static uint32_t now(void *unused) {
    (void)unused;
    uint32_t whole=(uint32_t)(_CP0_GET_COUNT()-last_tick)/20000u;
    last_tick+=whole*20000u; milliseconds+=whole; return milliseconds;
}
static void text(const char *s) {
    if(strlen(s)>sizeof debug_tx-count) return;
    while(*s) { debug_tx[tail]=*s++; tail=(tail+1)%sizeof debug_tx; ++count; }
}
static int debug_service(void) {
    unsigned budget=16;
    while(budget-- && count && !U1STAbits.UTXBF) {
        U1TXREG=debug_tx[head]; head=(head+1)%sizeof debug_tx; --count;
    }
    if(U1STAbits.OERR) U1STACLR=_U1STA_OERR_MASK;
    if(!U1STAbits.URXDA) return -1;
    bool bad=U1STAbits.FERR||U1STAbits.PERR;
    int c=(uint8_t)U1RXREG; return bad?-1:c;
}
static void debug_init(void) {
    DDPCONbits.JTAGEN=0;
    ANSELBCLR=(1u<<4)|(1u<<15)|(1u<<2);
    LATBSET=1u<<4; LATBCLR=(1u<<15)|(1u<<2);
    TRISBCLR=(1u<<4)|(1u<<15)|(1u<<2); TRISBSET=1u<<6;
    OC1CON=0; /* Existing audio output quiet; ultrasonic trigger LOW. */
    SYSKEY=0; SYSKEY=0xaa996655; SYSKEY=0x556699aa; CFGCONbits.IOLOCK=0;
    RPB4R=1; U1RXR=1; RPB15R=0; RPB2R=0;
    CFGCONbits.IOLOCK=1; SYSKEY=0;
    U1MODE=0; U1STA=0; U1BRG=42; U1MODEbits.BRGH=1;
    U1STAbits.UTXEN=1; U1STAbits.URXEN=1; U1MODEbits.ON=1;
}
int main(void) {
    __builtin_disable_interrupts(); debug_init(); last_tick=_CP0_GET_COUNT();
    PeerUart_Init(); ButtonSensor sensor;
    ButtonSensor_Init(&sensor,now,PeerUart_Send,0);
    bool ok=McpInputs_Init(),old_ok=!ok,old_sync=false,old_lamp=false;
    uint32_t retry=0,last_status=0;
    text("GameButtonsPIC2: Start GPA7, Finish GPA5, lamp GPB0; s=status; 115200 baud\r\n");
    for(;;) {
        uint32_t t=now(0); uint8_t raw,edges=0;
        if(ok) PeerUart_Service(&sensor.link);
        PeerLink_Service(&sensor.link);
        if(ok && !McpInputs_Service(t,ButtonSensor_Lamp(&sensor))) {
            ok=false; retry=t; PeerLink_Fault(&sensor.link);
            /* Best effort immediate LOW; disconnected SPI cannot guarantee a
             * latched MCP output. Health failure stays unavailable for 1 s. */
            (void)McpInputs_Init();
        }
        if(!ok && (uint32_t)(t-retry)>=1000u) {
            retry=t; ok=McpInputs_Init(); PeerLink_Fault(&sensor.link);
        }
        if(ok && McpInputs_Take(&raw)) edges=ButtonSensor_Sample(&sensor,raw);
        bool sync=PeerLink_IsSynchronized(&sensor.link),lamp=ok&&ButtonSensor_Lamp(&sensor);
        int key=debug_service();
        if(ok!=old_ok || sync!=old_sync || lamp!=old_lamp || edges || key=='s' || key=='?' ||
           (uint32_t)(t-last_status)>=10000u) {
            char line[128];
            snprintf(line,sizeof line,"PIC2 MCP=%s link=%s raw=0x%02X edges=0x%02X lamp=%s faults=%lu\r\n",
                ok?"OK":"FAULT",sync?"READY":"WAIT",sensor.raw,edges,lamp?"ON":"OFF",(unsigned long)sensor.link.faults);
            text(line); old_ok=ok; old_sync=sync; old_lamp=lamp; last_status=t;
            PeerUartStats u=PeerUart_GetStats();
            char diagnostics[192];
            snprintf(diagnostics,sizeof diagnostics,
                "PIC2 UART2 tx=%lu rx=%lu overrun=%lu errors=%lu txfull=%lu frames=%lu bad=%lu\r\n",
                (unsigned long)u.tx_bytes,(unsigned long)u.rx_bytes,(unsigned long)u.overruns,
                (unsigned long)u.rx_errors,(unsigned long)u.tx_full,
                (unsigned long)sensor.link.valid_frames,(unsigned long)sensor.link.bad_frames);
            text(diagnostics);
        }
    }
}
