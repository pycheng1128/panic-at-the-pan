# Schematic review

Updated November 14, 2026. Native KiCad now includes the tested **E-ink pan, 16×32 score/timer and S51 spoon servo**, plus the PIC2 audio/ultrasonic allocation. Existing PIC1 test pins are preserved.

| Preview | Scope |
|---|---|
| [PIC1 / PIC2 / MCP wiring tables](overview/wiring_reference.html) | All physical pins, complete buffer paths, power and peripheral connectors; proposed LCD and 12 V button lamps explicitly marked |
| [All-wire connected schematic](overview/connected_schematic.svg) | One flattened circuit: all 121 components, every connected signal and shared rail drawn continuously |
| [Complete system](overview/schematic.svg) | Connection map and all five detailed circuit sheets |
| [KiCad hierarchy](overview/hierarchy.svg) | Module navigation |
| [Power + PIC32](power_pic32/schematic.svg) | Two cores, separate ICSP, crossed UART2 and shared rails |
| [Displays](displays/schematic.svg) | E-ink, two status strips, planned heat circuit |
| [Inputs](inputs/schematic.svg) | MCP switches, Start/Finish, 5-pin joystick, ultrasonic and optional flip |
| [Actuators](actuators/schematic.svg) | Selected S51; treat actuator TBD |
| [Audio](audio/schematic.svg) | PIC2 PWM, provisional filter, PAM8302 and 32 Ω / 2 W speaker |

[ERC](system/erc.json): **0 violations**. [Connection checks](system/connections.json): **184 passed**. Independent **GPT-6 High** netlist review confirms E-ink pin mapping/power isolation and preservation of PIC2, actuator, audio and status nets. Updated sheet renders were visually checked.

**Heat distinction:** the integration schematic draws the future ninth MAX7219. The tested status bench uses only eight drivers: leave the entire heat assembly disconnected until its hardware and firmware are ready. ERC does not verify the physical bench configuration.

Remaining TODOs: treat actuator, heat parts/integration, Finish lamp/R29, E-ink update policy, sensor/filter verification, UART2/MCP integration and measured power budgets. Separate peripheral tests succeeded; complete-system and PCB validation remain pending.

[Regenerate checks/previews](../tools/README.md) · [Pin map](../docs/pin_map.md). Identical global labels connect sheets; identical local labels connect within a sheet. The complete SVG embeds native circuits as vectors, with its connection map checked against the netlist.

**November 15 all-wire review:** independent GPT-6 High verification passed endpoint coverage, visible wire/bridge connectivity, critical circuit closeups and unchanged native-source hashes.

The [all-wire drawing](overview/connected_schematic.svg) is a separate, zoomable vector
schematic derived from the native symbols and exported electrical netlist. It has
434 terminals and 117 nets: 76 multi-terminal nets, one reserved single-terminal
12 V rail, and 40 explicit no-connect terminals. Junction dots connect; curved
clearance bridges cross without connection. Module boundaries do not interrupt
wires. A1/A5/A6 and other board-port names remain logical names, not assumed header
pin numbers. Hover a wire in a browser to see its net and endpoint list.

The [rendered connectivity audit](overview/connected_schematic.audit.json) checks
all terminals, continuous wire/bridge paths, crossover declarations and native pin
strokes against the exported netlist. This is drawing consistency verification,
not a claim of tested complete-system hardware. The planned ninth heat driver,
heat LEDs and proposed treat circuit are explicitly marked. Regenerating reviews
also regenerates and validates this drawing before publishing any review files.

The wiring view uses four-unit preferred lane spacing and a two-unit minimum for
short constrained corners. The audit verifies that straight parallel overlaps of
at least 12 units have at least four units of separation. PICs, ACT244 buffers,
MCP23S17 and the heat driver have longer pin leads with their actual net names
printed beside the pins; input and buffered output signals stay distinct.
