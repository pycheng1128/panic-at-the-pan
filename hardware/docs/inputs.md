# Inputs

[Schematic](../sheets/inputs.kicad_sch) · [Preview](../review/inputs/schematic.svg) · **03 Inputs** in the hierarchy.

| Function | Circuit |
|---|---|
| Five ingredients + Finish | Six active-low contacts to MCP23S17 GPA0–GPA5; individual 10 kΩ pull-ups to 3.3 V |
| Start | SW27 momentary NO contact to GND; R37 = 10 kΩ pull-up to 3.3 V; `START_SW` → GPA7 / MCP pin 28. J26.1 signal, J26.2 GND |
| Pan flip | KW1-103 limit switch → GPA6 / MCP pin 27; NO → J24.1 / signal, COM → J24.2 / GND, NC open; R33 = 10 kΩ pull-up to 3.3 V |
| Joystick | 5-pin module: VCC 3.3 V, GND, VRx → PIC1 pin6, VRy → PIC1 pin7; SW unused |
| Finish and Start lamps | MCP GPB0 / GPB1 → U2 → 1 kΩ → 2N7000 low-side switch → 12 V button LED |
| Ultrasonic | 5 V sensor: dedicated 74ACT244 trigger buffer (U10), 10 kΩ / 15 kΩ echo divider → PIC2 pin7 |

J21 is the four-wire PIC harness, not the joystick's physical five-pin header.

**Allocation:** PIC2 (U4) SPI1 serves the MCP23S17. PIC1 (U1) reads the joystick ADC. PIC2 drives TRIG / pin6 and times ECHO / pin7 with the Core timer, then reports switches and distance to PIC1 over UART2. PIC1 decides when Finish is valid and commands both lamps. See the [pin map](pin_map.md) and [link behavior](electrical_distribution.md).

**Debounce (PIC2 `Inputs.c`):** inputs are sampled about every 2 ms. A contact must read released for 20 ms, then pressed for 20 ms, to count once. A button held at boot, restart or reconnect does nothing until it is released.

**In the game:**
- Start is accepted only in Welcome. The status strips loop "Welcome to Panic at the Pan" until then, then scroll the dish before the countdown.
- Each flip-switch press counts one flip for the current ingredient (+2 up to that ingredient's ideal count, −2 beyond it).
- Ingredient switches, flips, a hand within 40 cm and real joystick moves all count as activity for the 20 s idle timeout.

MCP VDD9 = 3.3 V; VSS10 = GND, with C22 = 100 nF directly across them. A0/A1/A2 = GND (address 000). RESET18 is tied directly to 3.3 V. R34 pulls SS HIGH. The GPB0 / GPB1 pull-downs (R36 / R39) sit at the U2 inputs on the Display sheet. C20 bypasses the joystick supply and C21 the ultrasonic buffer.

The 3.3 V budget covers both PICs, the MCP, joystick, E-ink and LCD; the ~100 mA breadboard regulator is not validated for all of it. Ultrasonic and buffer loads use the 5 V load rail.

## Button lamps — Finish and Start

Two identical low-side drivers, one per 12 V button LED:

| | Finish | Start |
|---|---|---|
| MCP output | GPB0 / pin1 | GPB1 / pin2 |
| U2 channel | 8 → 12 | 4 → 16 |
| U2 input pull-down | R36 10 kΩ | R39 10 kΩ |
| Gate resistor | R27 1 kΩ | R26 1 kΩ |
| Gate pull-down | R28 100 kΩ | R35 100 kΩ |
| MOSFET | Q10 2N7000 | Q11 2N7000 |
| LED series resistor | R29 1 kΩ ¼ W* | R38 1 kΩ ¼ W* |
| Harness | J25 | J27 |

- +12 V → series resistor → LED anode; LED cathode → drain; source → GND. Gate LOW = lamp off.
- *The series resistors are a provisional current limit; the buttons' internal limiters are unconfirmed.
- PIC2 writes the GPB output latches LOW before switching them to outputs. Without a synchronized link, both lamps are off.
- The Start lamp is on in Welcome once the link is ready and goes off when the game starts. The Finish lamp comes on after 30 s of cooking.
- **2N7000 reference pinout:** 1 Source, 2 Gate, 3 Drain. Check the actual manufacturer's pinout before wiring. [onsemi 2N7000](https://www.onsemi.com/download/data-sheet/pdf/2n7000-d.pdf) specifies RDS(on) ≤ 6 Ω at VGS = 4.5 V. J25 / J27 carry the buffered 5 V gate signal, not a PIC or expander input.

## Checks still worth doing

- Joystick resistance: a 10 kΩ pot presents at most 2.5 kΩ source resistance; the PIC32 recommends ≤ 5 kΩ (datasheet Table 30-34). RV20/21 stand for the internal pots and are excluded from PCB/BOM.
- Ultrasonic: HC-SR04-type sensor. U10 is a dedicated 74ACT244: input8 from PIC2 pin6, output12 to TRIG, VCC20 = 5 V, GND10 / OE1 = GND, OE2 = 5 V; unused inputs grounded, unused outputs open. The divider turns a 5.0 V echo into 3.0 V; it is unsuitable for a 3.3 V echo without review.
- KW1-103: use the switch's COM / NO / NC markings, not an assumed terminal order. COM–NO should be open at rest and close when the pan flips.

An LSM303D tilt sensor was considered for flip detection and not used; the limit switch replaced it.

Sources: [TI SN74ACT244](https://www.ti.com/lit/ds/symlink/sn74act244.pdf), [KW1-103 series contact reference](https://www.toptek-co.com/public/micro_switch.pdf), local PIC32 datasheet.
