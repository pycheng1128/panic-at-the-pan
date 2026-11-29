# Electrical distribution

**As built (November 26)** for the final firmware, GameButtonsPIC1 / GameButtonsPIC2.

[Complete schematic](../review/overview/schematic.svg) · [All-wire schematic](../review/overview/connected_schematic.pdf) · [Exact pin map](pin_map.md)

| Controller | Inputs | Outputs / responsibility |
|---|---|---|
| **U1 main PIC32** | Joystick ADC, E-ink BUSY, reports from PIC2 over UART2 | Game state and scoring; SPI1 E-ink pan; SPI2 score/timer strips; S51 spoon and MG995 treat PWM |
| **U4 sensor PIC32** | Ultrasonic ECHO through divider; MCP23S17 over SPI1; commands from PIC1 over UART2 | Ultrasonic TRIG / Core timer timing; switch debounce and reporting; LCD heat screen; audio PWM; lamp outputs through the MCP |
| **U11 MCP23S17** | Five ingredients, Finish, pan flip (GPA6), Start (GPA7) | GPB0 Finish lamp and GPB1 Start lamp, each through 74ACT244 + 2N7000 |

Both PICs are PIC32MX170F256B DIP-28. Spare pins: PIC1 9 / 10, PIC2 9 / 10 / 12, MCP GPB2–GPB7. Each PIC keeps its own ICSP and UART1 debug connection.

## Display wiring

- PIC1 SPI1 → **E-ink pan**, direct 3.3 V; D/C11, RST18 and BUSY23.
- PIC1 SPI2 → 74ACT244 U2 → **two stacked 8×32 strips**, eight MAX7219s, forming the 16×32 score/timer screen.
- PIC2 software SPI → **ST7789 LCD heat screen**, direct 3.3 V; pins 14 / 16 / 18 / 23 / 24.
- U2 also buffers both servo signals (inputs 17 and 2) and both lamp gates (inputs 8 and 4). Input 6 is grounded.

## UART2 link

Direct 3.3 V TX/RX, common GND: **U1 pin21 → U4 pin17**, **U4 pin21 → U1 pin17**. J8/J9 show the crossed harness. 115200 baud, 8N1. The protocol is implemented in `firmware/link` ([details](../../firmware/link/README.md)):

| Direction | Contents |
|---|---|
| PIC2 → PIC1 | Button events with timestamps (reliable, acknowledged and de-duplicated), distance snapshots, heartbeat echo |
| PIC1 → PIC2 | Heartbeat every 100 ms carrying the lamp, audio zone, LCD mode, heat target and stir/flip counts |

- Frames are delimited, length-checked and CRC16-protected; bad frames are dropped.
- PIC2 mutes audio and turns both lamps off until the link is synchronized, and again after 600 ms without a heartbeat.
- A short glitch during a game resynchronizes within a 1.2 s grace period and the round continues. A longer loss returns the game to Welcome.
- Button presses held across a restart or reconnect don't count until released.

PIC1 alone owns the 30 s Finish rule, measured from the start of cooking. It uses the press timestamp from PIC2, so transport delay can't make an early press count.

## Power and startup

- **3.3 V:** both PICs, MCP23S17, joystick, E-ink and LCD. Each PIC has its own VDD/AVDD bypass, VCAP capacitor, MCLR pull-up and SNAP header.
- **5 V / 3 A load rail:** status strips, U2 / U10 buffers, ultrasonic, MG995 treat servo and the audio amplifier.
- **Separate 5 V for the spoon servo (J41):** sharing the load rail caused brown-out resets. Its ground joins the common GND.
- **12 V / 5 A:** Finish and Start button LEDs, each through its series resistor and 2N7000.
- The breadboard regulator's **~100 mA allowance is not a validated budget** for both PICs, the MCP, E-ink and LCD backlight. If it is inadequate, use one suitable regulator from 5 V; never parallel regulator outputs.
- Run both PICs from the common logic rail while programming. Keep servo and lamp returns out of the PIC breadboard ground paths.

The full game ran on the assembled hardware. Still provisional: lamp series resistors, audio filter values, the ultrasonic model and measured power budgets.
