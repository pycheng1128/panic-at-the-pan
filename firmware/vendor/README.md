# Course libraries

| Folder | Purpose | Build status |
|---|---|---|
| `es_framework/` | Events, services and software timers | Used by the game scaffold |
| `pic32_adc/` | ADC auto-scan and multi-channel reads | Stored for integration; not linked |
| `pic32_pwm/` | Output Compare PWM and pulse-width control | Stored for integration; not linked |
| `adafruit_epd/` | Pinned upstream provenance and license for the app-owned e-ink C port | Used by EInkBench; no Arduino runtime |

The team supplied the ADC/PWM sources and PDF guides on November 11, 2026.
Their contents are unchanged; [provenance](../docs/reuse.md) records their hashes.

- ADC library uses ADC1, which the working `JoystickADC` driver already owns.
- `PWMSetup_BasicConfig()` configures **both Timer2 and Timer3** and the requested OC channels. Reconcile resource ownership before calling it alongside servo, ultrasonic or audio drivers.
- The PWM library assumes a 20 MHz PBCLK and limits its frequency API to 25 kHz. It cannot directly provide the proposed ≥62.5 kHz audio carrier.
- Timer/score state machines use the ES framework's software timers; they do not need either new library.

Keep the embedded example/test harnesses disabled when integrating a library.
