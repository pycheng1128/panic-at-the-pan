# Firmware

**The final game is GameButtonsPIC1 + GameButtonsPIC2**, in [bench/game_buttons](bench/game_buttons/README.md):

- **PIC1** runs GameSM, IngredientSM, CookSM and ScoreSM, plus the LED strips, E-ink pan, joystick/spoon and treat.
- **PIC2** runs the MCP inputs and lamps, the ultrasonic sensor, the LCD heat screen and the speaker.

Rules: [final_game_spec.md](../final_game_spec.md). State machines: [panic_at_the_pan_fsm.md](../panic_at_the_pan_fsm.md). Flash with the MPLAB projects GameButtonsPIC2 and GameButtonsPIC1 (see the [root README](../README.md)).

```sh
make -C firmware          # both hex files: build/game_buttons/game_buttons_pic{1,2}.hex
make -C firmware test     # every host test suite
make -C firmware check    # both of the above + lab-code hash check
```

## Where the code lives

Only files the two images compile (and their tests) are kept. Some still sit in the bench folder where they were first written.

| Folder | What it holds |
|---|---|
| [bench/game_buttons](bench/game_buttons/) | Both `main`s, PIC1 glue (`GameButtons`), joystick `Stirrer`, `Treat`, E-ink port, button sensor |
| [services](services/) | GameSM, IngredientSM, CookSM, ScoreSM |
| [config](config/) | `ES_Configure.h` (service/timer registration), `GameConfig.h` (dishes, timing) |
| [link](link/README.md) | PIC1↔PIC2 UART2 protocol (`PeerLink`, `PeerUart`) |
| [pic1](pic1/) | `EInkAsync` (nonblocking E-ink refresh) |
| [pic2](pic2/) | MCP inputs, range sensor, LCD `HeatView`, `HeatAudio` |
| [drivers](drivers/) | E-ink, LED strips, status SPI, joystick ADC, 50 Hz servo |
| bench/game_sm | `BenchIO` (GameSM ↔ hardware port) |
| bench/ingredient_eink, bench/eink | E-ink pan canvas and ingredient sprites |
| bench/joystick_servo_2 | Spoon servo `Follower` |
| bench/lcd_pic2 | LCD soft SPI and the teammate ST7789 driver |
| bench/score_timer | `ClockConfig.c` (PIC2 clock) |
| [tests](tests/) | Host tests, one folder per suite |
| [vendor](vendor/README.md) | Course ES framework |

The old six-service full-game image, the earlier checkpoint benches (GameSMBench, ScoreTimerBench, JoystickServoBench 1/2, EInkBench, IngredientEInk, HeatPIC2Bench, LCDPIC2Bench) and the teammate `PIC32-LCD` / `PIC32-Current-Code` folders were removed on November 26. Check out tag `final` to see them. [Validation history](docs/validation.md) · [reuse provenance](docs/reuse.md).
