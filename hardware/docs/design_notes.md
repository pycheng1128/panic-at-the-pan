# Integration decisions

[Electrical distribution](electrical_distribution.md) · [Pin map](pin_map.md) · [Complete schematic](../review/overview/schematic.svg) · [All-wire schematic](../review/overview/connected_schematic.pdf)

| Controller | Inputs | Outputs |
|---|---|---|
| Main PIC32 U1 | Joystick ADC, E-ink BUSY, UART2 reports from PIC2 | Pan SPI1; score/timer SPI2; S51 spoon PWM and MG995 treat PWM through U2 |
| Sensor PIC32 U4 | Ultrasonic ECHO, MCP23S17 switches, UART2 commands from PIC1 | Ultrasonic TRIG; LCD heat screen (software SPI); audio PWM; both lamps through the MCP |
| MCP23S17 U11 | Five ingredients and Finish on GPA0–5, pan flip on GPA6, Start on GPA7 | Finish lamp on GPB0, Start lamp on GPB1, each through U2 + 2N7000 |

## As built (November 26)

- Both PICs are PIC32MX170F256B DIP-28; each has separate ICSP and debug UART1. They talk over crossed UART2 at 115200 8N1.
- Pan: **296×128 Adafruit 2.9-inch E-ink**, direct PIC1 SPI1. Status: two stacked 8×32 MAX7219 strips on PIC1 SPI2, 16×32 total.
- Heat: **2.4-inch ST7789 LCD** on PIC2 software SPI. It replaced the planned 24-LED bar on a ninth MAX7219.
- Spoon: Smraza S51 positional servo at the handle, following the joystick's X axis (about ±22.5°). PIC1 pin12 → U2 17/3. It has its own 5 V supply.
- Treat: MG995 gate servo. PIC1 pin14 → U2 2/18, 5 V load rail. It releases one pouch when the final score is 50 or more and closes 20 s later.
- Flip: KW1-103 limit switch on GPA6; each press counts one flip for the current ingredient.
- Finish: separate momentary contact and 12 V LED in one button. PIC1 enables Finish after 30 s of cooking and lights the lamp.
- Start: SW27 on GPA7 with R37 10 kΩ pull-up, plus its own 12 V lamp driver. A Start press in Welcome scrolls the dish, then starts the countdown; ingredients cannot start a game.

## Still provisional

| Item | Check |
|---|---|
| Power | Measure the 5 V / 3 A and 3.3 V loads; the ~100 mA breadboard regulator is not validated for both PICs, MCP, E-ink and LCD. |
| Lamps | R29 / R38 = 1 kΩ ¼ W is an initial limit; the buttons' internal limiters are unconfirmed. |
| Audio | Filter values R60–R63 / C60–C61 are provisional. |
| Inputs | Ultrasonic model and joystick resistance unconfirmed. |
| Wiring | Connectors, protection, wire sizes and the flexible pan cable were not formally selected. |

U10 is the dedicated PIC2 74ACT244 trigger buffer. U2 now buffers the status strips, both servo signals and both lamp gates. LSM303D and TB6612FNG were considered and not used.

Native KiCad files are the source of truth. Identical global labels join pages; local passives are wired directly where practical. The full game ran on the assembled hardware; PCB validation was not done.
