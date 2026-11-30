# PIC2 integration plan

> **Historical plan, now complete.** Everything below was carried out: the final firmware (GameButtonsPIC2) runs the MCP, ultrasonic, LCD heat screen and audio on PIC2, linked to PIC1 over UART2, and the native schematics include the LCD (November 26). The current pins are in the [pin map](pin_map.md). The teammate folders and the LCDPIC2Bench checkpoint mentioned here were removed in the November 26 cleanup; check out tag `final` to see them.

## November 16 update: ST7789 heat LCD proposal

**November 17 hardware confirmation:** the user successfully ran LCDPIC2Bench
with the pin allocation below. Keep this wiring for integration.

**November 17:** LCDPIC2Bench now implements
these five pins for a standalone simulated heat sweep. (Done since: the full game drives the LCD and the native schematics show it.)
The LCD replaces the discrete heat LEDs. PIC1 and all existing PIC2 wiring stay in place.
Heat follows ultrasonic distance; the EC11 is not a heat input.

Reviewed `PIC32-LCD/src/st7789.c`, `display_spi.h`, `heat_lcd.c`,
`heat_audio.c`, and the existing PIC2 MCP, UART, audio and range drivers.
The teammate's LCD CS21 conflicts with UART2 TX21; DC22 conflicts with MCP MISO22.
Its SPI1 initialization also overwrites the MCP bus configuration. Do not flash that
standalone image onto the wired system unchanged.

Use a dedicated **software SPI** connection on five currently spare GPIOs:

| LCD label | Proposed PIC2 physical pin / port |
|---|---|
| SDA / MOSI | 14 / RB5 |
| SCL / SCK | 16 / RB7 |
| CS / SS | 18 / RB9 |
| D/C | 23 / RB12 |
| RES / RST | 24 / RB13 (same as teammate LCD code) |
| VCC | Regulated 3.3 V with verified LCD/backlight current capacity |
| GND | Common GND |

Direct 3.3 V signals; no 74ACT244. No MISO is needed by the current write-only driver.
Keep JTAG disabled, clear analog mode on RB12/RB13, and clear PPS output mappings
on the remappable LCD GPIOs. Set CS/RST HIGH and SCK LOW before enabling outputs;
add a 10 kΩ CS pull-up to 3.3 V. The LCD adds no Timer peripheral allocation.
Pins9/10 remain available for the teammate's optional volume encoder; pin12 remains spare.
Leave encoder A/B/PUSH/K0 disconnected for the heat-only test. Verify the actual board's
BLK behavior and supply current; do not assume the shared ~100 mA lab regulator has room
for the backlight. A separate regulated 3.3 V supply may share GND, but not be paralleled
with the existing regulator output.

Software changes required:

1. Reuse the ST7789 initialization, colors, glyphs, and incremental heat-bar drawing.
   Replace only its SPI transport and the conflicting CS/DC pin definitions first.
2. Convert reset delays, full-screen fill and long drawing loops to a cooperative
   service with bounded chunks. A 320×240 RGB565 fill alone needs at least 1.23 s
   at the teammate's 1 MHz SPI rate; simply replacing byte writes is insufficient.
3. Service MCP and UART between chunks; pause LCD transfers during ultrasonic
   trigger/echo measurement. Keep audio interrupts enabled and retain Timer2/Timer3.
   Set the chunk budget from measured UART servicing and range timing, not a guessed frame rate.
4. Feed LCD distance/validity from the existing range result. Adapt the zone/volume
   getters to one shared heat/audio state; do not initialize a second audio driver,
   duplicate its ISR, or copy the teammate's `main`/device configuration wholesale.

Validation order: standalone LCD bench on these new pins; LCD + MCP/buttons + UART;
then audio + ultrasonic. Check UART errors/link timeouts, button response, range accuracy
and audio continuity during startup and redraws. Retain the existing benches as checkpoints.

Alternative: share PIC2 SPI1 MOSI3/SCK25 with independent LCD CS18. This keeps existing
wires but needs bus arbitration, speed/configuration restoration and chunked transfers.
It offers higher throughput; dedicated software SPI is the initial proposal to isolate
the working MCP path. Hardware SPI2 would require moving audio off fixed SCK2 pin26.

