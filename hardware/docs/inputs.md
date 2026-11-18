# Inputs

[Schematic](../sheets/inputs.kicad_sch) · [Preview](../review/inputs/schematic.svg) · **03 Inputs** in the hierarchy.

| Function | Circuit / status |
|---|---|
| Five ingredients + Finish | Six active-low contacts to MCP23S17 GPA0–GPA5; individual 10 kΩ pull-ups to 3.3 V. Firmware debounce. |
| Start | SW27 momentary NO contact to GND; R37 = 10 kΩ pull-up to 3.3 V; `START_SW` → GPA7 / MCP pin 28. J26.1 signal, J26.2 GND. Press reads LOW. |
| Joystick | Tested 5-pin module: VCC3.3 V, GND, VRx→PIC1.6, VRy→PIC1.7; SW unused. Resistance still unconfirmed. |
| Finish indicator | MCP GPB0 → 74ACT244 channel 8→12 → 2N7000 Gate. LED target ≤10 mA; lamp/R29 pending. |
| Ultrasonic | Conditional 5 V sensor: dedicated 74ACT244 trigger buffer, 10 kΩ/15 kΩ echo divider; confirm actual sensor. |
| Pan flip | **KW1-103 → GPA6 / MCP pin27**; NO → J24.1/signal, COM → J24.2/GND; NC unused. 10 kΩ signal pull-up to 3.3 V. No extra PIC GPIO. Native schematic still marks the contact DNP. |

Ingredient, Finish and Start switches are available. Their physical integration remains pending; the Finish lamp voltage/current and R29 are still TODO. J21 is the four-wire PIC harness, not the joystick's physical five-pin header.

**Allocation:** U4 sensor PIC SPI1 serves the owned MCP23S17 DIP-28. Main U1 reads joystick ADC; U4 drives TRIG/p6 and polls ECHO/p7 using the Core timer. The sensor reports switches and distance to main over UART2. Main decides when Finish is valid and sends lamp commands back. See [pin map](pin_map.md) and [link behavior](electrical_distribution.md).

**Start behavior:** main accepts a debounced press only in Welcome. The status display loops “Welcome to Panic at the Pan” until that press, then scrolls the dish intro before starting the countdown. Rearm on release; a held button at boot/reset must not auto-start. Ingredient edges detected before Start are ignored. GameSM bench implements this sequence; physical Start input and UART transport remain pending.

MCP VDD9 = 3.3 V; VSS10 = GND, with C22 = 100 nF directly wired across them. A0/A1/A2 share a visible ground spine. RESET18 stays directly at 3.3 V. R34 pulls SS HIGH; R36 pulls GPB0 LOW at power-on. C20 is wired across the joystick harness supply, and C21 across the ultrasonic buffer supply.

The 3.3 V current budget includes both PICs, MCP, joystick and E-ink VIN; the existing ~100 mA regulator is not yet validated. Ultrasonic and buffer loads use the shared 5 V / 3 A rail.

## Finish indicator — selected 2026-11-09

- ✅ User selected **2N7000 + 74ACT244 buffer** for the Finish indicator. IRLZ34N is not needed for this small LED load.
- ✅ Drawn: U11 GPB0/p1 → U2 pin 8 → U2 pin 12 → R27 (1 kΩ) → Q10 Gate. U2 pin 8 is no longer grounded; pin 12 is no longer NC.
- ✅ R36 = 10 kΩ buffer-input pull-down; R28 = 100 kΩ Gate pull-down. Sensor firmware must write GPB0's output latch LOW before enabling output mode.
- [ ] Confirm actual lamp voltage/current and R29; verify the actual 2N7000 manufacturer pinout.

**Q10 reference pinout:** 1 Source to GND, 2 Gate, 3 Drain to LED cathode. [onsemi 2N7000](https://www.onsemi.com/download/data-sheet/pdf/2n7000-d.pdf) specifies RDS(on) ≤6 Ω at VGS = 4.5 V. J25 carries the **buffered 5 V Gate signal**, not a PIC or expander input.

Before wiring:

- Confirm joystick resistance: a 10 kΩ pot presents at most 2.5 kΩ source resistance; PIC32 recommends ≤5 kΩ (datasheet Table 30-34). RV20/21 represent internal parts, excluded from PCB/BOM.
- Finish LED target remains ≤10 mA; R29 is TBD. D10 represents the button LED, excluded from PCB/BOM.
- Confirm ultrasonic supply, trigger threshold and echo voltage. HC-SR04 is only a candidate. U10 is a dedicated DIP-20 74ACT244: input8 from PIC2.6, output12 to TRIG, VCC20 = 5 V, GND10/OE1 = GND, OE2 = 5 V. Unused inputs are grounded; unused outputs are open. The divider gives 3.0 V from a 5.0 V echo; it is unsuitable without review for a 3.3 V echo. Verify waveform/timing and sensor bypass needs.

## Candidate — LSM303D

User identified this part; not selected or confirmed acquired. It combines a 3-axis accelerometer and magnetometer (no gyroscope), with I²C/SPI interfaces. A proposed use is mounting it on the pan to detect a tilt threshold. Accelerometer-based tilt is most reliable when stationary or moving slowly; a fast flip adds acceleration, so filtering/threshold testing is needed. It is not an ultrasonic distance-sensor replacement. Verify the actual breakout board's supply and logic levels before drawing connections. [ST documentation](https://www.st.com/en/mems-and-sensors/lsm303d.html).

Sources: [TI SN74ACT244](https://www.ti.com/lit/ds/symlink/sn74act244.pdf), local PIC32 datasheet.

## KW1-103 flip count — November 16 allocation

Use the physical switch COM/NO/NC markings, not an assumed terminal order.
Confirm COM–NO is open at rest and closes when actuated with power off.
The proposed mounting presses the switch once per flip: HIGH → LOW counts once,
then stable HIGH release rearms it. Debounce both states for 20 ms; holding the
switch must not add counts. Start each game with a fresh count; a held-at-boot
contact must release before it can count. If the mounting releases the switch
on lift, select the contact/polarity accordingly before implementing the counter.

Firmware TODO: `firmware/pic2/Inputs.c` currently removes GPA6 events with `0xBF`.
Enable the event, relay it to PIC1, and implement a per-game count; scoring remains undecided.
No firmware or native schematic changes are included in this allocation update.

[KW1-103 series contact reference](https://www.toptek-co.com/public/micro_switch.pdf).
