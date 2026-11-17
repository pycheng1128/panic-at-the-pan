# Schematic tools

Run from the repository root:

```sh
python3 hardware/tools/shared/review.py
```

Requires Python 3 and KiCad CLI. Set `KICAD_CLI` if it is not found automatically.

- `overview/`, `power_pic32/`, `displays/`, `inputs/`, `actuators/`, `audio/`: connection-check definitions.
- `shared/review.py`: checks the whole hierarchy and exports previews into matching `hardware/review/` folders.
- `overview/connected.py`: expands native symbol placement, routes every connected net into one flattened circuit, and audits actual SVG wire/bridge connectivity. Produces `review/overview/connected_schematic.svg` and `connected_schematic.audit.json`; invoked by `shared/review.py` before publication.
- `overview/compose.py`: checks the system connection map against the netlist and combines all five native circuit exports into `review/overview/schematic.svg`. The original hierarchy preview is retained as `review/overview/hierarchy.svg`.

Native KiCad files are the source of truth. This tool never regenerates or overwrites schematics. The obsolete P0 generator was retired.

To regenerate only the connected drawing from the most recent exported XML netlist:

```sh
python3 hardware/tools/overview/connected.py
python3 hardware/tools/overview/connected.py --check-only
```

Run the full review command after any native schematic edit so the XML netlist is
fresh. The connected renderer uses only Python's standard library. Layout is a
review drawing, not a PCB or harness routing prescription; logical board ports and
unverified/proposed circuit status remain intact. The check reconstructs both the
wire graph and the visible bridge graph from the SVG, rather than merely counting
entries in a copied netlist.

The connected router reserves labeled IC fanout corridors and prefers four grid
units between unrelated parallel wires. Short corner passages may use two units;
the SVG audit separately checks that parallel overlaps of at least 12 units meet
the four-unit spacing target and that each printed pin signal matches its net.
