# Power + PIC32

[Schematic](../sheets/power_pic32.kicad_sch) · [Preview](../review/power_pic32/schematic.svg)

Two PIC32MX170F256B DIP-28 cores: **U1 main** (game, displays, servos) and **U4 sensor** (MCP23S17, ultrasonic, LCD, audio), as built for the final firmware.

| Connection | Each PIC |
|---|---|
| 3.3 V | VDD13, AVDD28; separate 100 nF capacitors |
| Ground | VSS8/19, AVSS27 |
| VCAP20 | Its own 10 µF to GND, ≥6.3 V, ESR ≤3 Ω |
| MCLR1 | Its own 10 kΩ pull-up to 3.3 V |
| ICSP | PGED1/p4, PGEC1/p5; main J2, sensor J70 |
| UART1 debug | Main J3: TX16 / RX15. PIC2 J71: TX11 / RX15. Both 115200 baud |
| UART2 link | Main TX21 → sensor RX17; sensor TX21 → main RX17; J8/J9 |

Supply capacitors and MCLR resistors have visible wires to the core. VCAP and reset/programming nets are separate between chips. SNAP headers use the lab adapter order, **not raw SNAP pin numbering**. USB-UART VCC is not connected.

| Supply | Route |
|---|---|
| Regulated 3.3 V | J1 → both PICs, MCP, joystick, E-ink VIN and LCD; C4 bulk bypass |
| Course 5 V / 3 A | J4 → J5/J6 and `+5V_LOAD`: strips, buffers, treat servo, ultrasonic, audio |
| Course 12 V / 5 A | J7 → `+12V_LOAD`: Finish and Start button LEDs |
| Separate 5 V | J41 on the Actuators sheet → `+5V_SPOON`: spoon servo only |

The existing breadboard module may derive 3.3 V from 12 V, but its ~100 mA capacity is **unverified for two PICs**. Choose a replacement regulator if the measured budget requires it. Use one 3.3 V source, common GND, and separate servo and lamp return wiring; do not parallel outputs.

PIC1: E-ink SPI1 2/3/25 plus D/C 11, RST 18, BUSY 23; status SPI2 22/24/26; joystick 6/7; spoon 12 and treat 14 through U2. PIC2: MCP SPI1 2/3/22/25; ultrasonic TRIG 6 / ECHO 7; LCD 14/16/18/23/24; audio 26. E-ink VIN joins the 3.3 V budget; its onboard 3V3 output stays isolated. Power budgets were not measured. [Pin map](pin_map.md).
