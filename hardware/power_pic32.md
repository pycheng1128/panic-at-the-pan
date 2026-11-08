# Power + PIC32 — P2

[Schematic](power_pic32.kicad_sch) · [Preview](review/power_pic32.svg)

Open through the main project to retain hierarchy and sheet numbering.

## Core connections

| Circuit | Connection |
|---|---|
| Supply | 3.3 V to U1 pins 13 / 28; GND to 8 / 19 / 27 |
| Decoupling | C1 / C2: 100 nF ceramic, 16 V; close to their supply pins |
| VCAP | Pin 20 to C3: 10 µF ceramic/tantalum, ≥6.3 V, ESR ≤3 Ω, then GND |
| Optional local bulk | C4: 10 µF ceramic, 10 V across 3.3 V / GND; marked **DNP**, additional to the working lab core |
| Reset | R1: 10 kΩ from MCLR pin 1 to 3.3 V |
| ICSP1 | J2: MCLR, target VDD, GND, PGED1 pin 4, PGEC1 pin 5 |
| UART | J3: GND, MCU TX RB7/pin 16, MCU RX RB6/pin 15; 3.3 V signals |

**Existing hardware:** user confirms a loose PIC32 with Lab 2-style supply, capacitor and reset wiring, and reports successful MPLAB SNAP programming. Preserve that working core. This is user-reported operation, not our bench measurement; verify the exact chip marking/package before finalizing the build.

The pin numbering applies to SOIC/SPDIP/SSOP, **not QFN**.

J2 represents the Lab 2 five-signal adapter, not the raw SNAP connector. Match the adapter before wiring; use externally powered target mode. J3 excludes adapter power.

**P2 drawing:** standard power/ground symbols, horizontal C3 directly between VCAP and the pin-19 ground return, and direct MCLR/PGED1/PGEC1 wires now follow the Lab 2 layout. The core connections are unchanged. UART remains a separate project addition.

**Reset/ICSP review:** R1 pulls MCLR/pin 1 to 3.3 V through 10 kΩ. J2 connects MCLR, target VDD, GND, PGED1/RB0/pin 4 and PGEC1/RB1/pin 5. The exported nets match Lab 2; firmware selects `ICS_PGx1`. No extra capacitors or pull-ups are added on PGEC/PGED.

## Power and hierarchy

**Lab supply identified provisionally:** the photo in [Lab 1, p. 3](../../Lab1/ME218Lab1_Description_2627.pdf) shows an **HW-131** breadboard module with 3.3 V / 5 V selectors. The lab gives no current rating. The [HW-131 supplier listing](https://www.szhwmake.com/prod_view.aspx?FId=t3%3A82%3A3&Id=513&TypeId=82) lists output current **below 700 mA**; the user's exact board and adapter are not yet confirmed. Do not treat this as 700 mA available independently on each rail or as verified continuous capacity.

Keep the working PIC32 circuit. Budget the 16 display modules and motor loads before assigning their 5 V source; J4 remains a provided-source placeholder, not approval to run all loads through the breadboard module.

- J1 accepts regulated 3.3 V. J4 accepts one provided 5 V source.
- J5 (logic) and J6 (servos) are separately wired branches of that same 5 V source. Their returns meet at power entry; all grounds share a reference.
- Supply ratings, connector types, wire sizes, protection and servo bulk capacitance remain TBD. No new regulator is selected.
- The core uses global power nets `+3.3V` and `GNDREF`; all child ground connections share `GNDREF`. The overview's conceptual `3V3` / `GND` nets remain separate because their names differ. Signal labels remain local; future circuit sheets need explicit inter-sheet connections.
- The 17 GPIO X marks mean **deferred in this draft**, not permanently unused. Remove them as peripherals are assigned. Existing firmware uses the internal oscillator.

## Sources

**Local datasheet check — November 8, 2026:** DS60001168L in the Git-ignored `../datasheet/` folder confirms the core supply pins and capacitor values above (pp. 4, 27–29).

- **VDD:** 2.3–3.6 V operating range; use the planned 3.3 V, not 5 V (Table 30-4, p. 263).
- **MCU current at 40 MHz:** 20 mA typical, 30 mA table maximum under the specified test conditions (Table 30-5, p. 264). Those use disabled peripherals, unloaded I/O and PBCLK = SYSCLK/8; they are not the complete project's current budget or a measured value for our firmware.
- **Still missing:** confirmation of the actual HW-131 board, its adapter and usable current capacity, plus exact PIC32 marking/package. The chip datasheet cannot establish these.

Core topology and MCU symbol: [Lab 2 schematic](../../Lab2/ME218a_Prelab2/ME218a_Prelab2.kicad_sch). UART reservation: reused `terminal.c`.

Checked against [Microchip DS60001168L, Table 3 and section 2](https://www.microchip.com/content/dam/mchp/documents/MCU32/ProductDocuments/DataSheets/PIC32MX1XX2XX283644-PIN_Datasheet_DS60001168L.pdf). The local MCU symbol corrects inherited ICSP2 annotations: pin 18 is RB9; pin 21 is PGED2/RB10; pin 22 is PGEC2/RB11. Pin positions/numbers are unchanged. Passives and connectors are copied from installed KiCad 9 libraries into `Core.kicad_sym` for portability.
