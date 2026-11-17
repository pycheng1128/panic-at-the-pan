#ifndef PIC2_MCP_H
#define PIC2_MCP_H
#include <stdbool.h>
#include <stdint.h>
bool McpInputs_Init(void);
/* Asynchronous SPI, one byte progress per call. False means peripheral fault. */
bool McpInputs_Service(uint32_t now_ms,bool lamp);
bool McpInputs_Take(uint8_t *gpio);
#endif
