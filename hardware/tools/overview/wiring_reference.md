---
title: Panic at the Pan — Wiring Reference
subtitle: PIC1 · PIC2 · MCP23S17 | Physical DIP pin numbers | As built, November 26, 2026
template: doc
theme: shadcn
lang: en
---
## A Read this first

**Every number in the three chip tables is a physical DIP pin, not a port bit.**
Both PICs are PIC32MX170F256B, 28-pin DIP. The expander is MCP23S17, 28-pin DIP.
Viewed from above with the notch at the top: pin1 is upper left, pin14 lower left, pin15 lower right, pin28 upper right.

- **As built:** these tables match the final firmware (GameButtonsPIC1 / GameButtonsPIC2) and the native schematics. Verify each physical connection on your bench.
- Switch power off before moving wires. Label both ends with the chip name and physical pin.

**U1 = PIC1; U4 = PIC2; U11 = MCP.**

**U2 = display/servo/Finish buffer; U10 = separate ultrasonic buffer.**
Both buffers are 74ACT244 DIP-20. Their pin numbers are different from PIC and MCP pin numbers.

| Cable label | End A | End B |
|---|---|---|
| PIC1_TX → PIC2_RX | PIC1 pin21 | PIC2 pin17 |
| PIC2_TX → PIC1_RX | PIC2 pin21 | PIC1 pin17 |
| COMMON_GND | PIC1 GND | PIC2 GND, MCP GND and supply returns |

Do not cross-connect USB debug TX outputs with the PIC-to-PIC UART wires.

## B PIC1 — main controller, all 28 pins

| Physical pin | Signal / port | Connect to | Note |
|---:|---|---|---|
| **1** | MCLR | Reset / SNAP MCLR | 10 kΩ pull-up to 3.3 V; connect this PIC’s SNAP MCLR |
| **2** | RA0 / EINK_SS | E-ink ECS | Direct 3.3 V signal |
| **3** | RA1 / EINK_MOSI | E-ink MOSI | SPI1 DATA; direct 3.3 V |
| **4** | RB0 / PGED1 | SNAP programming DATA | Connect this PIC’s SNAP PGD |
| **5** | RB1 / PGEC1 | SNAP programming CLOCK | Connect this PIC’s SNAP PGC |
| **6** | RB2 / AN4 | Joystick VRx → PIC1 | Analog input; joystick VCC = 3.3 V |
| **7** | RB3 / AN5 | Joystick VRy → PIC1 | Analog input; joystick VCC = 3.3 V |
| **8** | VSS | Common GND | Ground pin; also connect pins19 and27 |
| **9** | RA2 | Spare | Leave unconnected |
| **10** | RA3 | Spare | Leave unconnected; audio is on PIC2 |
| **11** | RB4 / EINK_DC | E-ink D/C | Direct 3.3 V signal |
| **12** | RA4 / SPOON_PWM | U2 input17 → U2 output3 → S51 orange | 10 kΩ from input17 to GND; servo red = its own separate 5 V supply |
| **13** | VDD | 3.3 V | 100 nF capacitor to GND near this pin |
| **14** | RB5 / TREAT_PWM | U2 input2 → U2 output18 → MG995 signal | 10 kΩ from input2 to GND; servo red = 5 V load rail |
| **15** | RB6 / UART1_RX | USB-UART adapter TX → PIC1 | 3.3 V logic; optional unless typing commands |
| **16** | RB7 / UART1_TX | USB-UART adapter RX | Debug terminal; 115200 baud |
| **17** | RB8 / UART2_RX | PIC2 pin21 → PIC1 | Inter-PIC receive; direct 3.3 V |
| **18** | RB9 / EINK_RST | E-ink RST | Direct 3.3 V signal |
| **19** | VSS | Common GND | Ground pin; also connect pins8 and27 |
| **20** | VCAP | Own 10 µF capacitor → GND | Do not connect directly to GND, 3.3 V, or the other PIC’s VCAP |
| **21** | RB10 / UART2_TX | PIC2 pin17 | Inter-PIC transmit; direct 3.3 V |
| **22** | RB11 / STATUS_MOSI | U2 input13 → U2 output7 → top strip DIN | 5 V signal after buffer |
| **23** | RB12 / EINK_BUSY | E-ink BUSY → PIC1 | Digital input; direct 3.3 V |
| **24** | RB13 / STATUS_SS | U2 input15 → U2 output5 → both strips CS/SS | Some boards label this signal LOAD |
| **25** | RB14 / EINK_SCK | E-ink SCK | SPI1 CLOCK; direct 3.3 V |
| **26** | RB15 / STATUS_SCK | U2 input11 → U2 output9 → both strips CLK | SPI2 CLOCK; 5 V after buffer |
| **27** | AVSS | Common GND | Analog ground; connect even without ADC use |
| **28** | AVDD | 3.3 V | Separate 100 nF capacitor to GND near this pin |

