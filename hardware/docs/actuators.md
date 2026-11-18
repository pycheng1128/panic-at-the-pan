# Actuators

[Schematic](../sheets/actuators.kicad_sch) · [Preview](../review/actuators/schematic.svg)

| Actuator | Status | Control |
|---|---|---|
| Spoon at pan handle | ✅ Owned Smraza S51 positional servo; original X-only bench moved it | PIC1 pin12 / RA4 / OC4 → 74ACT244 U2 input17 → output3 |
| Treat dispenser | Owned MG995; exact variant and gate mechanism need confirmation | PIC1 pin14 / RB5 / OC2; proposed reuse of U2 input2/output18 |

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

**November 16 MG995 proposal — not yet implemented in firmware, native schematics or the wiring HTML.**
Keep PIC1 pin14 / RB5 / OC2. Reuse U2's unused input2/output18 instead of adding the previously proposed U21.
Remove only the direct GND jumper from U2 input2, then connect PIC1 pin14 there.
Add a 10 kΩ pulldown from input2 to GND. U2 output18 goes to the servo signal wire.
Keep U2 enable1 at GND. Verify the actual servo wire labels/colors before connecting.

Power the servo from regulated external 5 V with a common GND. Run its power and return
directly from the distribution point, not through the PIC supply or thin breadboard jumpers.
The shared 5 V / 3 A supply needs a combined peak-load check before both servos, displays
and audio run together. A local 470–1000 µF capacitor rated at least 10 V is a provisional
bulk bypass; it cannot compensate for an undersized supply. Never apply 12 V to this servo.

For a confirmed positional variant, start with 50 Hz control and 1500 µs neutral,
testing without the gate attached. Calibrate closed/open pulses from a narrow range;
do not assume 180° travel or sweep to mechanical stops. Then test a proposed sequence:
IDLE_CLOSED → OPENING → RELEASE_DWELL → CLOSING → IDLE_CLOSED, once per authorized reward.
Use timed states without blocking the game loop. One pouch per cycle depends on the
gate/magazine mechanics; a single timed servo opening cannot guarantee it by itself.

OC2 can share the spoon's 50 Hz Timer2, with independent pulse widths. Refactor Timer2
ownership first: current SpoonServo_Init/Disable reset or stop that timer, which would
also interrupt the treat output. Do not copy that behavior into a second independent driver.
Keep the existing game reward eligibility; mechanics, pulse limits, dwell, startup behavior,
stall current and jam handling remain TODO. Current GameButtons bench only logs treat requests.

Reference: [MG995 specification sheet](https://www.openimpulse.com/blog/wp-content/uploads/wpsc/downloadables/tower_pro_mg995_servo_motor_datasheet.pdf)
lists 4.8–7.2 V and approximately 120° travel for that version. Confirm the owned variant;
the sheet does not establish its stall current or guarantee the complete dispenser's torque margin.

Both servos draw power from the shared **5 V / 3 A** load supply, not the ~100 mA breadboard regulator. Confirm total load, startup/stall current and mechanical clearance. Do not parallel power-supply outputs. Servo symbols use logical signal/power labels, not connector-position numbers.
