#include "BenchIO.h"
#include "GameButtons.h"
#include "ES_Framework.h"
#include "terminal.h"
#include <stdio.h>
#include <xc.h>
#include <cp0defs.h>
volatile ES_Return_t FirmwareStatus=Success;
volatile unsigned int ButtonBenchBootStage;
volatile uint32_t ButtonBenchExceptionCause,ButtonBenchExceptionEPC;

/* Startup/exception diagnostics bypass the course printf queue. Bound each
 * wait so a failed UART cannot itself block initialization forever. */
static void boot_text(const char *text) {
    if(!U1MODEbits.ON || !U1STAbits.UTXEN) return;
    while(*text) {
        unsigned int budget=100000u;
        while(U1STAbits.UTXBF) if(--budget==0) return;
        U1TXREG=(unsigned char)*text++;
    }
}
static void boot_hex(uint32_t value) {
    static const char digits[]="0123456789ABCDEF";
    char text[9];
    for(unsigned int i=0;i<8;++i) text[i]=digits[(value>>(28u-4u*i))&15u];
    text[8]=0; boot_text(text);
}
/* XC32's documented general-exception override; retain evidence for SNAP
 * and print without printf, allocation, or framework services. */
void __attribute__((nomips16,noreturn)) _general_exception_handler(void) {
    ButtonBenchExceptionCause=_CP0_GET_CAUSE();
    ButtonBenchExceptionEPC=_CP0_GET_EPC();
    __builtin_disable_interrupts();
    boot_text("\r\n[EXCEPTION] stage=0x"); boot_hex(ButtonBenchBootStage);
    boot_text(" cause=0x"); boot_hex(ButtonBenchExceptionCause);
    boot_text(" epc=0x"); boot_hex(ButtonBenchExceptionEPC); boot_text("\r\n");
    /* No heartbeat: PIC2's existing link timeout requests lamp OFF. */
    for(;;) { }
}
int main(void) {
    ButtonBenchBootStage=1;
    _HW_PIC32Init();
    ButtonBenchBootStage=2;
    boot_text("\r\n[BOOT] GameButtonsPIC1 UART1 ready: TX16 RX15 115200\r\n");
    printf("\r\nGameButtonsPIC1: physical Start/Finish; a=activity, 1-5=ingredients, s=status\r\n"
        "Wait for Link READY, release buttons, then press Start. b/f disabled.\r\n"
        "Dish scroll -> 60s game; Finish lamp after 30s of cooking. Idle timeout 20s.\r\n"
        "Use activity at least every 10s. Treat/Heat/Stir/Pan are stubs.\r\n");
    ButtonBenchBootStage=3;
    boot_text("[BOOT] Initializing game IO\r\n");
    bool io_ready=GameBenchIO_Init();
    ButtonBenchBootStage=4;
    boot_text(io_ready?"[BOOT] Game IO ready; initializing ES\r\n":"[BOOT] Game IO FAILED\r\n");
    FirmwareStatus=io_ready?ES_Initialize(ES_Timer_RATE_1mS):FailedInit;
    ButtonBenchBootStage=5;
    if(FirmwareStatus==Success) {
        boot_text("[BOOT] ES ready; entering run loop\r\n");
        ButtonBenchBootStage=6;
        FirmwareStatus=ES_Run();
    } else boot_text("[BOOT] ES initialization FAILED\r\n");
    ButtonBenchBootStage=7;
    GameButtons_Stop();
    printf("\r\nFAULT: reset both PICs after checking link/display/inputs.\r\n");
    for(;;) { (void)GameButtons_Service(); Terminal_MoveBuffer2UART(); }
}
