# Audio — PIC2

[Schematic](../sheets/audio.kicad_sch) · [Preview](../review/audio/schematic.svg) · [How audio works](../review/audio/audio_flow.html)

`PIC32 AUDIO_PWM → attenuation/filter → PAM8302 board → speaker`

- Team hardware: **PAM8302 amplifier** and a speaker marked **80p g3yb, 32 Ω / 2 W** (reported November 11). Use the shared 5 V load rail. The drawing now shows these parts; confirm the actual board's input circuit and test volume.
- R60/R61 reduce 3.3 V PWM to at most ~0.30 Vpp before loading; C60/R62/C61 filter the carrier. Values are provisional.
- Firmware (`firmware/pic2/HeatAudio.c`, adapted from the teammate code): PIC2 RB15/p26 → OC1; Timer2 = 78.125 kHz PWM, Timer3 = 12.5 kHz samples. PIC1 picks the sound zone (silent / too little / just right / too much) from the heat and sends it in every link heartbeat. PIC2 stays muted until the link is synchronized and mutes again on link loss.
- Confirm that the actual board AC-couples its inputs as the reference board does. A− goes to ground; **neither speaker terminal goes to ground**. SD low mutes the amplifier. [Board connections](https://learn.adafruit.com/adafruit-pam8302-mono-2-5w-class-d-audio-amplifier/pinouts)
- SW30 is a manual hardware mute on SD; firmware mutes by stopping the PWM.

Before finalizing: confirm the board's connections, test volume, PWM residue, clipping and startup pop; include audio peaks in the shared **5 V / 3 A** budget. Begin with the onboard volume trim low, if fitted. This circuit is intended for synthesized game sounds; recorded audio would require sample storage and playback software.

U30/LS30 expose logical assembly ports, not physical connector or bare-chip pin numbers. C62/C63 supplement the board’s bypassing; bulk value remains provisional.

The drawing connects **U4 RB15/p26** to J50 and R60; U1/p10 is unconnected.

**Observed:** the speaker buzzes during Welcome and while the final score shows. The likely cause is LCD drawing noise reaching the amplifier through the shared supply; it was not fixed.

Test startup pop and mute behavior on the actual amplifier; steady PWM duty does not guarantee a quiet power-on transient.
