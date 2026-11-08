# Panic at the Pan

ME218a Fall 2026 · Team 12 · Karl's Kitchen cooking arcade

Players select ingredients, control simulated heat with a hovering hand, and
stir with a joystick. The planned machine uses one PIC32MX170F256B, existing
MAX7219 LED panels, a circular spoon mechanism, a rising flame cutout, and a
dispenser for sealed Gushers pouches.

## Current status

The repository contains design documents, a buildable firmware scaffold, and
preliminary hardware planning. Gameplay, physical pin assignments, calibration,
and actuator drivers are not implemented. Nothing has been flashed or purchased.

## Start here

| Document | Purpose |
|---|---|
| [Game brief](panic_at_the_pan_story.md) | Experience, timing, scoring proposals, and build constraints |
| [State-machine design](panic_at_the_pan_fsm.md) | Six services and intended event behavior |
| [Course specification](ME218a_F26_Project_Spec_V2.pdf) | Authoritative requirements and milestones |
| [Original design review](ME218A%20Design%20Review.pptx) | Earlier concept; sequential phases/gyroscope are not the current baseline |
| [Firmware guide](firmware/README.md) | Code organization, build instructions, reuse limitations |
| [Purchase list](purchase_list.md) | Existing inventory, candidate purchases, and unresolved selections |
| [Hardware plan](hardware/README.md) | Preliminary electrical interfaces and open schematic decisions |
| [KiCad interface draft](hardware/panic_at_the_pan_interfaces.kicad_sch) | Native preliminary interface diagram; not wiring-ready |

The latest agreed mechanisms supersede the original brief's spoon-position and
fire-door assumptions: joystick direction controls circular stirring, and the
flame rises. The firmware pending-decisions document records the remaining
reconciliation work; the original design documents have not been rewritten.

## Build the scaffold

```sh
make -C firmware check
```

Requires Microchip XC32 and the PIC32MX Device Family Pack. This compiles and links
an inactive scaffold and verifies preserved lab-source hashes. It does not run
hardware tests or program a device. See the firmware guide before using the image.
