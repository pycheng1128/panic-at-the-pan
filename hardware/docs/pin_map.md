# PIC32 pin map — two controllers

**November 16 LCD proposal:** reserve PIC2 pins14/16/18/23/24 for heat LCD
MOSI/SCK/SS/DC/RST respectively; software SPI, direct 3.3 V.
Existing wiring stays unchanged. **LCDPIC2Bench** now uses these pins for a standalone
test; full-game firmware and native schematics remain pending. See the [LCD integration plan](pic2_integration_plan.md).
Pins9/10/12 remain available. The previous MAX7219 heat extension is retired.

Updated November 14, 2026. Both controllers are **PIC32MX170F256B DIP-28**; all numbers below are physical pins. Native schematics now match the tested PIC1 E-ink, status display and S51 connections, plus the [PIC2 Combined-code allocation](pic2_integration_plan.md).

- **U1 main:** pins9/10 spare; pins11/18/23 connect to E-ink. ICSP and UART1 retain their tested wiring.
- **U4 sensor + audio:** five spare GPIO proposed for LCD, three remain available; debug RX15 / TX11. UART2 remains pins21/17 on both PICs.
- Standalone benches exist; MCP, UART2 and the complete game still need integration.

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
| `TREAT_PWM` | RB5 | 14 | OC2; RPB5R = 5 |
| Spare (former audio) | RA3 | 10 | Unconnected; audio moved to U4.26 |
| `MAIN_TO_SENSOR` | RB10 | 21 | UART2 TX; RPB10R = 2 |
| `SENSOR_TO_MAIN` | RB8 | 17 | UART2 RX; U2RXR = 4 |
| Spare | RA2 | 9 | Unconnected |

Pan uses direct 3.3 V E-ink SPI1. Status SPI2 uses **two stacked strips, eight MAX7219s**. Heat is planned on a separate PIC2 ST7789 LCD. The PIC1 buses have separate SCK, MOSI and SS.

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
| Spare | RA2/RA3/RA4/RB5/RB7/RB9/RB12/RB13 | 9/10/12/14/16/18/23/24 | Unconnected; SPI2 unavailable while pin26 carries audio |

Ultrasonic uses TRIG/ECHO GPIO polling and Core timer timestamps, **not SPI**. Its timing is independent of the MCP23S17 SPI clock. Joystick stays on the main PIC ADC.

## Shared core conventions — separate circuitry per PIC

| Function | Pins / configuration |
|---|---|
| VDD / AVDD | 13 / 28 → 3.3 V; separate 100 nF bypass capacitors |
| VSS / AVSS | 8, 19, 27 → GND |
| VCAP | 20 → its own 10 µF capacitor to GND; never join the two VCAP nets |
| MCLR | 1 → independent 10 kΩ pull-up and target's SNAP header |
| PGED1 / PGEC1 | RB0/p4, RB1/p5; reserved |
| UART1 debug RX / TX | Main: RX15 / TX16. PIC2: optional RX15 (U1RXR = 1), TX11 (RPB4R = 1); teammate code TX-only, 9600 baud |

Main headers: J2 SNAP, J3 debug, J8 link. Sensor headers: J70 SNAP, J71 debug, J9 link. SNAP headers follow the lab adapter, not the raw SNAP pinout. Debug headers expose GND/TX/RX, with no adapter power connection.

## MCP23S17 — U11, owned DIP-28, 3.3 V

| Function | Physical pins |
|---|---|
| Ingredients 1–5 | GPA0–GPA4: 21–25 |
| Finish contact | GPA5: 26 |
| Pan flip — KW1-103 limit switch | GPA6: 27 → J24.1 → NO; COM → J24.2 / GND; NC unused; 10 kΩ signal pull-up to 3.3 V |
| Start button | GPA7: 28 → `START_SW` / J26.1; J26.2 = GND. SW27 to GND, R37 = 10 kΩ to 3.3 V |
| Finish LED output | GPB0: 1 → U2.8; U2.12 → R27 → Q10 Gate |
| Start LED (GameButtonsPIC2) | GPB1: 2 → U2 input4/output16 → separate MOSFET |
| Six spare GPIO | GPB2–GPB7: 3–8 |
| Power | VDD9 = 3.3 V; VSS10 = GND; C22 = 100 nF |
| SPI | CS11 ← U4.2; SCK12 ← U4.25; SI13 ← U4.3; SO14 → U4.22 |
| Address | A0/A1/A2: 15/16/17 = GND; address 000 |
| RESET | 18 directly to 3.3 V; no external reset control |
| Interrupts | INTB19 / INTA20 unconnected; polling |

