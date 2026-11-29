# Hardware

[Open KiCad project](panic_at_the_pan_interfaces.kicad_pro). Double-click a module box in the overview, or use the Hierarchy Navigator.

[All-wire schematic](review/overview/connected_schematic.pdf): all five sheets flattened onto one KiCad page with every net drawn as wire ([SVG](review/overview/connected_schematic.svg), [KiCad file](review/overview/connected_schematic.kicad_sch)). The PDF opens fit-to-page and zooms best.

[Complete system schematic](review/overview/schematic.svg): one zoomable drawing with all five circuits and their system connections.

| Module | Schematic | Notes |
|---|---|---|
| Power + PIC32 | [Open](sheets/power_pic32.kicad_sch) | [Read](docs/power_pic32.md) |
| Displays | [Open](sheets/displays.kicad_sch) | [Read](docs/displays.md) |
| Inputs | [Open](sheets/inputs.kicad_sch) | [Read](docs/inputs.md) |
| Actuators | [Open](sheets/actuators.kicad_sch) | [Read](docs/actuators.md) |
| Audio | [Open](sheets/audio.kicad_sch) | [Read](docs/audio.md) |

- `sheets/`: module schematics.
- `symbols/`: component symbol libraries; registered in `sym-lib-table`.
- `docs/`: module explanations and integration decisions.
- `review/`: previews and check results, grouped by module.
- `tools/`: connection checks and export tool.

The project and overview stay here as the main entry points. Local `.kicad_prl` settings are Git-ignored.

**As built (November 26):** two PIC32s; E-ink pan and 16×32 score/timer on PIC1; MCP23S17 buttons and lamps, ultrasonic, ST7789 LCD heat screen and audio on PIC2; S51 spoon and MG995 treat servos through U2. [Controller distribution](docs/electrical_distribution.md) · [Pin map](docs/pin_map.md). Parts and current budgets still need bench validation.

**November 26:** schematics follow the final firmware (GameButtonsPIC1 / GameButtonsPIC2): the 24-LED heat bar is replaced by the PIC2 LCD, the flip switch is fitted, the Start lamp has its own driver, both lamps run from 12 V and the spoon servo has its own 5 V supply.

[Previews / review](review/README.md) · [Integration decisions](docs/design_notes.md) · [Run checks](tools/README.md) · [Purchase list](../purchase_list.md)
