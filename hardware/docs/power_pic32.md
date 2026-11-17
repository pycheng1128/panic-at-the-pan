# Power + PIC32

[Schematic](../sheets/power_pic32.kicad_sch) · [Preview](../review/power_pic32/schematic.svg)

Two PIC32MX170F256B DIP-28 cores: **U1 main**, **U4 sensor + audio**. PIC2 pins now match the teammate Combined-code baseline. Physical wiring still needs confirmation.

| Connection | Each PIC |
|---|---|
| 3.3 V | VDD13, AVDD28; separate 100 nF capacitors |
| Ground | VSS8/19, AVSS27 |
| VCAP20 | Its own 10 µF to GND, ≥6.3 V, ESR ≤3 Ω |
| MCLR1 | Its own 10 kΩ pull-up to 3.3 V |
| ICSP | PGED1/p4, PGEC1/p5; main J2, sensor J70 |
| UART1 debug | Main J3: TX16 / RX15. PIC2 J71: TX11 / optional RX15; teammate output is 9600 baud |
| UART2 link | Main TX21 → sensor RX17; sensor TX21 → main RX17; J8/J9 |

Supply capacitors and MCLR resistors have visible wires to the core. VCAP and reset/programming nets are separate between chips. SNAP headers use the lab adapter order, **not raw SNAP pin numbering**. USB-UART VCC is not connected.

| Supply | Route |
|---|---|
| Regulated 3.3 V | J1 → both PICs, MCP, joystick and E-ink VIN; C4 bulk bypass |
| Course 5 V / 3 A | J4 → J5/J6 and `+5V_LOAD`; shared load budget |
| Course 12 V / 5 A | J7 → `+12V_LOAD` motor branch |

The existing breadboard module may derive 3.3 V from 12 V, but its ~100 mA capacity is **unverified for two PICs**. Choose a replacement regulator if the measured budget requires it. Use one 3.3 V source, common GND, and separate motor return wiring; do not parallel outputs.

PIC2: TRIG6, ECHO7, AUDIO_PWM26; MCP SPI1 and UART2 retain their planned pins. [Integration details](pic2_integration_plan.md). PIC1 pin12 now shows `SPOON_PWM` to U2 input17. Pins11/18/23 now connect to E-ink D/C/RST/BUSY; SPI1 pins2/3/25 remain unchanged. E-ink VIN joins the 3.3 V budget; its onboard 3V3 output stays isolated. Power budgets and integrated firmware remain pending.
