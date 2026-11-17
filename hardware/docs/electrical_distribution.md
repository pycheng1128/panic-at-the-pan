# Electrical distribution

**November 14:** native sheets now include the tested PIC1 E-ink, status strips and S51. Audio, ultrasonic and MCP23S17 stay on PIC2; see the [integration plan](pic2_integration_plan.md). Integrated firmware remains pending.

[Complete schematic](../review/overview/schematic.svg) · [Exact pin map](pin_map.md)

| Controller | Inputs | Outputs / responsibility |
|---|---|---|
| **U1 main PIC32** | Joystick ADC, E-ink BUSY, sensor reports over UART2 | Game state; SPI1 pan; SPI2 score/timer/heat; spatula motion; treat PWM |
| **U4 sensor PIC32** | Ultrasonic ECHO through divider; MCP23S17 over SPI1; UART2 commands | Ultrasonic TRIG/Core timer polling; audio PWM; switch debounce/reporting; Finish LED commands to MCP |
| **U11 MCP23S17** | Five ingredients, Finish, Start (GPA7), reserved optional flip | GPB0 drives Finish lamp through 74ACT244 + 2N7000 |

Both PICs are PIC32MX170F256B DIP-28. With E-ink connected, main has **two spare GPIO**, PIC2 has **eight**; MCP retains **seven**, with Start allocated and flip reserved separately. Each PIC keeps its own ICSP and UART1 debug connections.

## Display wiring

- Main SPI1 → **E-ink pan**, direct 3.3 V; D/C11, RST18 and BUSY23.
- Main SPI2 → 74ACT244 → **two stacked 8×32 strips**, eight MAX7219s, forming the 16×32 score/timer screen.
- Planned heat: **24 discrete LEDs, three rows of eight**, identical lit count, one additional MAX7219. Keep this entire assembly disconnected for the eight-driver bench; firmware must support nine drivers before adding it.
- U2: status11/13/15, Finish8 and S51 spoon17; unused inputs2/4/6 grounded. E-ink bypasses U2.

## UART2 link — proposed contract, not implemented

Direct 3.3 V TX/RX, common GND: **U1 pin21 → U4 pin17**, **U4 pin21 → U1 pin17**. J8/J9 show the crossed harness. Use 115200 baud, 8 data bits, no parity, one stop bit; no SCK/SS.

| Direction | Proposed messages |
|---|---|
| Sensor → main | Periodic switch-state snapshot, debounced edge/event sequence, echo distance plus validity, heartbeat and restart/session ID |
| Main → sensor | Finish lamp ON/OFF, audio/game commands, heartbeat, new-game/session synchronization |

Start closes SW27 to GND; sensor reads GPA7 LOW and reports a debounced `START_PRESSED`. Main accepts Start only in Welcome, stops the repeating welcome banner and scrolls the dish intro, then begins the 60-second countdown. Require release before rearming; held contacts across restart/reset do not create a new Start event. Ingredient events must belong to the accepted game session and occur after cooking begins.

Main alone owns the 30 s Finish eligibility rule, measured from cooking start after the dish intro. At 30 s it commands the lamp ON; sensor writes MCP GPB0 HIGH. A button press closes SW25 to GND; sensor reads GPA5 LOW and reports it. Main uses the press timestamp to enforce the 30 s minimum, even if its display tick has not yet transitioned to Finishable.

Use bounded packets with message type, length, sequence/session and checksum. Recover UART overrun/framing errors and resynchronize. A snapshot restores current state, but cannot recover a short press lost between reports: retain unacknowledged events for retry, and deduplicate them on main. Bound the event queue and report overflow instead of silently losing gameplay input.

After either PIC restarts, synchronize sessions and current switch states; do not reinterpret already-held contacts as new presses. Proposed behavior: PIC2 commands the lamp OFF and audio muted at boot, on a new main session and on heartbeat timeout. Main rejects stale reports and leaves heat data invalid on sensor timeout. Suggested first-test values: 20 ms state reports, 100 ms heartbeat, 300 ms timeout; tune after measurement. Exact packet format and firmware remain pending.

**Proposed startup/link-loss policy:** inhibit new spoon motion and treat releases until synchronized. The S51 hold/park/disable policy and treat closed pulse remain TODO; stopping pulses does not guarantee a safe position. Coordinate shared Timer2 ownership so stopping one servo does not stop the other. Resume only after fresh session synchronization and an explicit game restart. No integrated interlock is implemented yet.

## Power and startup

- **3.3 V:** both PICs, MCP23S17, joystick and E-ink VIN. Each PIC has its own VDD/AVDD bypass, VCAP capacitor, MCLR pull-up and SNAP header.
- **5 V / 3 A:** display boards, heat driver, buffers, ultrasonic, servo and audio share this total.
- **12 V / 5 A:** reserved load branch; it can also feed the existing breadboard regulator if its input specification permits.
- The breadboard regulator's **~100 mA allowance is not a validated two-PIC budget**. Measure total 3.3 V current and thermal margin. If inadequate, select one suitable regulator from 5 V; never parallel regulator outputs.
- Run both PICs from the common powered logic rail during programming. Keep load returns out of PIC breadboard ground paths. Verify supply returns, connectors, protection and wire sizes.

Separate E-ink, status and S51 bench tests worked; the teammate reports audio/ultrasonic working on PIC2. The complete system is not yet tested. Treat actuator, heat parts, sensor model, Finish lamp/R29, E-ink update policy and power budgets remain open.