## C PIC2 — sensor, LCD and audio, all 28 pins

| Physical pin | Signal / port | Connect to | Note |
|---:|---|---|---|
| **1** | MCLR | Reset / SNAP MCLR | 10 kΩ pull-up to 3.3 V; connect this PIC’s SNAP MCLR |
| **2** | RA0 / EXPANDER_SS | MCP pin11 / CS | 10 kΩ pull-up to 3.3 V at the CS signal |
| **3** | RA1 / EXPANDER_MOSI | MCP pin13 / SI | SPI1 DATA from PIC2 to MCP |
| **4** | RB0 / PGED1 | SNAP programming DATA | Connect this PIC’s SNAP PGD |
| **5** | RB1 / PGEC1 | SNAP programming CLOCK | Connect this PIC’s SNAP PGC |
| **6** | RB2 / US_TRIG | U10 input8 → U10 output12 → ultrasonic TRIG | Dedicated ultrasonic buffer; 10 kΩ input pulldown |
| **7** | RB3 / US_ECHO | ECHO divider junction → PIC2 | ECHO → 10 kΩ → junction → 15 kΩ → GND |
| **8** | VSS | Common GND | Ground pin; also connect pins19 and27 |
| **9** | RA2 | Spare | Leave unconnected |
| **10** | RA3 | Spare | Leave unconnected |
| **11** | RB4 / UART1_TX | USB-UART adapter RX | Debug terminal; 115200 baud |
| **12** | RA4 | Spare | Leave unconnected |
| **13** | VDD | 3.3 V | 100 nF capacitor to GND near this pin |
| **14** | RB5 / LCD_MOSI | LCD SDA / MOSI | Software SPI; direct 3.3 V |
| **15** | RB6 / UART1_RX | USB-UART adapter TX → PIC2 | 3.3 V logic; optional unless typing commands |
| **16** | RB7 / LCD_SCK | LCD SCL / SCK | Software SPI; not the debug TX pin on PIC2 |
| **17** | RB8 / UART2_RX | PIC1 pin21 → PIC2 | Inter-PIC receive; direct 3.3 V |
| **18** | RB9 / LCD_CS | LCD CS | 10 kΩ pull-up to 3.3 V (R9) |
| **19** | VSS | Common GND | Ground pin; also connect pins8 and27 |
| **20** | VCAP | Own 10 µF capacitor → GND | Do not connect directly to GND, 3.3 V, or the other PIC’s VCAP |
| **21** | RB10 / UART2_TX | PIC1 pin17 | Keep this wire; do not use teammate LCD CS21 assignment |
| **22** | RB11 / EXPANDER_MISO | MCP pin14 / SO → PIC2 | Keep this wire; do not use teammate LCD DC22 assignment |
| **23** | RB12 / LCD_DC | LCD D/C | Direct 3.3 V signal |
| **24** | RB13 / LCD_RST | LCD RES / RST | Direct 3.3 V signal |
| **25** | RB14 / EXPANDER_SCK | MCP pin12 / SCK | SPI1 CLOCK; existing bus stays dedicated to MCP |
| **26** | RB15 / AUDIO_PWM | Existing filter / coupling → PAM8302 audio input | Keep tested audio circuit; do not connect to speaker directly |
| **27** | AVSS | Common GND | Analog ground; connect even without ADC use |
| **28** | AVDD | 3.3 V | Separate 100 nF capacitor to GND near this pin |

