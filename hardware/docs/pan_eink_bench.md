# PIC1 e-ink bench wiring

Reviewed November 13, 2026 by the requested GPT-6 High verifier. **Pin allocation passes; power capacity and the panel controller still need confirmation.** This is a bench plan for the photographed Adafruit 2.9-inch, 13-pin red/black/white breakout, likely product #1028. Native KiCad now shows this tested connection as A1 on the display sheet; the actuator sheet shows the selected S51.

## Connections

PIC numbers are physical pins on the PIC32MX170F256B DIP-28. Use direct 3.3 V logic, without the 74ACT244, and a common ground. Read the breakout's printed labels; its header order reverses when viewed from the back.

| Breakout label | PIC1 / supply connection | Role |
|---|---|---|
| VIN | Regulated PIC1 3.3 V rail | Power input |
| GND | Common GND | Power and signal return |
| SCK | 25 / RB14 | SCK1 |
| MOSI | 3 / RA1 | SDO1; RPA1R = 3 |
| ECS | 2 / RA0 | Manual SS; idle HIGH |
| D/C | 11 / RB4 | Command/data output |
| RST | 18 / RB9 | Display reset output; active LOW |
| BUSY | 23 / RB12 | Digital input from display |
| SRCS, SDCS | Unconnected | Unused SRAM/SD; onboard pull-ups |
| ENA | Unconnected | Onboard pull-up enables regulator |
| MISO | Unconnected | No SRAM/SD reads |
| 3V3 | Unconnected; measurement only | Board regulator OUTPUT |

The legacy board has 100 kOhm pull-ups from ENA, SDCS, SRCS, ECS and RST to VIN. Using 3.3 V VIN keeps these pull-ups compatible with PIC logic. Do not substitute 5 V VIN in this direct-wiring plan or join the board's 3V3 output to the PIC supply.

Pins 11, 18 and 23 replace the old STEP/DIR-driver control/home reservations; remove any old connections there. The tested S51 servo remains on pin 12 / OC4. Status display pins 22/24/26, joystick 6/7, SNAP, UART1, UART2 21/17 and treat 14 keep their allocations.

**Observed:** the IL0373 / Z10 profile displayed patterns and ingredient icons successfully; full refresh took about 3–5 seconds. Exact controller identification remains open. This bench used a 180-second cooldown; the final game uses a fast refresh mode with no cooldown.

## Bench checks

1. Confirm the approximately 100 mA 3.3 V source can support its connected loads before adding the display. Include any PIC2/MCP loads if they share that source.
2. With power off, wire by label. On power-up, measure both the PIC supply and the breakout's separate 3V3 output. Its AP2112 regulator has dropout, so 3.3 V VIN will not yield a fully regulated 3.3 V output. Check both rails during the first refresh. A low/unstable rail requires a higher-capacity 3.3 V source, not paralleled regulator outputs.
3. Identify the actual panel/controller before choosing initialization commands and BUSY polarity. Product #1028 has multiple controller revisions.
4. Use a separate bench image: SPI1 mode 0, 8-bit, initially 100 kHz; manual SS HIGH before enabling outputs. Make AN0/AN1/AN10/AN12 digital, keep JTAG/SOSC disabled, and read BUSY with a timeout. Existing GameSM firmware does not drive this panel.
5. Display one static icon, then a second image after the supported interval. No animation or partial-refresh support is assumed. Adafruit's general guide recommends at least 180 seconds between updates.

Artwork: [five category concepts](../assets/ingredients/README.md). The first test can use PIC RAM rather than the board's SRAM.

Firmware: EInkBench instructions (removed November 26; see tag `final`). The independent test now includes explicit IL0373/UC8151D/SSD1680 profiles, full-frame color patterns and the five ingredient icons; select the matching controller before a manual update. Software support does not identify the physical panel.

Sources: [Adafruit legacy schematic](https://github.com/adafruit/Adafruit-E-Paper-Display-Breakout-PCBs/blob/master/Adafruit%202.9in%20eInk%20Display.sch), [pinouts](https://learn.adafruit.com/adafruit-2-9-eink-display-breakouts-and-featherwings/pinouts), [refresh guidance](https://learn.adafruit.com/adafruit-2-9-eink-display-breakouts-and-featherwings/usage-expectations), [AP2112 datasheet](https://www.diodes.com/datasheet/download/AP2112.pdf), [PIC datasheet](https://www.microchip.com/content/dam/mchp/documents/MCU32/ProductDocuments/DataSheets/PIC32MX1XX2XX283644-PIN_Datasheet_DS60001168L.pdf).
