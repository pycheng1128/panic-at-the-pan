# Adafruit EPD reference

The app-owned [EInkDisplay.c](../../drivers/src/EInkDisplay.c) ports normal 2.9-inch tri-color initialization, RAM layout, plane polarity and power-down sequences to XC32 C. It does not compile the Arduino library or require Arduino, Adafruit_GFX, Adafruit_BusIO, SRAM or SD support.

- Upstream: [Adafruit_EPD](https://github.com/adafruit/Adafruit_EPD).
- Pinned revision: `10d269c7134efcaad56ce6d5f52b5b9a6487577b`.
- License: upstream [MIT notice](LICENSE.txt), preserved verbatim.
- Profiles: `ThinkInk_290_Tricolor_Z10.h` (IL0373), `Z13.h` (UC8151D), `Z94.h` (SSD1680), corresponding `src/drivers/Adafruit_*.cpp/.h`, and `src/Adafruit_EPD.cpp` for frame layout.
- Pin and product documentation: [Adafruit guide](https://learn.adafruit.com/adafruit-2-9-eink-display-breakouts-and-featherwings/arduino-usage).

Local additions are bounded SPI/BUSY waits, manual controller selection, a latched fault, a required refresh BUSY cycle and a 180-second cooldown after completion. No automatic profile probing, OTP programming or partial refresh is implemented. The default path uses the panel's factory waveform. One exception: `EInkAsync_InitFastMono` (used only by the GameButtons bench) loads the register LUT and init values from `src/panels/ThinkInk_290_Grayscale4_T5.h` verbatim, at the same pinned revision, for a fast black/white full refresh. Sequence tests validate the port in software; the physical panel remains untested and its controller is unidentified.
