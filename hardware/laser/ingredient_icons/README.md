# Ingredient icon tiles (laser)

These are the five E-ink icons as 10 × 10 mm tiles, to mount beside the ingredient switches. Order, left to right, is switch 1–5: Protein, Carb, Vegetables, Spice, Oil.

| File | Use |
|---|---|
| `icon_1_protein.dxf` … `icon_5_oil.dxf` | one tile each |
| `ingredient_icons_sheet.dxf` | all five in a row, 2 mm apart, for one job |
| `preview.png` | rendered from the DXF outlines, for checking |
| `icon_N_<name>_smooth.dxf` | curved (non-pixel) version of each icon, same 10 mm tile and layers |
| `ingredient_icons_smooth_sheet.dxf` | all five curved tiles in a row, 2 mm apart |
| `preview_smooth.png`, `preview_<name>_smooth.png` | curved set, and pixel (left) vs curved (right) per icon |

Each curved icon was tuned by eye. Thin 1-px strokes need gentle smoothing, and the oil spout needs its diagonal-only joints bridged first:

| Icon | Smoothing (sigma, px) |
|---|---|
| Protein | 3.0 |
| Carb | 1.0 |
| Vegetables | 1.5 |
| Spice | 3.0 |
| Oil | 1.5, diagonals bridged |

To regenerate the whole curved set, run `python3 -I hardware/tools/laser/sprites_to_dxf.py --smooth-all`.

To try other settings on chosen icons, run `... --smooth <name>... --sigma S [--bridge]`. The script refuses any output whose curves cross.

- **Units:** mm, DXF R12.
- **Layer ENGRAVE (blue):** closed icon outlines. Set it to **fill/engrave**. Holes are separate outlines, so use even-odd fill (LightBurn's default fill).
- **Layer CUT (red):** the 10 × 10 mm tile outline.
- **Scale:** the icon spans 9 mm with a 0.5 mm border, at **0.214 mm per pixel**. All five use the same crop and scale, so they match.
- **Detail:** the thinnest features are one pixel wide, 0.21 mm. Engrave rather than cut through: cut-through pieces would fall apart at this size. If thin lines disappear, raise the engrave power, or regenerate with a larger `ICON_MM`/`TILE_MM`.

Regenerate from the firmware sprites with:

```sh
python3 -I hardware/tools/laser/sprites_to_dxf.py
```

Every output is checked pixel-for-pixel against `firmware/bench/eink/IngredientSprites.h`.
