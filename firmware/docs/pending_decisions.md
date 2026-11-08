# Decisions before active firmware

## Hardware

- Confirm the 5 V supply's current rating, actuator loads, and power distribution.
- Finalize schematic pin numbers and PPS mappings, reserving UART/programming pins.
- Determine the number/layout of MAX7219 boards, shared SPI topology, and display
  frame ownership. The copied lab driver supports one 32x8 chain only.
- Select ultrasonic, joystick, switches, audio amplifier/speaker, and actuators.
- Calibrate spoon stop/CW/CCW pulse widths and direction mapping. The user selected
  direction control only; do not implement joystick-to-position mirroring.
- Determine flame travel/endpoints and pouch dispenser motion/servo count.
- Record switch active levels and whether both toggle edges or press-only edges
  count for the chosen physical switches.

## Gameplay and calibration

- Dish, recipe mask, ingredient identities, pictorial instructions.
- Positive heat targets and optimal stir durations; all point weights and negative
  score policy. `GameTuning.configured` remains false.
- Hand-distance mapping and out-of-range behavior, joystick deadband/debounce,
  stir detection, and animation frame period.
- Burn hysteresis: the brief lists 1.4x, while the FSM only suggests it.
- New ingredient while overheating: the FSM retains the current state/timer;
  confirm whether carrying the previous ingredient's burn time is intended.
- Activity while a hand remains present or the joystick remains held: decide the
  repeated activity cadence so an engaged player does not time out accidentally.
- First ingredient while the joystick is already displaced: initial state sampling
  must not lose a stir-start edge that occurred before the game.

## Integration

- Define bounded event payloads, especially `STIR_RESULT` and fixed-point heat.
- Implement FSM transitions with timer cancellation, pending-event handling, and
  event fan-out failure policy. Preserve final stir scoring after `GAME_END`.
- Replace the blocking lab display transfer in the active driver with progress
  driven by hardware completion/events. Review inherited SPI stubs/font bounds.
- Add keyboard test mode and transition tracing, then bring up one hardware
  device at a time. The scaffold build is not checkpoint-2 functionality.
- Reconcile the original story/FSM text with approved mechanism changes before
  implementing outputs. Original project documents were left intact.
