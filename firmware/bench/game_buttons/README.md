# Physical Start / Finish GameSM bench

This is a matched pair: **GameButtonsPIC1** and **GameButtonsPIC2** in MPLAB.
Program both images for this test. They replace the running GameSMBench image
on PIC1 and IngredientEInkPIC2 (or another test image) on PIC2. The original
projects and source checkpoints remain available. IngredientEInk uses a
different UART protocol and cannot be mixed with this pair.

PIC1 reuses GameSMBench's `BenchIO.c`, GameSM, IngredientSM, ScoreSM and the
tested eight-MAX7219 score/timer display configuration. Physical mode is
selected by `GAME_BUTTONS_BENCH`; the original keyboard project keeps its
behavior. GameSM remains the only owner of the 30-second Finish threshold,
60-second game duration, 20-second idle timeout and result/reset rules.

PIC2 reuses `Inputs.c`, `McpInputs.c` and the integrated CRC-framed `PeerLink`
transport. Start is GPA7; Finish is GPA5; ingredient switches remain GPA0–4.
GPA6 stays reserved. GPB0 follows PIC1's Finish-lamp command. Start's indicator
has no software control and may use a separately validated constant supply.
The bench does not run e-ink, servo, ultrasonic, audio, or heat-display logic.
PIC2 holds its existing audio and ultrasonic trigger outputs LOW.

## Connections used

All numbers below are physical DIP pins, not port-bit numbers. No existing
pin assignments change.

| Connection | Pins |
| --- | --- |
| UART2 between PICs | PIC1 TX21 → PIC2 RX17; PIC2 TX21 → PIC1 RX17; common GND |
| PIC1 debug UART1 | TX16, RX15; 115200 baud, 8N1 |
| PIC2 debug UART1 | TX11, optional RX15; 115200 baud, 8N1 |
| MCP Start | GPA7 / MCP pin 28; external 10 kΩ to 3.3 V, NO switch to GND |
| MCP Finish | GPA5 / MCP pin 26; external 10 kΩ to 3.3 V, NO switch to GND |
| Finish output | GPB0 / MCP pin 1, active HIGH logic command |
| MCP SPI from PIC2 | SS2 → MCP11; MOSI3 → MCP13; MISO22 ← MCP14; SCK25 → MCP12 |

The lamp's electrical chain is reviewed separately: GPB0 → U2 input8/output12
→ R27 1 kΩ → 2N7000 gate, with input/gate pulldowns. This software does not
establish the button LED's voltage/current, choose R29, or verify the actual
MOSFET manufacturer's pin order. Confirm those before powering that load.
You can test GPB0 as a logic signal before attaching the indicator.

## Run

PIC1 prints immediate `[BOOT]` markers for UART, game IO, and framework startup.
If startup stops, retain the last marker or `[EXCEPTION]` Cause/EPC line; these
diagnostics bypass the buffered terminal. No output still requires checking
the target image, power/reset, and USB-UART RX connection to PIC1 pin16.

1. Load **GameButtonsPIC1** into PIC1 and **GameButtonsPIC2** into PIC2. Reset
   both, open the debug serial port(s), and wait for `Link: READY` on PIC1.
   Brief `WAIT` / `READY` transitions at round boundaries are normal.
2. Release Start and Finish, then press Start. Welcome scroll changes to
   `YOUR DISH TODAY: chicken fried rice`. The Finish output stays LOW.
3. The full 60-second countdown starts after the dish scroll finishes.
   Keep activity alive: type `a` into PIC1 approximately every 10 seconds,
   or use ingredient switches. PIC1 keys `1`–`5` also work; each new ingredient
   earns the existing bench's +10 points. Duplicate ingredient presses still
   count as activity. No input for 20 seconds produces the existing timeout.
4. At 30 seconds of cooking (timer about 30), Finish becomes enabled and GPB0
   goes HIGH. Press and release Finish to end the game. GPB0 goes LOW and the
   existing result period runs, then Welcome returns. Treat remains a log only.
5. To check early presses, press Finish before the threshold and hold it
   through 30 seconds. The lamp turns on but the game continues. Release it
   for at least 20 ms and press again to finish. A button held at boot or
   across a new session cannot trigger without a stable release first.

Both PICs print UART2 counters every ten seconds and on `s` / `?`:
`tx` counts bytes handed to the UART, `rx` counts received bytes, and
`frames` counts valid protocol frames. `overrun`, `errors`, `txfull` and
`bad` count receive overflow, framing/parity errors, full transmit queues
and invalid complete frames. Increasing `tx` does not verify the physical
TX signal; `rx=0` means that endpoint has received no counted bytes.
These diagnostics do not change the wire protocol.

PIC1 `s` / `?` prints state, link and lamp command. PIC2 `s` / `?` prints MCP
health, raw inputs, edge mask, link, lamp command and fault count. PIC2 also
logs changes and a ten-second status heartbeat. Raw idle is normally `0xFF`;
Start alone reads `0x7F`, Finish alone `0xDF`, and both `0x5F` when all other
inputs are HIGH. PIC1 keyboard `b` and `f` are deliberately disabled in this
physical bench; use the preserved GameSMBench for keyboard Start/Finish.

The 20 ms debounce timestamps the beginning of the stable press. The link
uses conservative clock mapping, so a press extremely close to the threshold
may be rejected; release and press again after the lamp is visibly on.
Heartbeat/control propagation adds a short delay to the physical lamp.

Loss of the link during intro/cooking faults PIC1; reset both to retry.
PIC2 suppresses the lamp when unsynchronized and after the 600 ms heartbeat
timeout. MCP health failure requests a best-effort LOW and stops link health
responses. A disconnected or failed SPI/MCP can retain its output latch;
software cannot guarantee lamp-off in that hardware failure. Status indicates
the command, not optical confirmation of the LED.

## Build and checks

From the repository root, with XC32 6.00 and PIC32MX_DFP 1.7.380 installed:

```sh
make -C firmware/bench/game_buttons all
make -C firmware/bench/game_buttons DEBUG=1 all
make -C firmware/bench/game_buttons test
make -C firmware/bench/game_sm test
make -C firmware/pic2 test SANITIZE=-fsanitize=address,undefined
```

Production files: `firmware/build/game_buttons/game_buttons_pic1.hex` and
`game_buttons_pic2.hex`. Debug ELF/HEX files are under
`firmware/build/game_buttons_debug/`. MPLAB projects live in `.vscode/`;
their `cmake/GameButtonsPIC*/default*/user.cmake` files preserve the SNAP
reservation fix ending at `0x1fc00bef`, before DEVCFG3.

Host integration uses the real GameSM, IngredientSM, ScoreSM, BenchIO,
GameButtons, ButtonSensor, debounce and both PeerLink endpoints. It checks
held-at-boot suppression, bounce, intro gating, physical-only Start/Finish,
ingredient scoring, the 30-second lamp boundary, early hold/repress behavior,
idle timeout, natural 60-second completion and lamp-off on link failure.
The original keyboard bench and link/input unit suites remain separate
regression checks. Host checks and successful builds are not hardware tests;
no flashing is performed by these commands.
