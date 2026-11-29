# Actuators

[Schematic](../sheets/actuators.kicad_sch) · [Preview](../review/actuators/schematic.svg)

| Actuator | Hardware | Control | Power |
|---|---|---|---|
| Spoon at pan handle | Smraza S51 positional servo (M20) | PIC1 pin12 / RA4 / OC4 → U2 input17 → output3 | Its own 5 V supply (J41) |
| Treat gate | MG995 positional servo (M21) | PIC1 pin14 / RB5 / OC2 → U2 input2 → output18 | 5 V load rail |

Both servos run at 50 Hz from one shared Timer2 (`firmware/drivers/src/Servo50Hz.c`), each with its own pulse width. U2 (74ACT244, on the Display sheet) is a **signal buffer** only; each servo has its own motor driver and takes motor power straight from its supply. All grounds are common.

## Servo wiring

| Servo wire | S51 spoon | MG995 treat |
|---|---|---|
| Orange / signal | U2 output3 (`SPOON_PWM_5V`) | U2 output18 (`TREAT_PWM_5V`) |
| Red / power | J41 separate 5 V supply (`+5V_SPOON`) | 5 V load rail |
| Brown / ground | Common GND | Common GND |

U2 inputs have their own 10 kΩ pull-downs: R40 on input17 (spoon) and R41 on input2 (treat), so both signals stay LOW while PIC1 resets. C40 and C42 (470 µF / 10 V) are local bulk capacitors next to each servo.

**Why the spoon has its own supply:** on the shared 5 V rail, servo current dips caused brown-out resets (the spoon jerked and the LED strips showed garbage at random times). A separate 5 V supply for the S51, with its ground tied to common GND, fixed it. PIC1 prints the reset cause at boot (`[BOOT] … BROWN-OUT`) if it ever happens again.

## Spoon (S51)

- Pulses **1250 / 1500 / 1750 µs** (`STIR_PULSE_MIN_US` / `CENTER` / `MAX` in `Stirrer.h`), about ±22.5°. The spoon follows the joystick's X axis; home is 1500 µs.
- Pulse width commands a position; it is not a measured angle. Recalibrate if the linkage changes.
- The old DRV8825, stepper and HOME switch are removed. PIC1 pins 11/18/23 connect to the [E-ink](pan_eink_bench.md).

## Treat gate (MG995)

- Closed **1000 µs**, release **2000 µs** (`TREAT_CLOSED_US` / `TREAT_RELEASE_US` in `Treat.h`). Calibrate with the PIC1 debug keys `o` / `c` / `+` / `-`, then write the values into `Treat.h`.
- At power-up the gate moves to closed. A finished game with a score of **50 or more** (`TREAT_MIN_SCORE`) opens it.
- The gate closes by itself **20 s** after opening (`TREAT_OPEN_MS`), or sooner when Start is pressed.
- Pulses stop **2.5 s** after closing (`TREAT_DRIVE_MS`), so the MG995 doesn't hunt at "closed" and flicker the displays.
- One pouch per cycle depends on the gate and magazine mechanics; a timed servo opening alone cannot guarantee it.

Reference: [MG995 specification sheet](https://www.openimpulse.com/blog/wp-content/uploads/wpsc/downloadables/tower_pro_mg995_servo_motor_datasheet.pdf) lists 4.8–7.2 V and about 120° travel. Never apply 12 V to either servo.

Neither servo may be powered from the ~100 mA breadboard regulator. Do not parallel power-supply outputs. Servo symbols use logical signal/power labels, not connector-position numbers.
