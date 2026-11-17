# Actuators

[Schematic](../sheets/actuators.kicad_sch) · [Preview](../review/actuators/schematic.svg)

| Actuator | Status | Control |
|---|---|---|
| Spoon at pan handle | ✅ Owned Smraza S51 positional servo; original X-only bench moved it | PIC1 pin12 / RA4 / OC4 → 74ACT244 U2 input17 → output3 |
| Treat dispenser | Model and pouch gate still TBD | PIC1 pin14 / RB5 / OC2 → proposed U21 buffer |

## S51 wiring

| Servo wire | Connect to |
|---|---|
| Orange / signal | U2 output3 (`SPOON_PWM_5V`) |
| Red / power | External 5 V load rail |
| Brown / ground | Common GND shared with PIC1, buffer and supply |

U2 (74ACT244) and proposed U21 (SN74AHCT1G125) are **signal buffers**, not motor power drivers. The S51 contains its own motor driver; its red wire takes motor power directly from the 5 V load supply.

U2 is drawn on the Display sheet. Input17 connects to PIC1 pin12 with **R40 = 10 kΩ to GND**; it is no longer directly grounded. Keep U2 VCC20 at 5 V, GND10 and enables1/19 at GND, with C5 = 100 nF across its supply. C40 = 470 µF / 10 V near the servo is provisional bulk bypassing.

- **PWM:** 50 Hz / 20 ms frame using Timer2 + OC4. Initial bench pulses: **1250 / 1500 / 1750 µs**.
- **Travel:** intended maximum total sweep about 90°. Calibrate the mounted servo; pulse width is not measured angle.
- **Control:** [X-only checkpoint](../../firmware/bench/joystick_servo_2/README.md) and [CW/CCW bench](../../firmware/bench/joystick_servo/README.md) use the same wiring. New angular control still needs hardware confirmation.
- The old DRV8825, stepper and HOME switch are removed. Pins11/18/23 now connect to the tested [E-ink interface](pan_eink_bench.md) in the native display sheet.

## Treat and remaining checks

Treat servo model, closed/open pulses, torque and stall current remain TODO. U21 is a proposed SN74AHCT1G125 with an adapter; C42 is provisional. If the selected servo accepts 50 Hz, OC2 can share Timer2 with the spoon, with separate pulse widths. Coordinate initialization and stopping: the current spoon bench owns/stops Timer2 and cannot yet share it safely with another servo output.

Both servos draw power from the shared **5 V / 3 A** load supply, not the ~100 mA breadboard regulator. Confirm total load, startup/stall current and mechanical clearance. Do not parallel power-supply outputs. Servo symbols use logical signal/power labels, not connector-position numbers.