References: [PIC32 datasheet, Table 3 and PPS tables](https://www.microchip.com/content/dam/mchp/documents/MCU32/ProductDocuments/DataSheets/PIC32MX1XX2XX283644-PIN_Datasheet_DS60001168L.pdf);
[Adafruit ST7789 software/hardware SPI interfaces](https://github.com/adafruit/Adafruit-ST7735-Library/blob/master/Adafruit_ST7789.h).

## Existing wiring baseline

Updated November 14, 2026. **Planning baseline: Combined wiring; E-ink stays on PIC1.** Confirm the teammate's physical wiring before moving wires. PIC2 native wiring and SVGs are updated. PIC1 native sheets also match the tested E-ink, status display and S51 pin assignments.

## What the teammate code implements

| Source | Actual behavior |
|---|---|
| display.c | `Display_UC8151D` combines E-ink, ultrasonic and audio. UC8151D full refreshes have a 180 s interval. Its E-ink code will not run on PIC2 in our final allocation. |
| ultrasonic.c | `ultrasonic_start(true)`: TRIG pin 6, ECHO pin 7; GPIO polling timestamps from the Core timer. UART1 TX on pin 11 at 9600 baud. |
| heat_audio.c, sizzle.h | Generated frying sounds on pin 26. Timer2 + OC1 generate 78.125 kHz PWM; Timer3 updates samples at 12.5 kHz. |

Audio currently uses distance bands: below 150 mm = high heat; 150–280 mm = right; above 280 mm = low. Three agreeing readings change the sound; three invalid readings mute it. These are bench thresholds, not finalized game rules. There is no MCP driver, PIC-to-PIC protocol or game-controlled audio enable yet.

The separate `Ultrasonic_HCSR04` image uses **TRIG 16, ECHO 17, debug TX 2**. Do not use that image with the Combined wiring below.

## Ownership and pins

PIC1 keeps GameSM, score/timer displays, E-ink, joystick, spoon servo and treat control. PIC2 handles ultrasonic, audio, switch debounce and Finish lamp control through MCP23S17, with the heat LCD proposed above. PIC1 decides scoring, game timing and Finish eligibility.

All numbers below are physical pins on **PIC2 / U4, PIC32MX170F256B DIP-28**.

| Function | PIC2 pin / port | Connection / resource |
|---|---|---|
| Ultrasonic TRIG | **6 / RB2** | 3.3 V → trigger buffer → sensor TRIG; GPIO |
| Ultrasonic ECHO | **7 / RB3** | Sensor ECHO through 10 kΩ / 15 kΩ divider; GPIO input |
| Audio PWM | **26 / RB15** | Filter/attenuation → PAM8302; OC1, Timer2 + Timer3 |
| Expander SS | **2 / RA0** | MCP pin 11; manual SS, idle HIGH; 10 kΩ pull-up |
| Expander MOSI | **3 / RA1** | MCP SI pin 13; SDO1, `RPA1R = 3` |
| Expander MISO | **22 / RB11** | MCP SO pin 14; SDI1, `SDI1R = 3` |
| Expander SCK | **25 / RB14** | MCP SCK pin 12; fixed SCK1 |
| PIC2 → PIC1 | **21 / RB10** | PIC1 pin 17; UART2 TX, `RPB10R = 2` |
| PIC1 → PIC2 | **17 / RB8** | PIC1 pin 21; UART2 RX, `U2RXR = 4` |
| USB debug TX | **11 / RB4** | Adapter RX; UART1, `RPB4R = 1`; **9600 8N1** in teammate code |
| Optional debug RX | **15 / RB6** | Reserved; `U1RXR = 1` if later enabled. Current code is TX-only. |
| SNAP | **4 / RB0, 5 / RB1** | PGED1 / PGEC1; separate PIC2 programming header |
| Spare GPIO | **9, 10, 12, 14, 16, 18, 23, 24** | Eight spares with debug RX reserved |

MCP remains at **3.3 V**, with direct SPI wiring and no level shifter. GPA0–4 = ingredients, GPA5 = Finish, GPA6 = optional flip, GPA7 = Start; GPB0 controls the buffered Finish lamp. Keep the existing pull-ups, pulldowns and lamp driver. SPI1 starts at 100 kHz, mode 0; SS is a GPIO.

**Timer allocation:** ultrasonic uses the free-running Core timer; audio owns Timer2 and Timer3. Timer1/4/5 remain unallocated. Remove the old Timer2+Timer3/IC1 ultrasonic reservation. Do not reset the Core counter when integrating a scheduler. SPI2 remains unused: its fixed SCK2 pin 26 is occupied by audio.

## Drawn wiring and pending details

- **Core:** VDD13 and AVDD28 → 3.3 V, each with a visibly wired 100 nF capacitor to GND. VSS8/19 and AVSS27 → GND. VCAP20 → its own 10 µF capacitor → GND. MCLR1 → 10 kΩ → 3.3 V and PIC2 SNAP. Never join the two PICs' VCAP pins.
- **MCP:** VDD9 → 3.3 V, VSS10 → GND, 100 nF directly across them; A0/A1/A2 pins 15/16/17 → GND, RESET18 → 3.3 V. Draw the SS pull-up at MCP pin 11 and the button signal branches at their pull-up/switch junctions.
- **Ultrasonic:** retain a 5 V trigger buffer; the teammate's dedicated 74ACT244 uses PIC2.6 → buffer.8 → buffer.12 → TRIG. Add a 10 kΩ pulldown at buffer input 8. Power buffer.20 at 5 V, ground .10 and .1; 100 nF between .20/.10. With the second bank unused, tie .19 HIGH, unused inputs LOW and leave unused outputs open. This is a dedicated buffer: do not change the enable of a bank already used by the spoon servo or Finish lamp.
- **ECHO:** sensor ECHO → 10 kΩ → **junction to PIC2.7** → 15 kΩ → GND. A 5 V ECHO becomes approximately 3.0 V. Sensor supply is 5 V with common GND.
- **Audio:** PIC2.26 → filter/attenuation → PAM8302 analog input. PAM8302 uses the 5 V load rail; speaker 32 Ω / 2 W connects across the amplifier's two speaker outputs, neither to GND. Confirm the teammate's actual filter, input coupling and amplifier board before assigning final component values; keep SD/manual mute visible.
- **Link:** cross UART2 TX/RX as above and join GND; direct 3.3 V logic. Use separate headers for PIC-to-PIC UART2 and USB debug UART1. Do not connect supply outputs together through either cable.

The shared ~100 mA logic regulator still needs a measured load budget for both PICs, MCP, joystick and E-ink. Motors, amplifier and 5 V displays use the load supply.

## Integration steps (all done by November 26)

1. ✅ **Power + PIC32 sheet:** PIC2 TRIG6, ECHO7, debug TX11 and AUDIO_PWM26 are drawn. UART2 and MCP pins are retained. The PIC2 reallocation retired PIC1 AUDIO_PWM10. The later display update drew E-ink on PIC1 pins11/18/23 while preserving all tested PIC1 pin assignments.
2. ✅ **Inputs / audio sheets:** dedicated 74ACT244, direct TRIG/ECHO paths, supply capacitor and resistor branches are drawn. Audio is assigned to PIC2 with the reported 32 Ω / 2 W speaker. Current ERC and connection results are in the [review summary](../review/README.md). Confirm actual sensor and PAM8302/filter wiring with the teammate.
3. **PIC2 firmware:** create an audio + ultrasonic target without `display.c` before connecting MCP and UART2. **Do not run the old Combined image on the new wiring:** it sends E-ink commands on MCP's SPI pins and drives pin 17 as an E-ink reset output, conflicting with PIC1's UART TX.
4. Add MCP initialization, switch debounce and Finish lamp control. Set the SS latch HIGH before enabling its output; normalize MCP BANK/IOCON and set OLATB LOW before making GPB0 an output. Drain SPI receive data and handle overflow. A PIC reset does not reset the MCP; explicitly reinitialize it and turn the lamp off. See [initialization details](pin_map.md#timer-and-firmware-reservations).
5. Add UART2 transport at proposed **115200 8N1**: PIC2 reports switch events, distance/validity and heartbeat; PIC1 sends lamp and audio/game commands. Include session/sequence, checksum, event acknowledgement/deduplication and restart/link-loss handling. Current UART1 text output is not this protocol. PIC1 must keep servicing this link during E-ink refreshes; the blocking EInkBench loop is not yet suitable for integrated gameplay.
6. Make ultrasonic sampling and debug logging nonblocking before combining them with event handling. Current polling can wait approximately 60 ms for two missing/late edges, plus UART logging; audio interrupts also delay sampled edge timestamps. Measure timing under audio load. Any later Input Capture design needs a separate timer review.
7. Keep game authority on PIC1: Start → dish intro → 60 s countdown; Finish unlocks after **30 s of cooking**, excluding intro. PIC2 follows lamp/audio commands; default to lamp off/audio muted before synchronization and on link loss. Keep audio heat thresholds consistent with the game's heat policy.

## Verification

- Read all teammate source, build and IDE files. Built all four CMake targets with XC32 6.00 and PIC32MX_DFP 1.7.380, with warnings treated as errors; all passed. Used an explicit installed DFP path because the copied project's default points to `../Lab2Project/packs/...`. Build output stayed in `/private/tmp/panic-pic2-code-review-20261114`; no flashing or source changes.
- Checked pin numbers and PPS selections against Microchip DS60001168L, Table 3 and Tables 11-1/11-2. [Datasheet](https://www.microchip.com/content/dam/mchp/documents/MCU32/ProductDocuments/DataSheets/PIC32MX1XX2XX283644-PIN_Datasheet_DS60001168L.pdf).
- Independent GPT-6 High review passed: no blocking pin, PPS, timer or UART crossover conflict.
- Native schematics and exports implement the PIC2 allocation, including the LCD. Filter values remain provisional.
