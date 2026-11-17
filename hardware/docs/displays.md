# Displays

[Schematic](../sheets/displays.kicad_sch) · [Preview](../review/displays/schematic.svg)

| Display | PIC1 pins | Confirmed hardware |
|---|---|---|
| Pan / SPI1 | MOSI3, SCK25, SS2; D/C11, RST18, BUSY23 | Adafruit 2.9-inch, 296×128 tri-color E-ink, 13-pin breakout |
| Score + timer / SPI2 | MOSI22, SCK26, SS24 | Two 8×32 strips, stacked 16×32; four MAX7219s per strip |
| Heat / planned | Shares status SPI2 | 24 discrete LEDs; one additional MAX7219, not part of the tested bench |

## E-ink pan — tested

A1 now replaces the old MAX7219 pan banks in KiCad. Connect signals directly at **3.3 V**, without U2. VIN uses the PIC 3.3 V supply; GND is common. Leave the breakout's **3V3 output**, MISO, ENA, SDCS and SRCS unconnected. Port names are printed board labels, not physical header-position numbers.

The **IL0373 / Z10 profile** displayed patterns and ingredient icons successfully; the exact controller remains unconfirmed. User-observed full refresh: **about 3–5 seconds**. Keep the bench's **180-second cooldown**; game refresh scheduling and partial refresh are not implemented. [Wiring and power checks](pan_eink_bench.md) · [EInkBench](../../firmware/bench/eink/README.md).

## Score + timer — tested

**A5 top strip shows SCORE / TIME; A6 bottom strip shows the values.** A5 DOUT → A6 DIN; CLK and SS are shared. Feed both strips with 5 V and common GND.

The current bench sends **eight 16-bit words (128 clocks)** per SS interval, farthest driver first. A6 DOUT stays open. The schematic also draws the planned heat extension: **leave that entire heat assembly disconnected for the eight-driver bench**. Adding U3 makes nine drivers and requires firmware changes first. [Bench instructions](../../firmware/bench/score_timer/README.md).

## 74ACT244 — U2

| Signal | Input → output |
|---|---|
| Status SCK / MOSI / SS | 11→9 / 13→7 / 15→5 |
| Finish LED | 8→12 |
| S51 spoon PWM | 17→3; PIC1 pin12 |
| Unused former pan channels | Inputs2/4/6 → GND; outputs18/16/14 open |

VCC20 = 5 V; GND10 and enables1/19 = GND. C5 = 100 nF across supply/return. R5/R6/R40 pull SCK/MOSI/spoon LOW; R7 pulls status SS HIGH to 3.3 V. E-ink uses no buffer channels.

## Heat bar — 24 discrete LEDs

Planned U3 is one **MAX7219 DIP-24**, last in the future nine-driver status chain. Its DIG0/1/2 drive three separate cathode rows; eight segment lines drive the anode columns. DIG3–7 and DOUT remain unconnected. Do not tie digit outputs together.

| Left-to-right column / data bit | Segment | U3 pin |
|---:|---|---:|
| 0 | G | 17 |
| 1 | F | 15 |
| 2 | E | 21 |
| 3 | D | 23 |
| 4 | C | 20 |
| 5 | B | 16 |
| 6 | A | 14 |
| 7 | DP | 22 |

Row cathodes connect to **DIG0/p2, DIG1/p11, DIG2/p6**. At heat level `n` from 0 to 8, write mask `(1u << n) - 1u` to digit registers 1, 2 and 3. All three rows then show the same count. This is a firmware requirement, not implemented code.

- R8 **68 kΩ provisional**: ISET18 to 5 V; targets roughly 10 mA peak for red LEDs near Vf=2 V. Confirm actual LED current/voltage and brightness.
- C6 = 100 nF and C7 = 10 µF locally across 5 V/GND; ground both pins4/9.
- Initialize while shutdown: no-decode0x09=0, scan-limit0x0B=7, test0x0F=0; clear all eight digit registers, set modest intensity, then enable normal operation0x0C=1.
- Keep unused digit registers4–8 zero. Eight-row scanning gives 1/8 duty; average LED current is much lower than the peak. Validate brightness before increasing current or changing scan count.

**Power:** status strips, heat and buffers share the course 5 V / 3 A load budget; E-ink VIN belongs to the 3.3 V budget. Both budgets still need measurement. Never power LED strips from the ~100 mA breadboard regulator. J12 harness order is proposed; match actual board labels.

Sources: [TI 74ACT244](https://www.ti.com/lit/ds/symlink/sn74act244.pdf), [MAX7219](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX7219-MAX7221.pdf), [Adafruit E-ink pinouts](https://learn.adafruit.com/adafruit-2-9-eink-display-breakouts-and-featherwings/pinouts).
