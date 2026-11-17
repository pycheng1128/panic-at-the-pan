# Ingredient icon concepts

[Preview](ingredient_icons_concept_v3.png) · [Edit prompt](PROMPT_v3.txt) · [E-ink wiring plan](../../docs/pan_eink_bench.md)

One original concept sheet, left to right:

| Switch label | Icon |
|---|---|
| PROTEIN | Meat / steak |
| CARB | Slender wheat ear with four paired kernel layers and a thin stalk |
| VEGETABLES | Leafy vegetable and carrot |
| SPICE | Pepper shaker |
| OIL | Glass oil dispenser with a narrow pointed pourer and wide base; no handle |

Generated and edited with the built-in imagegen tool. Version 3 adapts the wheat proportions from the user's supplied reference; version 2 introduced the kitchen glass oil bottle. [Version 2](ingredient_icons_concept_v2.png), its [edit prompt](PROMPT_v2.txt), [version 1](ingredient_icons_concept_v1.png) and the [original prompt](PROMPT.txt) remain available. Intended palette: red, black and white. This enlarged visual draft is not a pixel-exact, palette-indexed firmware bitmap. Final sprites need a fixed grid, color quantization and a native-size legibility check before display integration. Switch-to-ingredient assignments remain pending.

Visual reference: [SLYNYRD food sprite study](https://www.slynyrd.com/blog/2020/9/30/pixelblog-30-food) for compact silhouettes and readable outlines, plus the user's photographed e-ink food icons. No downloaded sprites are included.

The [e-ink bench](../../../firmware/bench/eink/README.md) now has a separate 48x48, two-plane C export of version 3. Its host test renders the actual framebuffer for inspection; the screen's physical appearance remains untested.
