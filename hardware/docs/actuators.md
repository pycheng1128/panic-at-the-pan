# Actuators — proposed

[Schematic](../sheets/actuators.kicad_sch) · [Preview](../review/actuators/schematic.svg)

| Part | Draft choice | Still needed |
|---|---|---|
| Spatula | Bipolar stepper + DRV8825 carrier + home switch | Motor torque, size, current and mounting |
| Treat release | 5 V positional servo + pouch gate | Servo model, travel, stall current and gate test |

The spatula homes at startup, then tracks angle by counting steps. Centering the joystick returns to that reference. Missed steps require homing again; this is not continuous position feedback. A normal continuous-rotation servo cannot provide this behavior alone.

- **12 V:** U20 candidate Pololu 2133; C40 = 100 µF electrolytic nearby. Set winding-current limit before use. Full-step mode shown; no motor hot-plugging. [Carrier documentation](https://www.pololu.com/product/2133)
- **Control:** `SPATULA_STEP`, `SPATULA_DIR`, `SPATULA_WAKE`, `SPATULA_HOME`. WAKE defaults low. After waking, wait ≥1.7 ms; STEP high/low ≥1.9 µs. [DRV8825 timing](https://www.ti.com/lit/ds/symlink/drv8825.pdf)
- **Treat:** `TREAT_PWM` passes through a proposed 5 V [SN74AHCT1G125](https://www.ti.com/product/SN74AHCT1G125). This small surface-mount part needs an adapter. Servo current comes directly from load distribution. C42 is a provisional bulk value.

**Pin allocation remains blocked:** inputs11 + displays3 + actuators5 + audio1 = **20 signals**, versus17 available with UART/ICSP reserved. Resolve architecture before wiring; optional flip adds another signal.

Motor/servo choices are proposals. Confirm current, protection, cable ratings and shared supply capacity. Assembly ports are logical labels, not header pin numbers. No flame actuator.