GameButtonsPIC1/PIC2 drive everything in these tables: score/timer, E-ink, LCD, ultrasonic, audio, both servos, the switches, the flip input and both button lamps. Heat follows ultrasonic distance.

## D MCP23S17 — switches and button indicators, all 28 pins

| Physical pin | Signal / port | Connect to | Note |
|---:|---|---|---|
| **1** | GPB0 / FINISH_LED | U2 input8 → output12 → 1 kΩ → MOSFET Gate | Output; 10 kΩ pulldown at U2 input8 |
| **2** | GPB1 / START_LED | U2 input4 → output16 → 1 kΩ → separate Start MOSFET Gate | Output in GameButtonsPIC2; 10 kΩ pulldown at U2 input4 |
| **3** | GPB2 | Spare | Leave externally unconnected; current driver configures input |
| **4** | GPB3 | Spare | Leave externally unconnected; current driver configures input |
| **5** | GPB4 | Spare | Leave externally unconnected; current driver configures input |
| **6** | GPB5 | Spare | Leave externally unconnected; current driver configures input |
| **7** | GPB6 | Spare | Leave externally unconnected; current driver configures input |
| **8** | GPB7 | Spare | Leave externally unconnected; current driver configures input |
| **9** | VDD | 3.3 V | 100 nF capacitor directly between MCP pins9 and10 |
| **10** | VSS | Common GND | Not the same pin numbering as a PIC |
| **11** | CS / EXPANDER_SS | PIC2 pin2 → MCP | 10 kΩ pull-up to 3.3 V; selected LOW |
| **12** | SCK | PIC2 pin25 → MCP | SPI clock |
| **13** | SI / MOSI | PIC2 pin3 → MCP | Serial input to MCP |
| **14** | SO / MISO | PIC2 pin22 ← MCP | Serial output from MCP |
| **15** | A0 | Common GND | Address bit 0 |
| **16** | A1 | Common GND | Address bit 1 |
| **17** | A2 | Common GND | Address bit 2; address = 000 |
| **18** | RESET | Directly to 3.3 V | Do not leave floating; no reset pull-up resistor |
| **19** | INTB | Unconnected | Firmware polls inputs |
| **20** | INTA | Unconnected | Firmware polls inputs |
| **21** | GPA0 / ING1 | Protein switch → GND when closed | 10 kΩ from signal to 3.3 V; ON = LOW |
| **22** | GPA1 / ING2 | Carb switch → GND when closed | 10 kΩ from signal to 3.3 V; ON = LOW |
| **23** | GPA2 / ING3 | Vegetables switch → GND when closed | 10 kΩ from signal to 3.3 V; ON = LOW |
| **24** | GPA3 / ING4 | Spice switch → GND when closed | 10 kΩ from signal to 3.3 V; ON = LOW |
| **25** | GPA4 / ING5 | Oil switch → GND when closed | 10 kΩ from signal to 3.3 V; ON = LOW |
| **26** | GPA5 / FINISH_SW | Finish contact NO; contact COM → GND | 10 kΩ pull-up to 3.3 V; pressed = LOW |
| **27** | GPA6 / FLIP_SW | KW1-103 NO; COM → GND; NC unused | 10 kΩ to 3.3 V; pressed = LOW; each press counts one flip |
| **28** | GPA7 / START_SW | Start contact NO; contact COM → GND | 10 kΩ pull-up to 3.3 V; pressed = LOW |

For each contact, connect the signal at the junction of the pull-up and switch.
Closing the switch pulls that junction to GND. Do not put the switch in series with the MCP supply.

The Finish contact and its LED have separate terminals; pressing the contact does not directly power the LED.

**Flip:** count one debounced press, then require release before another count.
Use 20 ms debounce; a held switch at boot does not count.
This assumes a flip presses the switch. If lifting releases it, adjust the contact/polarity after checking the mounting.


