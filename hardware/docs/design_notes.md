# Integration decisions

The five module pages replace the old functional-block overview. Edit native KiCad schematics; module assembly ports are logical names, not physical header numbers.

## Confirmed behavior

- Joystick angle controls the spatula; centering returns it home.
- Pan display: four four-module strips, 16 MAX7219 modules total.
- Score, timer and heat share the Display sheet; auxiliary sizes remain TBD.
- Heat uses an LED bar. The flame mechanism is removed.
- Treat dispenser releases one sealed pouch.
- Pan-flip sensing/animation/bonus remain optional.

## Decisions before wiring

| Item | Current draft / next decision |
|---|---|
| GPIO budget | Inputs 11 + displays 3 + actuators 5 + audio 1 = **20**; only **17** available with UART/ICSP reserved. Optional flip adds 1. Choose an actuator/interface strategy or I/O expansion before allocating pins. |
| Spatula | Proposed stepper + home switch; choose motor torque, travel, mounting and driver. Homing plus step counting is not continuous position feedback. |
| Supplies | Course 12 V / 5 A and 5 V / 3 A. Inspect actual supply; measure shared loads. Breadboard regulator allowance ~100 mA. |
| Display chain | Verify board headers, RSET/current and auxiliary counts; reused four-module driver needs later expansion. |
| Interface buffers | U10/U21 are proposed single-gate parts requiring adapters; spare channels of the owned 74ACT244 could replace them after signal routing is settled. |
| Other parts | Confirm ultrasonic model, Finish lamp, treat servo and audio board/speaker. |
| Wiring | Choose connectors, protection, wire sizes and flexible pan cable routing. |

Global rails connect the sheets. Signal harnesses remain unassigned at the PIC32; its GPIO X marks indicate deferred allocation. No new firmware is implemented.

Each module's notes link its component references. Original course PDFs remain in the repository; downloaded local datasheets are Git-ignored under `/datasheet/`.
