# Inputs — I1

[Schematic](../sheets/inputs.kicad_sch) · [Preview](../review/inputs/schematic.svg) · **03 Inputs** in the hierarchy.

| Function | Draft circuit |
|---|---|
| Five ingredients + Finish | Six active-low contacts; individual 10 kΩ pull-ups to 3.3 V. Firmware debounce. |
| Joystick | Two 3.3 V potentiometer axes; wipers to ADC. Actual module/resistance/terminal order TBD. |
| Finish indicator | Separate low-side 2N3904 driver for a small LED, ≤10 mA. Button LED and series resistor R29 TBD. |
| Ultrasonic | Conditional 5 V sensor: trigger buffer, 10 kΩ/15 kΩ echo divider. Owned sensor model still unknown. |
| Pan flip | Optional contact example, **DNP**; sensor and rearm rule undecided. |

**MCU allocation:** 11 baseline signals: two ADC inputs, eight digital signals and one LED output. Optional flip adds one. The current whole-system proposal needs **20 GPIO against 17 available** after ICSP/UART reservations; allocation is unresolved. Connector orders are proposed; local signal labels do not connect to PIC pins across sheets.

Global supplies are `+3.3V`, `+5V_LOAD` and `GNDREF`. Inputs share the ~100 mA breadboard-module allowance on 3.3 V and the supplied 5 V / 3 A load budget. No 12 V input.

Before wiring:

- Confirm joystick resistance: a 10 kΩ pot presents at most 2.5 kΩ source resistance; PIC32 recommends ≤5 kΩ (datasheet Table 30-34). RV20/21 represent internal parts, excluded from PCB/BOM.
- Confirm Finish lamp voltage/current. Q10 uses onsemi TO-92 pins **1 E / 2 B / 3 C**, 2.2 kΩ base resistance and 100 kΩ pull-down. Its 40 V / 200 mA absolute maxima are not the design load; this circuit targets ≤10 mA. D10 represents the button LED, excluded from PCB/BOM.
- Confirm ultrasonic supply, trigger threshold and echo voltage. HC-SR04 is only a candidate. U10 needs a SOT-23/SC70 adapter; its 5 V TTL-compatible input accepts a 3.3 V trigger. The divider gives 3.0 V from a 5.0 V echo; it is unsuitable without review for a 3.3 V echo. Verify waveform/timing and sensor bypass needs.

Sources: [TI SN74AHCT1G125](https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf), [onsemi 2N3904](https://www.onsemi.com/pdf/datasheet/2n3903-d.pdf), local PIC32 datasheet.
