# PIC32 pin map — two controllers

**As built (November 26)** for the final firmware, GameButtonsPIC1 / GameButtonsPIC2. Both controllers are **PIC32MX170F256B DIP-28**; all numbers below are physical pins. The native schematics match this table.

- **U1 main:** E-ink on SPI1 plus pins 11/18/23; status strips on SPI2; joystick ADC 6/7; servos 12 (spoon) and 14 (treat). Pins 9/10 spare.
- **U4 sensor:** MCP23S17 on SPI1; ultrasonic 6/7; LCD software SPI 14/16/18/23/24; audio 26. Pins 9/10/12 spare.
- UART2 link on pins 21/17 of both PICs, crossed; UART1 debug on each.

## Main PIC — U1

| Function / net | Port | Pin | Configuration |
|---|---|---:|---|
| `PAN_DISPLAY_SS` | RA0 | 2 | GPIO, idle HIGH |
| `PAN_DISPLAY_MOSI` | RA1 | 3 | SDO1; RPA1R = 3 |
| `PAN_DISPLAY_SCK` | RB14 | 25 | Fixed SCK1 |
| `STATUS_DISPLAY_SS` | RB13 | 24 | GPIO, idle HIGH |
| `STATUS_DISPLAY_MOSI` | RB11 | 22 | SDO2; RPB11R = 4 |
| `STATUS_DISPLAY_SCK` | RB15 | 26 | Fixed SCK2; disable lab debug LED |
| `JOY_X_ADC` | RB2 | 6 | ADC AN4 |
| `JOY_Y_ADC` | RB3 | 7 | ADC AN5 |
| `SPOON_PWM` | RA4 | 12 | OC4; RPA4R=5; Timer2 50 Hz; U2 input17/output3 |
| `EINK_DC` | RB4 | 11 | Digital output to A1 D/C; direct 3.3 V |
| `EINK_RST` | RB9 | 18 | Digital output to A1 RST; active LOW |
| `EINK_BUSY` | RB12 | 23 | Digital input from A1 BUSY |
| `TREAT_PWM` | RB5 | 14 | OC2; RPB5R = 5; Timer2 50 Hz; U2 input2/output18 |
| Spare (former audio) | RA3 | 10 | Unconnected; audio moved to U4.26 |
| `MAIN_TO_SENSOR` | RB10 | 21 | UART2 TX; RPB10R = 2 |
| `SENSOR_TO_MAIN` | RB8 | 17 | UART2 RX; U2RXR = 4 |
| Spare | RA2 | 9 | Unconnected |

Pan uses direct 3.3 V E-ink SPI1. Status SPI2 uses **two stacked strips, eight MAX7219s**. The heat screen is an ST7789 LCD on PIC2. The PIC1 buses have separate SCK, MOSI and SS.

## Sensor PIC — U4

| Function / net | Port | Pin | Configuration |
|---|---|---:|---|
| `EXPANDER_SS` | RA0 | 2 | GPIO, idle HIGH |
| `EXPANDER_MOSI` | RA1 | 3 | SDO1; RPA1R = 3 |
| `EXPANDER_MISO` | RB11 | 22 | SDI1; SDI1R = 3 |
| `EXPANDER_SCK` | RB14 | 25 | Fixed SCK1 |
| `US_TRIG` | RB2 | 6 | GPIO output; disable AN4 |
| `US_ECHO_3V3` | RB3 | 7 | GPIO input, Core timer polling; disable AN5 |
| `AUDIO_PWM` | RB15 | 26 | OC1; RPB15R = 5; Timer2 PWM / Timer3 sample ISR |
| `SENSOR_TO_MAIN` | RB10 | 21 | UART2 TX; RPB10R = 2 |
| `MAIN_TO_SENSOR` | RB8 | 17 | UART2 RX; U2RXR = 4 |
| `LCD_MOSI` | RB5 | 14 | GPIO, software SPI data to LCD SDA |
| `LCD_SCK` | RB7 | 16 | GPIO, software SPI clock to LCD SCL |
| `LCD_CS` | RB9 | 18 | GPIO, idle HIGH; R9 10 kΩ pull-up |
| `LCD_DC` | RB12 | 23 | GPIO, data/command |
| `LCD_RST` | RB13 | 24 | GPIO, active LOW |
| Spare | RA2/RA3/RA4 | 9/10/12 | Unconnected; SPI2 unavailable while pin26 carries audio |

Ultrasonic uses TRIG/ECHO GPIO polling and Core timer timestamps, **not SPI**. Its timing is independent of the MCP23S17 SPI clock. Joystick stays on the main PIC ADC.

## Shared core conventions — separate circuitry per PIC

| Function | Pins / configuration |
|---|---|
| VDD / AVDD | 13 / 28 → 3.3 V; separate 100 nF bypass capacitors |
| VSS / AVSS | 8, 19, 27 → GND |
| VCAP | 20 → its own 10 µF capacitor to GND; never join the two VCAP nets |
| MCLR | 1 → independent 10 kΩ pull-up and target's SNAP header |
| PGED1 / PGEC1 | RB0/p4, RB1/p5; reserved |
| UART1 debug RX / TX | Main: RX15 / TX16. PIC2: RX15 (U1RXR = 1), TX11 (RPB4R = 1). Both 115200 baud |

