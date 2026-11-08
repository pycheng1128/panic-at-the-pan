# Schematic review — core P2

Checked November 8, 2026 with KiCad 9.0.7. Overview remains P1; core page is P2.

- [Overview](panic_at_the_pan_interfaces.svg) and [Power + PIC32](power_pic32.svg): exported and visually checked.
- [ERC](erc.json): zero violations across both pages.
- Netlist checked for supplies/grounds, VCAP, reset, ICSP and UART connections; unchanged connectivity after the Lab 2-style redraw. C4 is optional/DNP.

**Draft only:** 17 GPIO pins are deliberately unassigned; supply ratings and exact chip marking/package still need confirmation. User reports a working loose-PIC core and SNAP programming; no agent bench testing or PCB validation.

The local netlist is ignored by Git because it contains local paths.

[Hardware](../README.md) · [Core notes](../power_pic32.md) · [Export commands](../design_notes.md#reproducing-checks)