## E Buffers and button LEDs — follow the complete path

**U2: display + spoon + Finish + Start, 74ACT244.** Input and output pins are not externally shorted together.
The signal passes through the chip.

| Source | U2 input | U2 output | Destination |
|---|---:|---:|---|
| PIC1 pin26 | 11 | 9 | Both status strips CLK |
| PIC1 pin22 | 13 | 7 | Top status strip DIN |
| PIC1 pin24 | 15 | 5 | Both status strips CS/SS |
| PIC1 pin12 | 17 | 3 | Spoon servo orange signal |
| PIC1 pin14 | 2 | 18 | Treat servo signal |
| MCP pin1 / GPB0 | 8 | 12 | 1 kΩ resistor → Finish MOSFET Gate |
| MCP pin2 / GPB1 | 4 | 16 | 1 kΩ resistor → separate Start MOSFET Gate |

| U2 pins | Connection |
|---|---|
| 20 | External 5 V; 100 nF capacitor to pin10 |
| 10 | Common GND |
| 1 and19 | GND; enable both banks |
| 6 | GND; unused input |
| 14 | Unconnected; unused output |
| 11 and13 | Each has its own 10 kΩ pulldown to GND; clock and DATA idle LOW |
| 15 | 10 kΩ pull-up to 3.3 V; SS idle HIGH |
| 2, 4, 8 and 17 | Each has its own 10 kΩ pulldown to GND; no direct GND jumper |

These resistors branch from the signal wires; they are not in series with the signals.

**U10: dedicated ultrasonic buffer, 74ACT244.**

| U10 pins | Connection |
|---|---|
| 8 → 12 | PIC2 pin6 → input8; output12 → sensor TRIG |
| 8 | Also 10 kΩ to GND |
| 20 / 10 | External 5 V / GND; 100 nF capacitor between them |
| 1 / 19 | GND / 5 V; first bank enabled, second bank disabled |
| 2, 4, 6, 11, 13, 15, 17 | GND; unused inputs |
| 18, 16, 14, 9, 7, 5, 3 | Unconnected; unused outputs |

**Finish LED circuit — 12 V button, separate from its contact:**

- MCP pin1 → U2 input8 → U2 output12 → 1 kΩ → 2N7000 Gate.
- Gate → 100 kΩ → GND. Source → common GND. Drain → LED negative terminal.
- +12 V → provisional 1 kΩ, ¼ W series resistor → LED positive terminal.
- Verify the actual MOSFET manufacturer’s Gate/Drain/Source order before wiring its legs.
- The button’s internal current limiter and LED current remain unconfirmed. The series resistor is an initial current-limiting choice.
- Start LED uses a separate copy of this MOSFET/LED circuit, controlled by MCP pin2 → U2 input4/output16. Remove any old direct GND jumper at input4.
- Start is ON in Welcome once the link is ready and OFF after Start. Finish is ON after 30 s of cooking.

The native schematic shows both 12 V lamp drivers: Q10 Finish and Q11 Start.

## F Peripheral connectors — power and remaining pins

| Peripheral | Connection details |
|---|---|
| Score/timer top strip | VCC = external 5 V; GND = common GND; DIN/CLK/CS from U2 outputs7/9/5 |
| Score/timer bottom strip | Top DOUT → bottom DIN; share CLK and CS/SS; supply both strips with 5 V and GND |
| Matrix chain | Two four-module strips = eight MAX7219 chips. Leave final DOUT open. Connect at IN/DIN, not OUT/DOUT. |
| Joystick | VCC = 3.3 V even if marked “+5V”; GND = common; VRx → PIC1 pin6; VRy → PIC1 pin7; SW unconnected |
| Joystick bypass | 100 nF across its 3.3 V and GND supply |
| S51 spoon servo | Orange → U2 output3; red → its own separate 5 V supply; brown → common GND |
| MG995 treat servo | Signal → U2 output18; red → 5 V load rail; brown → common GND |
| Ultrasonic sensor | VCC = external 5 V; GND = common; TRIG ← U10 output12; ECHO → divider below |
| ECHO divider | Sensor ECHO → 10 kΩ → junction → 15 kΩ → GND; junction → PIC2 pin7 |
| PAM8302 | Power from rated 5 V rail; common GND; PIC2 pin26 through the existing tested filter/coupling to amplifier input |
| Speaker | 32 Ω / 2 W across PAM8302 speaker + and −; neither speaker terminal goes to GND |
| LCD | VCC = regulated 3.3 V; GND = common; SDA14 / SCL16 / CS18 / DC23 / RES24 on PIC2 |
| LCD extras | A / B / PUSH / K0 and BLK unconnected; the backlight defaults on. No 5 V signal buffer. |

