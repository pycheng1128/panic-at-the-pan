#!/usr/bin/env python3
"""Regenerate the initial KiCad interface plan, not a component-level circuit.

Uses only the Python standard library. Generated symbols represent functional
assemblies; their L/R port numbers are NOT physical device or connector pins.
Run only to discard/regenerate the initial draft; edit the .kicad_sch in KiCad
for subsequent circuit design. Deterministic UUIDs make regeneration reviewable.
"""
from pathlib import Path
import json
import uuid

ROOT = Path(__file__).resolve().parents[1]
NAME = "panic_at_the_pan_interfaces"


def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "panic-at-the-pan/interfaces/" + key))


def q(value):
    return json.dumps(value)


def font(size=1.27, extra=""):
    return f"(effects (font (size {size} {size})) {extra})"


def text(value, x, y, size=1.2):
    return f'(text {q(value)} (at {x} {y} 0) {font(size)} (uuid {uid(value)}))'


# Name, reference, center, dimensions, left nets, right nets, interior note.
BLOCKS = [
    ("Power", "B1", 65, 62, 58, 37, [],
     ["3V3", "5V_LOGIC", "5V_ACT", "GND"],
     "COURSE SUPPLIES\nCurrent ratings TBD\nSeparate motor / logic wiring\nCommon ground"),
    ("Inputs", "B3", 65, 131, 58, 58, [],
     ["ING1", "ING2", "ING3", "ING4", "ING5", "FINISH_SW", "3V3", "GND"],
     "5 INGREDIENT SWITCHES\n+ FINISH CONTACT\nPull up to 3.3 V\nContacts close to GND\nDebounce in firmware"),
    ("Joystick", "B4", 65, 201, 58, 32, [],
     ["JOY_DIR_ADC", "3V3", "GND"],
     "ANALOG JOYSTICK\nOne axis for direction\nOther axis optional"),
    ("Ultrasonic", "B5", 65, 250, 58, 35, [],
     ["US_TRIG", "US_ECHO_3V3", "5V_LOGIC", "GND"],
     "HC-SR04 CANDIDATE\nTrigger buffer to 5 V\nEcho divider to 3.3 V\nSee interface notes"),
    ("Controller", "B2", 205, 112, 65, 115,
     ["3V3", "GND", "ING1", "ING2", "ING3", "ING4", "ING5", "FINISH_SW",
      "JOY_DIR_ADC", "US_ECHO_3V3", "MCLR", "PGED1", "PGEC1"],
     ["DISP_SCK", "DISP_DATA", "DISP_LOAD", "US_TRIG", "SPOON_PWM", "FIRE_PWM",
      "TREAT_PWM", "FINISH_LED", "AUDIO_PWM", "UART_TX", "UART_RX"],
     "PIC32MX170F256B CORE\nPhysical pin map TBD\nUse Lab 2 core circuit\n3.3 V; VCAP capacitor\nReserve ICSP + UART\n\nPORT NAMES ARE LOGICAL\nNO PACKAGE PIN NUMBERS"),
    ("Displays", "B6", 345, 69, 58, 49,
     ["DISP_SCK", "DISP_DATA", "DISP_LOAD", "5V_LOGIC", "GND"], [],
     "74ACT244 + MAX7219\nReuse lab hardware\n5 V signal buffer\nOne proposed display chain\nScore / timer / pan / heat\nBoard count TBD"),
    ("Actuators", "B7", 345, 144, 58, 43,
     ["SPOON_PWM", "FIRE_PWM", "TREAT_PWM", "5V_ACT", "GND"], [],
     "3 SERVO CONNECTIONS\nSpoon: continuous rotation\nFire: positioning\nTreat: positioning\nOptional extra gate not shown"),
    ("Audio", "B8", 345, 217, 58, 37,
     ["AUDIO_PWM", "5V_LOGIC", "GND"], [],
     "PWM FILTER + AMPLIFIER\nPAM8302 candidate\nSpeaker across OUT+ / OUT-\nFilter / gain TBD"),
    ("FinishLight", "B9", 205, 200, 65, 29,
     ["FINISH_LED", "5V_LOGIC", "GND"], [],
     "FINISH BUTTON LIGHT\nTransistor driver\nLED resistor per button rating"),
    ("Debug", "B10", 205, 252, 65, 43,
     ["MCLR", "PGED1", "PGEC1", "3V3", "GND", "UART_TX", "UART_RX"], [],
     "PROGRAMMING + SERIAL\nSNAP / ICSP: Lab 2 harness\nUSB-UART: 3.3 V signals\nExternal debug equipment\nremoved for standalone play"),
]

# Keep every electrical endpoint on KiCad's standard 50 mil connection grid.
def snap(value):
    return round(round(value / 1.27) * 1.27, 4)


BLOCKS = [(n, r, snap(x), snap(y), 2*snap(w/2), 2*snap(h/2), l, rr, note)
          for n, r, x, y, w, h, l, rr, note in BLOCKS]


