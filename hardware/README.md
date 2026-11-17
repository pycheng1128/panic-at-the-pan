# Hardware

[Open KiCad project](panic_at_the_pan_interfaces.kicad_pro). Double-click a module box in the overview, or use the Hierarchy Navigator.

[All-wire wiring view](review/overview/connected_schematic.svg): widened continuous wires, labeled IC pins, explicit junctions and crossing bridges.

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

**Current:** two PIC32s; E-ink pan and 16×32 score/timer on separate SPI buses; MCP23S17 retained; planned heat uses 24 discrete LEDs. [Controller distribution](docs/electrical_distribution.md) · [Pin map](docs/pin_map.md). Parts and current budgets still need bench validation.

**November 14:** schematics now reflect the tested PIC1 E-ink, status strips and S51 wiring, plus the PIC2 audio/ultrasonic allocation. [Integration details](docs/pic2_integration_plan.md). Existing PIC1 test pins are preserved; complete-system firmware is pending.

[Previews / review](review/README.md) · [Integration decisions](docs/design_notes.md) · [Run checks](tools/README.md) · [Purchase list](../purchase_list.md)
