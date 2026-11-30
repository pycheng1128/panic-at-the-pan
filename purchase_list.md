# Purchase / inventory list

Confirmed hardware updated November 14, 2026. **✅ = available; ☐ = acquire or confirm.** Lab-stock items do not need buying. The earlier servo/flame estimate is superseded; prices and total remain pending final part selection.

| Item | Purchased? | Quantity | Action |
|---|:---:|---:|---|
| Main PIC32MX170F256B DIP-28 | ✅ | 1 | Reuse working core and SNAP connection. |
| Sensor PIC32MX170F256B DIP-28 | ✅ | 1 | Teammate reports audio and ultrasonic working; retain PIC2. |
| MCP23S17 DIP-28 | ✅ | 1 | Keep; sensor PIC SPI1 reads switches and drives Finish lamp. |
| 74ACT244 | ✅ | 1 | U2 serves status, Finish lamp and S51. E-ink bypasses it. |
| Adafruit 2.9-inch E-ink breakout | ✅ | 1 | Replaces pan MAX7219s; 296×128, 13 pins, IL0373 profile tested. Exact controller unconfirmed. |
| Score/timer MAX7219 displays | ✅ | 2 strips | Two 8×32 strips stacked 16×32; eight drivers total, bench tested. |
| Heat MAX7219 DIP-24 | ☐ | 1 | Drives 24 discrete LEDs; last in score/timer chain. Check lab stock first. |
| Heat LEDs | ☐ | 24 | Three rows of eight; confirm color, forward voltage and rated current. |
| Heat RSET + bypass | ☐ | 1 set | Provisional 68 kΩ, 100 nF ceramic, 10 µF capacitor. Check lab stock. |
| Ultrasonic sensor | ✅ | 1 | Several owned; identify model and logic levels. |
| Basic resistors / capacitors | ✅ | Assorted | Confirm values/ratings, including each PIC's 2×100 nF and 10 µF VCAP. |
| Wiring / distribution | ✅ | 1 set | Provided by lab; size wiring, connectors and strain relief for final currents. |
| Ingredient switches | ✅ | 5 | Arrived; active-low contacts on MCP GPA0–4. |
| Illuminated Finish button | ✅ | 1 | Arrived; separate switch/LED terminals. Confirm lamp voltage/current before setting R29. |
| Momentary Start button | ✅ | 1 | Arrived; SW27 on MCP GPA7, with 10 kΩ pull-up R37. |
| 2N7000 | ✅ | 1 | Available candidate selected; verify actual package pinout. |
| Two-axis analog joystick | ✅ | 1 | Tested 5-pin module, powered at 3.3 V; VRx/VRy to PIC1 pins6/7. SW unused. |
| Smraza S51 spoon servo | ✅ | 1 | Selected; reuse PIC1 pin12 → buffer17/3. Calibrate travel and measure current. |
| PM35L-048-IBA4J stepper | ✅ | 1 | Owned spare; not used for the spoon. No DRV8825 or HOME switch purchase needed. |
| Treat positional servo | ☐ | 1 | Select travel, torque and stall current after pouch mechanism trial. |
| Additional trigger / treat buffers | ☐ | 1 each | U10: dedicated 74ACT244; confirm spare stock. U21: proposed SN74AHCT1G125 for treat, package/adapter TBD. |
| Audio amplifier + speaker | ✅ | 1 set | PAM8302 + reported 80p g3yb, 32 Ω / 2 W speaker. Teammate audio works; retain these parts. |
| SNAP / USB-UART adapters | ✅ | As needed | Existing bench tools work; one SNAP can program each target separately. |
| Course power hardware | ☐ | 1 set | Course ratings: 12 V/5 A + 5 V/3 A; inspect actual supply and returns. |
| 3.3 V regulator | ☐ | If needed | Existing ~100 mA module is not validated for both PICs + MCP + joystick + E-ink. |
| Mechanical materials / treats | ☐ | TBD | Pan, spatula support, pouch magazine, mounting and sealed treat samples. No flame mechanism. |

Use the [current electrical distribution](hardware/docs/electrical_distribution.md) and [module notes](hardware/README.md) before ordering. Recompute the course budget after final selection; the course specification defines the $200 limit and lab-stock exclusions. Do not assume another external wall supply is permitted. [Course specification](ME218a_F26_Project_Spec_V2.pdf).
