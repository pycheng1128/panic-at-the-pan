# Displays

[Schematic](../sheets/displays.kicad_sch) · [Preview](../review/displays/schematic.svg)

| Display | Pins | Hardware |
|---|---|---|
| Pan / SPI1 | PIC1 MOSI3, SCK25, SS2; D/C11, RST18, BUSY23 | Adafruit 2.9-inch, 296×128 tri-color E-ink, 13-pin breakout |
| Score + timer / SPI2 | PIC1 MOSI22, SCK26, SS24 | Two 8×32 strips, stacked 16×32; four MAX7219s per strip |
| Heat screen / software SPI | PIC2 SDA14, SCL16, CS18, DC23, RES24 | 2.4-inch ST7789 LCD, 320×240 |

## E-ink pan

A1 connects directly at **3.3 V**, without U2. VIN uses the PIC 3.3 V supply; GND is common. Leave the breakout's **3V3 output**, MISO, ENA, SDCS and SRCS unconnected. Port names are printed board labels, not physical header-position numbers.

The **IL0373 / Z10 profile** works; the exact controller is unconfirmed. A full refresh takes **about 3–5 seconds**. The game uses a fast refresh mode with no cooldown, and ingredient switches flipped together share one refresh. [Wiring and power checks](pan_eink_bench.md).

## Score + timer

**A5 top strip shows SCORE / TIME; A6 bottom strip shows the values.** A5 DOUT → A6 DIN; CLK and SS are shared. Feed both strips with 5 V and common GND.

Firmware sends **eight 16-bit words (128 clocks)** per SS interval, farthest driver first. A6 DOUT stays open.

## Heat screen — ST7789 LCD on PIC2

A7 is a 2.4-inch 320×240 ST7789 module driven by PIC2 software SPI at **3.3 V**, with no buffer (`firmware/bench/lcd_pic2/LcdSoftSPI.h`).

| LCD label | PIC2 pin | Note |
|---|---|---|
| SDA | 14 / RB5 | MOSI |
| SCL | 16 / RB7 | Clock |
| CS | 18 / RB9 | R9 = 10 kΩ pull-up to 3.3 V keeps it deselected while PIC2 resets |
| DC | 23 / RB12 | Data / command |
| RES | 24 / RB13 | Reset |
| VCC / GND | 3.3 V / GND | Check that the 3.3 V supply can carry the backlight |
| BLK | open | Backlight defaults on |
| A / B / PUSH / K0 | open | Encoder header unused |

The screen shows the heat bar with the target band, the NOT ENOUGH / JUST RIGHT / TOO MUCH label, and a bottom line with the current ingredient's stir and flip counts. It redraws in steps of at most 1024 bytes so the UART link keeps running. If the picture is garbled, set `LCD_HALF_BIT_TICKS` back from 8 to the proven 40 ([GameButtons troubleshooting](../../firmware/bench/game_buttons/README.md)).

The earlier plan of 24 discrete heat LEDs on a ninth MAX7219 was dropped; the LCD replaced it.

## 74ACT244 — U2

| Signal | Input → output | Pull resistor on the input |
|---|---|---|
| Treat servo PWM (PIC1 pin14) | 2→18 | R41 10 kΩ to GND |
| Start lamp gate (MCP GPB1) | 4→16 | R39 10 kΩ to GND |
| Unused | 6 → GND; output 14 open | — |
| Finish lamp gate (MCP GPB0) | 8→12 | R36 10 kΩ to GND |
| Status SCK / MOSI / SS | 11→9 / 13→7 / 15→5 | R5 / R6 to GND; R7 to 3.3 V (SS idles HIGH) |
| S51 spoon PWM (PIC1 pin12) | 17→3 | R40 10 kΩ to GND |

VCC20 = 5 V; GND10 and enables 1/19 = GND. C5 = 100 nF across supply and return. The E-ink and LCD use no buffer channels.

**Power:** status strips and U2 use the course 5 V / 3 A load rail; the E-ink and LCD use the 3.3 V supply. Never power the LED strips from the ~100 mA breadboard regulator. J12 harness order is a proposal; match the actual board labels.

Sources: [TI 74ACT244](https://www.ti.com/lit/ds/symlink/sn74act244.pdf), [MAX7219](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX7219-MAX7221.pdf), [Adafruit E-ink pinouts](https://learn.adafruit.com/adafruit-2-9-eink-display-breakouts-and-featherwings/pinouts), [Adafruit ST7789 driver reference](https://github.com/adafruit/Adafruit-ST7735-Library/blob/master/Adafruit_ST7789.cpp).
