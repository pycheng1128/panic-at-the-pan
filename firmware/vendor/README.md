# Course libraries

| Folder | Purpose | Build status |
|---|---|---|
| `es_framework/` | Events, services and software timers | Used by GameButtonsPIC1 |
| `adafruit_epd/` | Pinned upstream provenance and license for the app-owned e-ink C port | Used by the `EInkDisplay` driver; no Arduino runtime |

The team-supplied ADC and PWM libraries were never linked and were removed in the November 26 cleanup (see tag `final`).

Keep the embedded example/test harnesses disabled when integrating a library.
