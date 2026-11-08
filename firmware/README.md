# Panic at the Pan firmware

This is a **buildable scaffold**, not playable game firmware. It registers the six
services and reserves their events/timers in the actual ME218 Events and Services
framework. Only service initialization is implemented. No sensor acquisition,
game transitions, scoring, keyboard simulation, or project actuation is active.
Driver placeholders return `DRIVER_NOT_CONFIGURED`; an unsupported event sent to
a service returns `ES_ERROR` and stops the framework with `FailedRun`.

## Layout

```text
firmware/
  app/                 startup and event checkers
  config/              framework registration, board status, game constants
  services/            six state-machine interfaces and source skeletons
  drivers/
    include/           hardware-independent device contracts
    src/               explicitly unconfigured implementations
    reused/            untouched SPI, MAX7219, and font code from Lab 3
  vendor/es_framework/ untouched course framework, with one config shim
  docs/                architecture, integration decisions, copy provenance
  tools/               provenance verification
  Makefile             standalone XC32 build
  sources.mk           explicit compilation list
  build/               generated ELF, HEX, map, objects (ignored)
```

## Build

Use GNU Make, Python 3, MPLAB XC32, and a Microchip PIC32MX Device Family Pack.
The target is `32MX170F256B`.

```sh
make -C firmware check
```

Run that command from the project root. The Makefile finds `xc32-gcc` and
`xc32-bin2hex` on `PATH` and defaults to the last sorted PIC32MX DFP directory
under `~/.mchp_packs/Microchip/PIC32MX_DFP/`. If several pack versions exist,
select one explicitly; the automatic sorting is not semantic version ordering.

```sh
make -C firmware check \
  XC32_CC=/path/to/xc32/bin/xc32-gcc \
  XC32_BIN2HEX=/path/to/xc32/bin/xc32-bin2hex \
  DFP_ROOT=/path/to/Microchip/PIC32MX_DFP/version
```

The DFP folder must contain `xc32/`. The source list and include paths are
project-relative; no teammate's absolute paths or generated MPLAB workspace
files are copied. Compiler executables should be on a path without spaces.
Changing compiler/DFP/build flags requires `make -C firmware clean` first.

Outputs are `firmware/build/panic_scaffold.elf` and `.hex`. This build does **not**
flash a PIC32. The image is a structural integration check, not a hardware test.
The course startup configures UART1 and the core timer even though project I/O
remains unassigned. See the inherited pin reservations in `config/BoardConfig.h`.

`HEAP_SIZE=1024` and `STACK_SIZE=2048` are initial linker reservations, not measured
runtime requirements. There is no application dynamic allocation. The inherited
runtime/libc needs a nonzero heap reservation to link. Reassess memory after the
game is implemented, using the generated map and on-target measurements.

## Reuse and known limitations

The copies in `drivers/reused/` are compiled to expose compatibility problems,
but the application does not call them. They are not yet approved for game use:

- The lab MAX7219 driver has a single global 32x8 buffer and assumes one SPI1
  display chain. Several physical panels need a display/bus ownership design.
- `DM_Display.c` calls `SPIOperate_SPI1_Send16Wait()`, which waits in a loop.
  Adapt the active display transport to completion events before connecting it
  to game services; preserve these originals as references.
- The SPI lab file contains unimplemented functions that were outside the lab's
  exercised SPI1 16-bit transmit path. Some have missing returns. A successful
  scaffold build does not validate those APIs.
- `FontStuff.c` contains a compiler warning about `&` and comparison precedence.
  Review the character bounds before using the font in production.

Compiler warnings from preserved lab/framework files remain visible. New
scaffold source should compile without warnings. Do not globally suppress these
warnings or describe the inherited code as completely validated.

Read [architecture](docs/architecture.md), [pending decisions](docs/pending_decisions.md),
and [reuse provenance](docs/reuse.md) before implementing behavior.
