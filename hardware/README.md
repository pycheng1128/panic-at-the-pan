# Hardware

[Open KiCad project](panic_at_the_pan_interfaces.kicad_pro) · [Purchase list](../purchase_list.md)

## Schematic pages

1. **Overview:** functional blocks; port numbers are not physical pins.
2. **01 Power + PIC32 core:** numbered MCU pins, supply capacitors, reset pull-up, ICSP, UART and proposed power distribution.

Open **01 Power + PIC32 core** in KiCad's **Hierarchy Navigator**, or double-click its sheet box on the overview.

[Overview preview](review/panic_at_the_pan_interfaces.svg) · [Core preview](review/power_pic32.svg) · [Core notes](power_pic32.md)

## Next

Local reference PDFs live in [datasheet/](../datasheet/) (Git-ignored). The loose PIC32 core works with SNAP (user-reported). Next, confirm the lab supply/adapter ratings and budget display/motor current.

**The project schematic is a draft:** peripheral pins, connectors and power capacity remain unfinished. The existing PIC core has been programmed successfully; the complete project has not been bench-tested.

[Detailed design reference](design_notes.md) · [Checks](review/README.md)

Edit in KiCad. The old P0 generator is disabled while detailed sheets exist.