R34 pulls SS HIGH. R36 holds GPB0/buffer input LOW while GPB0 is an input. R28 holds the MOSFET Gate LOW. Sensor PIC reset alone does **not** reset the MCP: reinitialize it and command the lamp off after every restart.

KW1-103 now uses the reserved GPA6 input. Proposed counting: one stable LOW activation after a stable HIGH release; 20 ms debounce on each transition. A held switch at startup does not count. This assumes a flip presses the switch; if lifting releases it, choose contact polarity after checking the mounting. Firmware still masks GPA6 with `0xBF` in `Pic2Inputs_Update`; enabling and counting flips remain TODO. Native drawing still labels the contact DNP.

## Timer and firmware reservations

| Controller | Resource | Purpose |
|---|---|---|
| Main | Timer2 + OC4 | S51 spoon: 50 Hz, prescale8, PR2=49999 |
| Main | OC2 | Treat pin14; may share Timer2 if selected servo accepts 50 Hz; integration pending |
| Main | Timer3 | Released from the old audio reservation; no new assignment here |
| Main | Timer4 / Timer5 | No step scheduler needed for S51; unallocated |
| Sensor | Timer2 + OC1 | 78.125 kHz audio PWM; PR2=255, T32=0 |
| Sensor | Timer3 | 12.5 kHz audio sample ISR; PR3=1599 |
| Main | Core timer | Course ES tick |
| Sensor | Core timer | Free-running ultrasonic timestamps; 20 ticks/us at SYSCLK40 MHz |

Keep PIC2 T2CON.T32 = 0 so audio carrier and sample timing remain independent. The old Timer2+3 Input Capture proposal is superseded. Convert blocking ultrasonic polling/logging before integrating UART and switch events; do not reset the Core counter.

- Use internal FRC/PLL. Disable external/secondary oscillators and JTAG. Only main RB2/RB3 are analog. Configure all other used pins as digital.
- All three SPI buses start at 100 kHz, mode 0. Use manual SS: GPIO output PPS = 0, hardware SSEN disabled. Set SS latches HIGH before enabling outputs or clocks.
- Neither display uses MISO. Drain received SPI data to prevent overflow. Status MAX7219 frames contain one 16-bit word per driver, farthest first. E-ink uses 8-bit command/data transfers with D/C, reset and BUSY handling; it is not a MAX7219 chain.
- Sensor SPI1 transfers 8-bit MCP opcode/register/data under one LOW SS interval. Wait for the final shift before raising SS. This does not share the main display wires.
- MCP BANK=0 initialization: normalize IOCON, clear OLATB before IODIRB=0xFE, IODIRA=0xFF, GPPUA=0x40, GPPUB=0xFE, IPOL=0. Five ingredients, Finish, Start and the newly assigned flip contact each use an external 10 kΩ pull-up. The existing internal GPA6 pull-up can remain enabled.
- UART2 link, restart and stale-data behavior: [Electrical distribution](electrical_distribution.md).
- Teammate bench code implements PIC2 audio/ultrasonic only. MCP, UART2 and game integration remain pending; do not run its E-ink Combined image on the proposed MCP/UART wiring.

Sources: [Microchip DS60001168L, Table 3, Tables 11-1/11-2 and ICxCON](https://www.microchip.com/content/dam/mchp/documents/MCU32/ProductDocuments/DataSheets/PIC32MX1XX2XX283644-PIN_Datasheet_DS60001168L.pdf); [silicon errata DS80000531, issues 11/12/19](https://ww1.microchip.com/downloads/aemDocuments/documents/MCU32/ProductDocuments/Errata/PIC32MX1XX-2XX-28-36-44-pin-Family-Silicon-Errata-DS80000531.pdf); [MCP23S17 datasheet](https://ww1.microchip.com/downloads/aemDocuments/documents/APID/ProductDocuments/DataSheets/MCP23017-Data-Sheet-DS20001952.pdf).