Main headers: J2 SNAP, J3 debug, J8 link. Sensor headers: J70 SNAP, J71 debug, J9 link. SNAP headers follow the lab adapter, not the raw SNAP pinout. Debug headers expose GND/TX/RX, with no adapter power connection.

## MCP23S17 — U11, owned DIP-28, 3.3 V

| Function | Physical pins |
|---|---|
| Ingredients 1–5 | GPA0–GPA4: 21–25 |
| Finish contact | GPA5: 26 |
| Pan flip — KW1-103 limit switch | GPA6: 27 → J24.1 → NO; COM → J24.2 / GND; NC unused; 10 kΩ signal pull-up to 3.3 V |
| Start button | GPA7: 28 → `START_SW` / J26.1; J26.2 = GND. SW27 to GND, R37 = 10 kΩ to 3.3 V |
| Finish LED output | GPB0: 1 → U2.8; U2.12 → R27 → Q10 Gate |
| Start LED output | GPB1: 2 → U2.4; U2.16 → R26 → Q11 Gate |
| Six spare GPIO | GPB2–GPB7: 3–8 |
| Power | VDD9 = 3.3 V; VSS10 = GND; C22 = 100 nF |
| SPI | CS11 ← U4.2; SCK12 ← U4.25; SI13 ← U4.3; SO14 → U4.22 |
| Address | A0/A1/A2: 15/16/17 = GND; address 000 |
| RESET | 18 directly to 3.3 V; no external reset control |
| Interrupts | INTB19 / INTA20 unconnected; polling |

R34 pulls SS HIGH. R36 / R39 (at the U2 inputs) hold GPB0 / GPB1 LOW while they are still inputs. R28 / R35 hold the MOSFET gates LOW. A PIC2 reset alone does **not** reset the MCP, so PIC2 reinitializes it and turns both lamps off after every restart.

The flip switch on GPA6 follows the same debounce as the buttons: one count per press after a 20 ms release and 20 ms press; a switch held at boot does not count.

## Timer and firmware reservations

| Controller | Resource | Purpose |
|---|---|---|
| Main | Timer2 + OC4 / OC2 | Both servos at 50 Hz (prescale 8, PR2 = 49999): OC4 spoon, OC2 treat (`Servo50Hz.c`) |
| Main | Timer3 | Released from the old audio reservation; no new assignment here |
| Main | Timer4 / Timer5 | Unallocated |
| Sensor | Timer2 + OC1 | 78.125 kHz audio PWM; PR2=255, T32=0 |
| Sensor | Timer3 | 12.5 kHz audio sample ISR; PR3=1599 |
| Main | Core timer | Course ES tick |
| Sensor | Core timer | Free-running ultrasonic timestamps; 20 ticks/us at SYSCLK40 MHz |

Keep PIC2 T2CON.T32 = 0 so audio carrier and sample timing remain independent. Ultrasonic timing is nonblocking and never resets the Core counter.

- Use internal FRC/PLL. Disable external/secondary oscillators and JTAG. Only main RB2/RB3 are analog. Configure all other used pins as digital.
- All three hardware SPI buses run at 100 kHz, mode 0. Use manual SS: GPIO output PPS = 0, hardware SSEN disabled. Set SS latches HIGH before enabling outputs or clocks.
- Neither display uses MISO. Drain received SPI data to prevent overflow. Status MAX7219 frames contain one 16-bit word per driver, farthest first. E-ink uses 8-bit command/data transfers with D/C, reset and BUSY handling; it is not a MAX7219 chain.
- Sensor SPI1 transfers 8-bit MCP opcode/register/data under one LOW SS interval. Wait for the final shift before raising SS. This does not share the main display wires.
- MCP BANK=0 initialization (`McpInputs.c`): normalize IOCON, clear OLATB before IODIRB=0xFC (GPB0/GPB1 outputs), IODIRA=0xFF, GPPUA=0x40, GPPUB=0xFC, IPOL=0. Ingredients, Finish, Start and flip each also have an external 10 kΩ pull-up.
- UART2 link, restart and stale-data behavior: [Electrical distribution](electrical_distribution.md).
- The LCD runs on PIC2 software SPI (`LcdSoftSPI.c`) at `LCD_HALF_BIT_TICKS` = 8; the proven fallback is 40.

Sources: [Microchip DS60001168L, Table 3, Tables 11-1/11-2 and ICxCON](https://www.microchip.com/content/dam/mchp/documents/MCU32/ProductDocuments/DataSheets/PIC32MX1XX2XX283644-PIN_Datasheet_DS60001168L.pdf); [silicon errata DS80000531, issues 11/12/19](https://ww1.microchip.com/downloads/aemDocuments/documents/MCU32/ProductDocuments/Errata/PIC32MX1XX-2XX-28-36-44-pin-Family-Silicon-Errata-DS80000531.pdf); [MCP23S17 datasheet](https://ww1.microchip.com/downloads/aemDocuments/documents/APID/ProductDocuments/DataSheets/MCP23017-Data-Sheet-DS20001952.pdf).
