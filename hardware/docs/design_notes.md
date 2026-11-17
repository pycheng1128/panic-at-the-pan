# Integration decisions

[Electrical distribution](electrical_distribution.md) · [Pin map](pin_map.md) · [Complete schematic](../review/overview/schematic.svg)

| Controller | Inputs | Outputs |
|---|---|---|
| Main PIC32 U1 | Joystick ADC, E-ink BUSY, UART2 sensor reports | Pan SPI1; score/timer/heat SPI2; S51 spoon PWM, treat PWM |
| Sensor PIC32 U4 | Ultrasonic ECHO, MCP23S17 switches, UART2 commands | Ultrasonic TRIG; audio PWM; Finish LED command through MCP |
| MCP23S17 U11 | Five ingredients, Finish, Start on GPA7, optional flip on GPA6 | Finish LED on GPB0 through 74ACT244 + 2N7000 |

## Confirmed direction

- Both PICs are PIC32MX170F256B DIP-28; each has separate ICSP and debug UART1.
- Pan: tested **296×128 Adafruit 2.9-inch E-ink**, direct PIC1 SPI1. Status: two stacked 8×32 MAX7219 strips on PIC1 SPI2, 16×32 total.
- Heat: **three rows of eight discrete LEDs**, same lit count. The planned ninth MAX7219 adds no PIC pins; current eight-driver bench requires the heat assembly disconnected.
- Spoon: owned Smraza S51 positional servo at the handle. PIC1 pin12 → U2 17/3; intended sweep ≤90° after calibration. CW/CCW joystick control is a bench draft; original X-only motion worked. Flame mechanism removed.
- One sealed treat pouch per completed game. Flip sensing/animation/bonus remains optional; GPA6 is reserved.
- Finish: separate momentary contact and LED within one button. Main controls the 30 s eligibility rule; sensor drives the selected buffer + 2N7000 circuit.
- Start: SW27 momentary contact on GPA7 / pin 28, with R37 10 kΩ pull-up. A fresh Start press ends the repeating welcome banner, scrolls the dish intro, then begins countdown; ingredients cannot start a game.

## Remaining decisions

| Item | Next check |
|---|---|
| Power | Inspect supplies; close shared 5 V/3 A and two-PIC 3.3 V budgets. Existing regulator allowance ~100 mA. |
| Motion | S51 selected; calibrate linkage travel and current. Treat servo/gate remain TBD. |
| Displays | Confirm E-ink controller/update policy and heat LED ratings; integrate ninth status driver. |
| Inputs | Confirm ultrasonic model, joystick resistance and Finish lamp/R29. |
| Firmware | Integrate tested benches, MCP switches, heat and reliable UART2 events/restart handling. |
| Wiring | Select connectors, protection, wire sizes and flexible pan cable routing. |

U10 is the dedicated PIC2 74ACT244 trigger buffer; U21 remains the proposed treat buffer. U2 input17/output3 now serves the S51; R40 pulls its input LOW. LSM303D/TB6612FNG remain unselected alternatives, described in their module notes.

Native KiCad files are the source of truth. Identical global labels join pages; local passives are wired directly where practical. E-ink/status/S51 bench tests worked; audio/ultrasonic success is teammate-reported. Integrated-system and PCB validation remain pending.
