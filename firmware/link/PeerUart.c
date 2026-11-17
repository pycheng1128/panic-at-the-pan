#include "PeerUart.h"
#include <xc.h>
#define CAPACITY 256u
static uint8_t tx[CAPACITY];
static unsigned head,tail,count;
static PeerUartStats stats;
PeerUartStats PeerUart_GetStats(void) { return stats; }
void PeerUart_Init(void) {
    unsigned irq=__builtin_disable_interrupts();
    ANSELBCLR=(1u<<8)|(1u<<10); LATBSET=1u<<10;
    TRISBCLR=1u<<10; TRISBSET=1u<<8;
    SYSKEY=0; SYSKEY=0xaa996655; SYSKEY=0x556699aa; CFGCONbits.IOLOCK=0;
    RPB10R=2; U2RXR=4;
    CFGCONbits.IOLOCK=1; SYSKEY=0;
    U2MODE=0; U2STA=0; U2MODEbits.BRGH=1; U2BRG=42; /* 116279 baud, +0.94%, PBCLK20MHz */
    U2STAbits.UTXEN=1; U2STAbits.URXEN=1; U2MODEbits.ON=1;
    head=tail=count=0;
    stats=(PeerUartStats){0};
    if(irq&1) __builtin_enable_interrupts();
}
bool PeerUart_Send(const uint8_t *bytes,size_t length,void *unused) {
    size_t i; (void)unused;
    if(length>CAPACITY-count) { ++stats.tx_full; return false; }
    for(i=0;i<length;i++) { tx[tail]=bytes[i]; tail=(tail+1)%CAPACITY; }
    count+=(unsigned)length; return true;
}
void PeerUart_Service(PeerLink *p) {
    unsigned budget=64;
    if(U2STAbits.OERR) {
        ++stats.overruns;
        U2STACLR=_U2STA_OERR_MASK; head=tail=count=0;
        while(U2STAbits.URXDA) { volatile unsigned discard=U2RXREG; (void)discard; }
        p->rx_count=0; p->discard=true; PeerLink_Fault(p);
    }
    while(budget--&&U2STAbits.URXDA) {
        bool bad=U2STAbits.FERR||U2STAbits.PERR; uint8_t b=(uint8_t)U2RXREG;
        ++stats.rx_bytes;
        if(bad) { ++stats.rx_errors; p->discard=true; PeerLink_Fault(p); } else PeerLink_ReceiveByte(p,b);
    }
    budget=64;
    while(budget--&&count&&!U2STAbits.UTXBF) { U2TXREG=tx[head]; ++stats.tx_bytes; head=(head+1)%CAPACITY; --count; }
}