**E-ink: use printed labels, not an assumed header order.**

| E-ink label | Connection |
|---|---|
| VIN / GND | PIC1 regulated 3.3 V / common GND |
| ECS / MOSI / SCK | PIC1 pin2 / pin3 / pin25 |
| D/C / RST / BUSY | PIC1 pin11 / pin18 / pin23 |
| 3V3 | Unconnected: board regulator output, not the power-input pin |
| MISO | Unconnected in the current write-only connection |
| ENA / SRCS / SDCS | Unconnected on the tested legacy breakout; onboard pull-ups |

Keep the tested E-ink VIN supply at 3.3 V for this direct-logic wiring plan.
Verify board revision before applying these unused-pin instructions to another breakout.

## G Power, SNAP and USB debug

| Rail / connection | Loads / rule |
|---|---|
| Regulated 3.3 V | PIC VDD/AVDD, MCP, joystick, E-ink VIN; verify the combined load against supply capacity |
| External 5 V | Status strips, U2/U10 buffers, treat servo, ultrasonic and PAM8302 |
| Separate 5 V | Spoon servo only; its ground joins common GND |
| External 12 V | Rated button LED circuits through their current-limiting paths; never PIC or MCP GPIO |
| LCD 3.3 V | Verify backlight current; do not assume the ~100 mA lab regulator can supply it |
| Common GND | Join supply returns, both PICs, MCP, displays, buffers, sensor, amplifier and servo |
| Separate supplies | Do not parallel the lab and external 5 V outputs, or two regulator outputs |
| Breadboard rails | Some rails split halfway. Verify continuity with power OFF; bridge sections that should be one rail. |
| Decoupling | Each PIC: two 100 nF supply capacitors and its own 10 µF VCAP capacitor. MCP and each buffer: 100 nF. |

**SNAP: attach to one target PIC at a time, using the lab adapter labels.**

MCLR → target pin1; PGD → pin4; PGC → pin5; VTG → target 3.3 V; GND → common GND.

The target needs its external power. 
These are PIC pin numbers, not raw SNAP header positions.

**USB-UART adapter: use 3.3 V logic; leave adapter VCC unconnected.**

| Target | Adapter RX connects to | Adapter TX connects to | Ground |
|---|---|---|---|
| PIC1 | PIC1 pin16 | PIC1 pin15 | Common GND |
| PIC2 | PIC2 pin11 | PIC2 pin15 | Common GND |

Use 115200 baud on both debug ports. Flash the matched pair GameButtonsPIC1 + GameButtonsPIC2.
A power or signal wiring map does not mean every feature runs in every bench.

## H Sources and review scope

This reference matches the final firmware and the native schematics (November 26).
It is a wiring-management document, not confirmation of assembled hardware or complete-system operation.

- [Current pin map](../../docs/pin_map.md)
- [PIC2 LCD integration plan](../../docs/pic2_integration_plan.md)
- [Physical button bench](../../../firmware/bench/game_buttons/README.md)
- [Tested E-ink connection](../../docs/pan_eink_bench.md)
- [Actuator wiring](../../docs/actuators.md)
- [All-wire KiCad schematic](../../review/overview/connected_schematic.pdf)

Audio filter component values and the lamp series resistors remain provisional; keep the existing tested audio wiring.
