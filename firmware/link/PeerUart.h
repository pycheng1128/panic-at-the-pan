#ifndef PEER_UART_H
#define PEER_UART_H
#include "PeerLink.h"
typedef struct {
    uint32_t tx_bytes, rx_bytes, overruns, rx_errors, tx_full;
} PeerUartStats;
PeerUartStats PeerUart_GetStats(void);
void PeerUart_Init(void);
bool PeerUart_Send(const uint8_t *, size_t, void *);
void PeerUart_Service(PeerLink *);
#endif
