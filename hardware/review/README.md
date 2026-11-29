# Schematic review

Updated November 26, 2026. The native KiCad sheets follow the final firmware (GameButtonsPIC1 / GameButtonsPIC2).

| Preview | Scope |
|---|---|
| [PIC1 / PIC2 / MCP wiring tables](overview/wiring_reference.html) | All physical pins, complete buffer paths, power and peripheral connectors (November 16 snapshot) |
| [All-wire schematic (PDF)](overview/connected_schematic.pdf) · [SVG](overview/connected_schematic.svg) · [KiCad](overview/connected_schematic.kicad_sch) | All five sheets on one KiCad page: 101 components, every net drawn as wire |
| [Complete system](overview/schematic.svg) | Connection map and all five detailed circuit sheets |
| [KiCad hierarchy](overview/hierarchy.svg) | Module navigation |
| [Power + PIC32](power_pic32/schematic.svg) | Two cores, separate ICSP, crossed UART2, shared rails; PIC2 LCD pins 14 / 16 / 18 / 23 / 24 |
| [Displays](displays/schematic.svg) | E-ink, two status strips, U2 buffer (status, servos, both lamp gates), ST7789 LCD heat screen |
| [Inputs](inputs/schematic.svg) | MCP switches, Start / Finish, pan-flip switch, joystick, ultrasonic, Finish and Start 12 V lamp drivers |
| [Actuators](actuators/schematic.svg) | S51 spoon servo on its own 5 V supply; MG995 treat gate on the 5 V load rail |
| [Audio](audio/schematic.svg) | PIC2 PWM, provisional filter, PAM8302 and 32 Ω / 2 W speaker |

[ERC](system/erc.json): **0 violations**. [Connection checks](system/connections.json): **196 passed**.

Still provisional: lamp series resistors R29 / R38 (the buttons' internal limiters are unconfirmed), audio filter values, the ultrasonic sensor model and measured power budgets. Complete-system PCB validation was not done.

[Regenerate checks / previews](../tools/README.md) · [Pin map](../docs/pin_map.md). Identical global labels connect sheets; identical local labels connect within a sheet.

## All-wire schematic

The all-wire drawing is a real single-sheet KiCad schematic, `connected_schematic.kicad_sch`, and KiCad plots the SVG and PDF from it. Every symbol is the native library symbol from its module sheet. Every net is drawn as wire, so it needs no power symbols or connecting labels. Net labels only name the wire they sit on.

- Dots are junctions. Wires that cross without a dot are not connected. X marks an intentionally unconnected pin.
- A1 / A5 / A6 / A7 and the other module ports keep their printed logical names, not assumed header pin numbers.
- The PDF opens fit-to-page and zooms well. The SVG is drawn at full size (1215 × 1330 mm).

The [audit](overview/connected_schematic.audit.json) is a KiCad check, not a drawing heuristic. KiCad exports a netlist from the flattened sheet, and every net (75 connected, 32 single-pin) must match the hierarchical netlist pin for pin before anything is published. This checks drawing consistency; it does not claim the complete hardware system was tested.
