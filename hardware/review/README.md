# Schematic review

**Passed as a draft — November 8, 2026.** Two design agents created the new modules; an independent reviewer checked all six pages.

| Preview | Scope |
|---|---|
| [Overview](overview/schematic.svg) | Five-module hierarchy |
| [Power + PIC32](power_pic32/schematic.svg) | Working core and shared rails |
| [Displays](displays/schematic.svg) | Pan, score, timer, heat |
| [Inputs](inputs/schematic.svg) | Controls, ultrasonic, optional flip |
| [Actuators](actuators/schematic.svg) | Proposed stepper/home and treat servo |
| [Audio](audio/schematic.svg) | Proposed PWM filter and amplifier |

[ERC](system/erc.json): **0 violations**. [Connection checks](system/connections.json): **89 passed**. Reviewer checked symbol pins, net separation and rendered layouts.

**Before building:** resolve 20 GPIO versus 17 available, verify the shared 5 V / 3 A budget, and choose actual components/connectors. No peripheral bench tests or PCB validation performed.

[Regenerate checks/previews](../tools/README.md). Netlists stay local and Git-ignored.
