# Hardware design reference

Revision P1 — November 7, 2026. **Overview plus a detailed core draft; not yet wiring-ready.** See [Power + PIC32](power_pic32.md) for the new page.

## Open in KiCad

Open [panic_at_the_pan_interfaces.kicad_pro](panic_at_the_pan_interfaces.kicad_pro), then its schematic. It is native KiCad 9 format, created and checked with the installed KiCad **9.0.7**. [SVG preview](review/panic_at_the_pan_interfaces.svg).

The schematic uses editable functional assembly symbols with named electrical nets. `B1`–`B10` represent assemblies, not individual purchased components. `L1`, `R1`, etc. are **logical port identifiers, not package pins or connector positions**. Symbols are excluded from the physical BOM and PCB. The local `Plan.kicad_sym` and `sym-lib-table` keep the document portable.

The overview captures what needs to connect. Its child sheet now contains the component-level core and proposed power/debug connectors. Peripheral circuits, protection and gameplay pin assignments remain unfinished. Do not wire hardware from overview block port numbers.

## Current decisions and document precedence

The course PDF governs requirements; the FSM governs gameplay behavior. Later user decisions refine the hardware:

- Existing MAX7219 panels supply score, timer, ingredient icons, swirl and heat feedback; no extra LED hardware in the baseline.
- Spoon travels in a circle; joystick controls direction only. This supersedes the earlier prose about the spoon mirroring joystick position.
- Flame cutout rises through a slot; no separate door required.
- One sealed Gushers pouch per completed game; dispenser geometry still undecided.
- One PIC32MX170F256B. The course Events and Services framework remains the firmware platform.

The original story and FSM are preserved. Before implementing their Stir service, explicitly reconcile direction-only motor control with the old position-following language, stir detection/deadband, and the new neutral/stop behavior. Burn hysteresis and activity semantics are also unresolved in the original documents.

## KiCad integration findings

The connected plugin catalog returned no KiCad plugin. Community MCP servers exist, but none was installed or connected during this work. KiCad's official documentation says **KiCad 9/10 IPC supports the PCB editor**, while schematic IPC support is introduced in KiCad 11. This laptop has 9.0.7; therefore direct native-file generation plus `kicad-cli` validation was used. No global KiCad configuration was modified.

