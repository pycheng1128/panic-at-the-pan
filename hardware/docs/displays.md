# Displays — D2

[Schematic](../sheets/displays.kicad_sch) · [Preview](../review/displays/schematic.svg)

- **Pan:** four existing four-module strips = 16 MAX7219 modules.
- **Score, timer, heat:** proposed extra MAX7219 banks; counts/layout TBD.
- **Three PIC32 signals:** SCK, DATA, **SS** (MAX7219 calls it LOAD).
- **U2, owned 74ACT244:** 5 V supply; channels 2→18, 4→16, 6→14. Enables/unused inputs grounded; unused outputs open. C5 = 100 nF.
- Chain: pan strips → score → timer → heat. Common SCK/SS; each bank receives separate power wiring.

J10's harness order is proposed. Assembly symbols use logical ports, not physical header numbers. MCU GPIO mapping is pending.

**Power remains unresolved:** `+5V_LOAD` joins the course 5 V / 3 A source across sheets, shared with all other 5 V loads. Sixteen modules alone can exceed 3 A at high LED current. Measure the actual boards at the intended brightness before confirming capacity. Never use the ~100 mA breadboard supply for displays.

The reused firmware handles four modules; expanding the chain is future work. Verify module bypass capacitors and connector labels before wiring.

Sources: [TI 74ACT244](https://www.ti.com/lit/ds/symlink/sn74act244.pdf), [MAX7219](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX7219-MAX7221.pdf).
