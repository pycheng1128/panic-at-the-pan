#ifndef PANIC_BOARD_CONFIG_H
#define PANIC_BOARD_CONFIG_H

/* Project peripherals are deliberately unassigned; match the reviewed KiCad
 * schematic before adding pin definitions, PPS mappings, ADC channels, or
 * servo calibration. This flag is descriptive, not a hardware enable switch.
 */
#define BOARD_IO_CONFIGURED 0
#define FIRMWARE_SCAFFOLD_ONLY 1

/* Inherited course platform (vendor/es_framework):
 * SYSCLK 40 MHz; PBCLK 20 MHz; core timer owns ES tick.
 * UART1 RX RB6 / TX RB7, 115200 baud (USE_RB2_3 is NOT defined).
 * ICSP: PGED1 RB0 / PGEC1 RB1, MCLR.
 * LED_DEBUG, if manually enabled in ES_Port.c, also owns RB15.
 * Reused SPI1 supports SCK1 RB14; RA0 SS / RA1 SDO were LAB mappings only.
 */

#endif