- [Official IPC API status](https://dev-docs.kicad.org/en/apis-and-binding/ipc-api/for-addon-developers/index.html)
- [KiCad 9 CLI documentation](https://docs.kicad.org/9.0/en/cli/cli.html)

## Planned component-level sheets

| Sheet | Contents to draw next | Existing reference |
|---|---|---|
| 01 — Power and PIC32 core (P1 drawn) | Review supply ratings, actual board/package and proposed connectors | Lab 2 core and schematic; [current page](power_pic32.md) |
| 02 — Inputs | Five ingredient switches, Finish switch, joystick potentiometer, ultrasonic trigger/echo interface | New input hardware plus lab GPIO/ADC practices |
| 03 — Displays | 74ACT244, MAX7219 board connectors and power routing | Lab 2 wiring and Lab 3 display driver |
| 04 — Actuators and audio | Servo connectors, Finish LED transistor, audio filter/amp/speaker | Final actuator and button data sheets |

## Power architecture

| Rail in the draft | Intended loads | Status |
|---|---|---|
| `3V3` | PIC32 VDD/AVDD, joystick potentiometer, switch pull-ups | Voltage available; source/regulator capacity unknown |
| `5V_LOGIC` | MAX7219 boards, 74ACT244, HC-SR04, audio amp and Finish light | Proposed branch of supplied 5 V |
| `5V_ACT` | Spoon, flame and treat servos | Proposed separately wired branch of supplied 5 V |
| `GND` | Common logic/signal reference and power return | Route motor return currents away from MCU/ADC return paths |

`5V_LOGIC` and `5V_ACT` are conceptual distribution branches, not two external supplies. The detailed core sheet shows J5/J6 as separate wiring branches on one `5V` net. Overview nets do not electrically connect into the child sheet yet. Do not parallel independently regulated outputs. Confirm source ratings and breadboard regulator ratings before choosing the actual distribution.

The specification requires operation connected only to provided project power supplies. It gives no numeric voltage/current ceiling. Internal conversion is not expressly addressed; if needed, confirm that arrangement with teaching staff. There is no established need for a voltage above 5 V in the baseline.

Budget current from the final components, not the microcontroller pin rating:

`I_5V_required >= sum(simultaneous servo peak currents) + display current at chosen brightness/pattern + audio peak + sensor/buffer/light current + margin`

The micro FS90R reference lists 130 mA no-load and 800 mA stall **at 6 V**; these are not measured 5 V currents or the current of the larger FS5106R. Obtain peak/stall data for each selected servo and measure startup under the actual mechanism. Do not power motors from PIC32 GPIO or the 3.3 V logic regulator. Bulk capacitance helps transients but cannot compensate for an undersized supply.

### PIC32 core to preserve

Reuse the working Lab 2 core. Verify against the exact 28-pin package: VDD/AVDD at 3.3 V, every VSS/AVSS grounded, local ceramic decoupling, MCLR pull-up and accessible programming pins. VCAP requires its own specified low-ESR capacitor to ground (the family data sheet specifies 10 µF ceramic/tantalum); it is not a supply output for peripherals. Preserve programmer compatibility rather than adding arbitrary capacitors to PGEC/PGED.

See the [Microchip family data sheet, section 2](https://www.microchip.com/content/dam/mchp/documents/MCU32/ProductDocuments/DataSheets/PIC32MX1XX2XX283644-PIN_Datasheet_DS60001168L.pdf).

## Input circuits

### Ingredient and Finish switches

Proposed circuit per input: contact between named signal and GND; nominal 10 kΩ pull-up to 3.3 V. Value is a design proposal, not a measured requirement. Firmware handles debounce and active-low interpretation. Toggle edge behavior follows the FSM; spring-return controls need deliberate event/debounce semantics. The Finish button's lamp terminals are electrically separate from its switch terminals.

### Joystick

Power the potentiometers from 3.3 V and GND, with the selected wiper to `JOY_DIR_ADC`. One axis supports clockwise/neutral/counterclockwise selection; a second ADC axis is optional and not allocated. Mechanical centering, direction convention and deadband remain TBD. Do not wire a 5 V potentiometer wiper directly into a 3.3 V ADC.

Direction thresholds alone do not demonstrate proportional analog behavior. The game brief relies on continuously measured distance driving heat/scoring for that behavior; preserve that continuous mapping when implementing the Heat service.

### Ultrasonic candidate: HC-SR04

- Supply 5 V and common GND.
- `US_TRIG` is a 3.3 V MCU signal. A spare 74ACT244 channel can translate it to a 5 V trigger; verify enable states and selected sensor timing.
- Echo is a 5 V-side signal. Proposed divider: **10 kΩ from ECHO to MCU input, 15 kΩ from input to GND**. Nominal 5 V becomes 3.0 V. Verify thresholds, tolerances, actual maximum echo voltage and edge timing before finalizing. The divider belongs inside B5, before `US_ECHO_3V3`.
- Use a timed trigger and input-capture/edge-timing path with missing-echo timeout. Physical input-capture pin choice remains TBD.
- Keep this conditioned input compatible with a 3.3 V pin rather than assuming every PIC32 pin is 5 V tolerant.

## Existing display subsystem

Lab 2 specifies a 5 V-powered **74ACT244** between 3.3 V PIC32 SPI signals and the 5 V MAX7219 display. Tie enable pins to their active state, terminate unused buffer inputs, and provide local decoupling in the detailed circuit. Check available spare channels before purchasing another buffer.

Lab 3's `DM_Display.c` has four 8×8 modules and an eight-row, 32-bit-per-row buffer. It is a useful starting driver, but it hardcodes one four-module chain. The P0 drawing proposes a common serial chain for all displays to conserve pins; separate services can own logical regions while one transport serializes updates. More boards require changed chain length, buffering and orientation handling. Independent chip-select groups remain an alternative that costs more pins.

Do not connect several board DIN inputs in parallel if they need different content. A chain connects upstream DOUT to downstream DIN while sharing clock/load. Feed display power with suitable branch wiring rather than expecting thin daisy-chain jumpers to carry all downstream current.

The lab driver calls blocking `SPIOperate_SPI1_Send16Wait()`. It must be adapted before use in the nonblocking gameplay services. The scaffold keeps this limitation visible.

References: [Lab 2 instructions](../../Lab2/ME218a-Lab-2-description2627_V1.pdf), [Lab 3 instructions](../../Lab3/ME218aLab3Description_2627.pdf), [MAX7219 data sheet](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX7219-MAX7221.pdf).

## Actuators, light and audio

| Signal | Intended load | Detailed circuit still needed |
|---|---|---|
| `SPOON_PWM` | Continuous-rotation servo | Neutral calibration and fixed direction speeds; support offset arm mechanically |
| `FIRE_PWM` | Positioning servo | Linkage geometry, end positions and guided cutout travel |
| `TREAT_PWM` | Positioning servo | One-pouch separating mechanism; second gate may add a fourth PWM signal |
| `FINISH_LED` | Button illumination | Low-side transistor/MOSFET, off-state bias, LED resistor if not built into selected button |
| `AUDIO_PWM` | Filter then PAM8302 input | PWM carrier/sample scheme, reconstruction filter, input level and gain |

Servo signal voltage compatibility must be checked for the final models. Candidate FEETECH units linked in the purchase list accept 3.3 V control signals, while motor power comes from the actuator rail. A conventional RC servo already contains its motor driver: no external H-bridge is needed for this candidate architecture. Connector order must be checked on the actual parts; the P0 drawing assigns no physical pin order.

For the Finish light, a small NPN with base resistor and base-emitter pull-down, or a suitable 3.3 V gate-drive MOSFET, can switch the lamp return. Check the button's built-in resistor and rated current before choosing parts.

The PAM8302 amplifies a waveform; it does not generate sound. Filter/attenuate PIC32 PWM into the analog input. The speaker connects between the amplifier's OUT+ and OUT-; neither speaker lead goes to GND. Confirm the amplifier module's coupling and gain before selecting the RC filter. [PAM8302 documentation](https://learn.adafruit.com/adafruit-pam8302-mono-2-5w-class-d-audio-amplifier).

## Pin and peripheral allocation worksheet

No new physical assignments are approved by this draft. Distinguish inherited lab reservations from new signals.

| Function | Inherited lab evidence / allocation constraint |
|---|---|
| ICSP1 | Lab 2 uses RB0/PGED1 and RB1/PGEC1, plus MCLR. Reserve for programming/debugging initially. |
| UART1 | Active Lab 3 `terminal.c` branch uses **RB6 RX / RB7 TX**, 115200 baud. The RB2/RB3 option is commented out. |
| SPI1 clock | RB14/SCK1 in the reused SPI HAL. |
| SPI1 data and load | Lab configuration uses RA1/SDO1 and RA0/SS1. Keep as candidates, not a final project map. |
| SPI completion | Reused SPI HAL uses INT4 rising-edge flag for SS completion; reserve/rework this resource alongside ultrasonic capture. |
| RB15 | Framework timing instrumentation exists behind `LED_DEBUG`; inactive by default. Revisit if enabling it. |
| Joystick | One ADC-capable pin; ensure analog mode is configured for this channel only. |
| Ultrasonic echo | An appropriate input-capture/PPS-capable pin; reserve its timer/capture resources. |
| Servo outputs | Three PWM outputs initially; timer period shared where compatible. Fourth may be needed. |
| Audio | PWM/timer resource independent of servo-period requirements. |
| Framework clock | Preserve the course core-timer time base. |

The 28-pin device exposes 21 general I/O pins; reserving two ICSP and two UART pins leaves 17. The minimal proposal uses exactly 17: six switch inputs + one ADC + two ultrasonic signals + three servo outputs + three display signals + one light control + one audio signal. This is a **count, not proof of a routable pin/peripheral map**. ADC, PPS, fixed SCK, timer and oscillator/JTAG configuration still constrain placement.

A second joystick axis, fourth servo or independent display chip selects require revisiting this budget. An optional 3.3 V MCP23017 on two I²C pins can move six switch inputs off the MCU, freeing four pins; use input-capable ports such as GPA0–GPA5. It is not included in P0 or firmware initialization. [Current Microchip MCP23017 documentation](https://www.microchip.com/en-us/product/MCP23017).

## Review status and next decisions

- Native schematic export, netlist generation and block-level ERC are checked in `review/`.
- Every functional signal is joined by a named net; 5 V branches remain separate logical nets.
- Overview block pins are passive planning ports; the core page has actual components and 17 temporarily unassigned GPIO pins. **A clean ERC result does not verify power capacity or hardware performance.** There is no PCB or fabrication output.
- Still needed: supply current ratings, number/dimensions of displays, pan/orbit dimensions, flame travel, mechanism loads, pouch capacity and final switch style.
- Before wiring: replace functional blocks with real circuits, assign physical connectors and MCU pins, check power/ground paths, verify resource mapping, then rerun ERC and bench-test each subsystem.

## Reproducing checks

From the repository root on this Mac:

```sh
KICAD_CLI=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
"$KICAD_CLI" sch export svg -o hardware/review/ hardware/panic_at_the_pan_interfaces.kicad_sch
mv "hardware/review/panic_at_the_pan_interfaces-01 Power + PIC32 core.svg" hardware/review/power_pic32.svg
"$KICAD_CLI" sch export netlist --format kicadxml -o hardware/review/interfaces.net.xml hardware/panic_at_the_pan_interfaces.kicad_sch
"$KICAD_CLI" sch erc --format json --exit-code-violations -o hardware/review/erc.json hardware/panic_at_the_pan_interfaces.kicad_sch
```

`tools/generate_interface_draft.py` records how P0 was created and now refuses to run while the detailed core sheet exists. Edit the native schematics in KiCad.
