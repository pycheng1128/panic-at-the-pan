# Schematic tools

Run from the repository root:

```sh
python3 hardware/tools/shared/review.py
```

Requires Python 3 and KiCad CLI. Set `KICAD_CLI` if it is not found automatically.

- `overview/`, `power_pic32/`, `displays/`, `inputs/`, `actuators/`, `audio/`: connection-check definitions.
- `shared/review.py`: checks the whole hierarchy and exports previews into matching `hardware/review/` folders.
- `overview/connected.py`: places the native symbols from all five sheets, routes every net as wire, and writes one flat KiCad schematic, `review/overview/connected_schematic.kicad_sch`. KiCad then plots `connected_schematic.svg` / `.pdf`. A netlist that KiCad exports from the flat sheet must match the hierarchical netlist pin for pin (`connected_schematic.audit.json`). `shared/review.py` runs it before publishing.
- `overview/compose.py`: checks the system connection map against the netlist and combines all five native circuit exports into `review/overview/schematic.svg`. The original hierarchy preview is retained as `review/overview/hierarchy.svg`.

Native KiCad files are the source of truth. This tool never regenerates or overwrites schematics. The obsolete P0 generator was retired.

To regenerate only the connected drawing from the most recent exported XML netlist:

```sh
python3 hardware/tools/overview/connected.py
```

Run the full review command after any native schematic edit so the XML netlist is
fresh. The router uses only Python's standard library; KiCad CLI writes the plots.
Layout is a review drawing, not a PCB or harness routing prescription. `SPREAD`
(native spacing stretch) and `FRAMES` (module boxes on the page) in `connected.py`
set the layout. The router keeps four grid units (2.54 mm) between unrelated
parallel wires where it can, and two units in short corner passages.