def ports(block):
    _, _, _, _, w, _, left, right, _ = block
    for side, nets in [("L", left), ("R", right)]:
        for i, net in enumerate(nets):
            # Library Y increases up; schematic sheet Y increases down.
            y = ((len(nets) - 1) / 2 - i) * 2.54 * 2
            x = (-1 if side == "L" else 1) * (w / 2 + 5.08)
            yield side, i + 1, net, x, y


def library_symbol(block):
    name, _, _, _, w, h, _, _, _ = block
    pins = []
    for side, n, net, x, y in ports(block):
        angle = 0 if side == "L" else 180
        pins.append(f'''(pin passive line (at {x} {y} {angle}) (length 5.08)
            (name {q(net)} {font(1.27)}) (number "{side}{n}" {font(0.8)}))''')
    return f'''(symbol "Plan:{name}"
      (pin_names (offset 1.0)) (pin_numbers hide)
      (exclude_from_sim yes) (in_bom no) (on_board no)
      (property "Reference" "B" (at 0 {h/2+3} 0) {font()})
      (property "Value" {q(name)} (at 0 {-h/2-3} 0) {font()})
      (symbol "{name}_0_1"
        (rectangle (start {-w/2} {h/2}) (end {w/2} {-h/2})
          (stroke (width 0.254) (type default)) (fill (type background))))
      (symbol "{name}_1_1" {''.join(pins)}))'''


def instance(block):
    name, ref, x, y, w, h, _, _, note = block
    sid = uid(ref)
    body = [f'''(symbol (lib_id "Plan:{name}") (at {x} {y} 0) (unit 1)
        (exclude_from_sim yes) (in_bom no) (on_board no) (dnp no) (uuid {sid})
        (property "Reference" {q(ref)} (at {x} {y-h/2-3} 0) {font(1.1)})
        (property "Value" {q(name)} (at {x} {y+h/2+3} 0) {font(1.1)})
        (instances (project "{NAME}" (path "/{uid('root')}"
          (reference {q(ref)}) (unit 1)))))''']
    # Interior text is centered above pins in side margins; short lines keep it
    # separate from the functional port names inside each rectangle.
    body.append(text(note, x, y, 1.35))
    for side, n, net, px, py in ports(block):
        sx, sy = round(x + px, 4), round(y - py, 4)
        ex = round(sx + (-5.08 if side == "L" else 5.08), 4)
        body.append(f'''(wire (pts (xy {sx} {sy}) (xy {ex} {sy}))
          (stroke (width 0) (type default)) (uuid {uid(ref+side+str(n)+'wire')}))''')
        # Outside-facing labels, attached to the outer end of each stub.
        justify = 'left' if side == 'R' else 'right'
        body.append(f'''(label {q(net)} (at {ex} {sy} 0)
          {font(1.27, f'(justify {justify} bottom)')}
          (uuid {uid(ref+side+str(n)+'label')}))''')
    return "\n".join(body)


def main():
    if (ROOT / "power_pic32.kicad_sch").exists():
        raise SystemExit("P0 generator disabled: detailed hierarchical sheets exist. Edit in KiCad.")
    content = f'''(kicad_sch (version 20250114) (generator "eeschema")
      (uuid {uid('root')}) (paper "A3")
      (title_block (title "Panic at the Pan - preliminary interface plan")
        (date "2026-11-07") (rev "P0") (company "ME218a Team 12")
        (comment 1 "Functional blocks only. Not a wiring-ready circuit."))
      (lib_symbols {''.join(library_symbol(b) for b in BLOCKS)})
      {text('PANIC AT THE PAN | ELECTRICAL INTERFACES', 210, 18, 2.2)}
      {text('PRELIMINARY P0 - Logical ports, not package pins. Component circuits and physical pin assignments remain TBD.', 210, 27, 1.2)}
      {''.join(instance(b) for b in BLOCKS)}
      (sheet_instances (path "/" (page "1")))
      (embedded_fonts no))'''
    (ROOT / f"{NAME}.kicad_sch").write_text(content)
    library = "\n".join(library_symbol(b).replace('"Plan:', '"', 1) for b in BLOCKS)
    (ROOT / "Plan.kicad_sym").write_text(
        '(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor")\n'
        + library + '\n)\n')
    (ROOT / "sym-lib-table").write_text(
        '(sym_lib_table (version 7)\n'
        ' (lib (name "Plan") (type "KiCad") (uri "${KIPRJMOD}/Plan.kicad_sym") '
        '(options "") (descr "Functional planning symbols; not physical components")))\n')
    (ROOT / f"{NAME}.kicad_pro").write_text(json.dumps({
        "meta": {"filename": f"{NAME}.kicad_pro", "version": 1},
        "schematic": {"drawing": {}, "meta": {"version": 1}},
        "text_variables": {},
    }, indent=2) + "\n")
    print(ROOT / f"{NAME}.kicad_sch")


if __name__ == "__main__":
    main()
