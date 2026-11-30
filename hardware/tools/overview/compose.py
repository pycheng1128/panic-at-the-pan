#!/usr/bin/env python3
"""Compose one self-contained SVG from validated native KiCad sheet exports.

The detailed circuits are embedded as vectors, not redrawn or rasterized.
The connection map is checked against the exported electrical netlist.
"""
from pathlib import Path
import copy
import json
import math
import xml.etree.ElementTree as ET

SVG = 'http://www.w3.org/2000/svg'
XLINK = 'http://www.w3.org/1999/xlink'
ET.register_namespace('', SVG)
ET.register_namespace('xlink', XLINK)
ROOT_NAME = 'panic_at_the_pan_interfaces'
SHEETS = [
    ('power_pic32', '01 Power + PIC32 core', '01  POWER + PIC32', 'Two complete PIC cores, separate ICSP and crossed UART2 link'),
    ('inputs', '03 Inputs', '03  INPUTS + EXPANDER', 'PIC2 SPI1 expander; main ADC; ultrasonic Core timer polling'),
    ('displays', '02 Displays', '02  DISPLAYS', 'E-ink pan, 16 x 32 status strips, PIC2 ST7789 LCD heat screen'),
    ('actuators', '04 Actuators', '04  ACTUATORS', 'S51 spoon servo (own 5 V supply) and MG995 treat gate'),
    ('audio', '05 Audio', '05  AUDIO', 'PIC2 PWM, provisional filter, PAM8302 and 32 ohm speaker'),
]

# These endpoints also define the labels on the connection map.
SIGNALS = {
    'PAN_DISPLAY_MOSI': ('U1.3', 'A1.MOSI'),
    'PAN_DISPLAY_SCK': ('U1.25', 'A1.SCK'),
    'PAN_DISPLAY_SS': ('U1.2', 'A1.ECS'),
    'EINK_DC': ('U1.11', 'A1.DC'),
    'EINK_RST': ('U1.18', 'A1.RST'),
    'EINK_BUSY': ('U1.23', 'A1.BUSY'),
    'STATUS_DISPLAY_MOSI': ('U1.22', 'U2.13'),
    'STATUS_DISPLAY_SCK': ('U1.26', 'U2.11'),
    'STATUS_DISPLAY_SS': ('U1.24', 'U2.15'),
    'EXPANDER_MOSI': ('U4.3', 'U11.13'),
    'EXPANDER_MISO': ('U4.22', 'U11.14'),
    'EXPANDER_SCK': ('U4.25', 'U11.12'),
    'EXPANDER_SS': ('U4.2', 'U11.11'),
    'MAIN_TO_SENSOR': ('U1.21', 'U4.17', 'J8.2', 'J9.3'),
    'SENSOR_TO_MAIN': ('U4.21', 'U1.17', 'J9.2', 'J8.3'),
    'JOY_X_ADC': ('U1.6', 'J21.3'),
    'JOY_Y_ADC': ('U1.7', 'J21.4'),
    'US_TRIG': ('U4.6', 'U10.8'),
    'US_ECHO_3V3': ('U4.7', 'J23.2'),
    'SPOON_PWM': ('U1.12', 'U2.17', 'R40.2'),
    'SPOON_PWM_5V': ('U2.3', 'M20.SIG'),
    'TREAT_PWM': ('U1.14', 'U2.2', 'R41.2'),
    'TREAT_PWM_5V': ('U2.18', 'M21.SIG'),
    'LCD_MOSI': ('U4.14', 'A7.SDA'),
    'LCD_SCK': ('U4.16', 'A7.SCL'),
    'LCD_CS': ('U4.18', 'A7.CS', 'R9.2'),
    'LCD_DC': ('U4.23', 'A7.DC'),
    'LCD_RST': ('U4.24', 'A7.RES'),
    'START_LED_3V3': ('U11.2', 'U2.4', 'R39.2'),
    'START_GATE_5V': ('U2.16', 'R26.1', 'J27.1'),
    'AUDIO_PWM': ('U4.26', 'R60.1'),
}


def element(parent, tag, attrs=None, text=None):
    item = ET.SubElement(parent, f'{{{SVG}}}{tag}', {k: str(v) for k, v in (attrs or {}).items()})
    if text is not None:
        item.text = text
    return item


def rect(parent, x, y, w, h, fill='white', stroke='#ccd3db', radius=8):
    return element(parent, 'rect', dict(x=x, y=y, width=w, height=h, rx=radius, fill=fill, stroke=stroke, **{'stroke-width': 1.5}))


def text(parent, x, y, value, size=18, color='#233246', weight=400, anchor='start'):
    return element(parent, 'text', {'x': x, 'y': y, 'fill': color, 'font-family': 'Arial, Helvetica, sans-serif', 'font-size': size, 'font-weight': weight, 'text-anchor': anchor}, value)


def lines(parent, x, y, values, size=17, color='#4a596b', gap=25):
    for i, value in enumerate(values):
        text(parent, x, y + i * gap, value, size, color)


def path(parent, points, color, arrow=True, dashed=False):
    attrs = {'d': 'M ' + ' L '.join(f'{x} {y}' for x, y in points), 'fill': 'none', 'stroke': color, 'stroke-width': 3}
    if dashed:
        attrs['stroke-dasharray'] = '7 5'
    result = element(parent, 'path', attrs)
    if arrow:
        # Explicit geometry also works in viewers that omit SVG marker elements.
        x, y = points[-1]; px, py = points[-2]
        length = math.hypot(x-px, y-py)
        ux, uy = (x-px)/length, (y-py)/length
        bx, by = x-11*ux, y-11*uy
        element(parent, 'polygon', {'points': f'{x},{y} {bx-5*uy},{by+5*ux} {bx+5*uy},{by-5*ux}', 'fill': color})
    return result


def checked_netlist(path):
    tree = ET.parse(path)
    nets = {}
    for net in tree.findall('./nets/net'):
        for pin in net.findall('node'):
            nets[f'{pin.attrib["ref"]}.{pin.attrib["pin"]}'] = net.attrib['name']
    for name, endpoints in SIGNALS.items():
        if any(nets.get(pin) != name for pin in endpoints):
            raise ValueError(f'Overview map disagrees with schematic: {name}: {endpoints}')
    # Supporting connections shown in the map must remain actual electrical nets.
    for endpoints in [
        ['U11.1', 'U2.8', 'R36.2'], ['U2.12', 'R27.1'], ['R27.2', 'Q10.2'], ['R26.2', 'Q11.2'],
        ['U11.27', 'J24.1'], ['U11.28', 'SW27.2', 'R37.2', 'J26.1'],
        ['R37.1', 'U11.9'], ['SW27.1', 'U11.10', 'J26.2'],
        ['U11.9', 'U1.13', 'U1.28', 'U4.13', 'U4.28', 'A1.VIN'],
        ['J4.1', 'U2.20', 'U30.VIN', 'M21.V+'], ['J41.1', 'M20.V+'], ['J7.1', 'R29.1', 'R38.1'],
        ['U1.8', 'U11.10', 'Q10.1', 'Q11.1', 'A1.GND', 'A7.GND', 'J41.2'],
    ]:
        values = [nets.get(pin) for pin in endpoints]
        if None in values or len(set(values)) != 1:
            raise ValueError(f'Overview support connection mismatch: {endpoints}')
    for i in range(6):
        if nets.get(f'U11.{21+i}') != nets.get(f'SW{20+i}.2'):
            raise ValueError(f'Overview switch mapping mismatch: GPA{i}')
    return nets


def block(parent, x, y, w, h, heading, body, color='#233246', fill='#f7f9fc'):
    rect(parent, x, y, w, h, fill, color)
    text(parent, x + 18, y + 30, heading, 20, color, 700)
    lines(parent, x + 18, y + 60, body, 16, gap=23)


def connection_map(parent):
    """Two controllers; UART coordinates game state without sharing SPI wires."""
    blue, teal, grey = '#245ec4', '#007f79', '#53627a'
    block(parent, 25, 15, 1150, 95, 'POWER DISTRIBUTION', [
        '5 V / 3 A load rail: strips, buffers, treat servo, sensor, audio. Spoon servo: own 5 V. 12 V / 5 A: button lamps.',
        '3.3 V: both PICs + MCP + joystick + E-ink + LCD. ~100 mA regulator budget unverified. Common GND.',
    ], color='#9a4a22', fill='#fff8f1')
    block(parent, 25, 150, 520, 245, 'U1  MAIN PIC32MX170F256B', [
        'Game state, scoring; score strips + E-ink pan',
        'SPI1 pan: MOSI 3 / SCK 25 / SS 2',
        'SPI2 status: MOSI 22 / SCK 26 / SS 24',
        'Joystick ADC: 6 + 7; S51 spoon PWM: pin 12',
        'E-ink D/C 11, RST 18, BUSY 23; treat PWM 14',
        'UART2 TX 21 / RX 17; pins 9 + 10 spare',
        'Spoon 12 and treat 14 servos buffered by U2.',
    ], blue, '#eff4ff')
    block(parent, 655, 150, 520, 245, 'U4  PIC2 / SENSOR + LCD + AUDIO', [
        'Ultrasonic, audio, switches, both lamps, LCD',
        'SPI1 MCP: MOSI 3 / MISO 22 / SCK 25 / SS 2',
        'TRIG pin 6; ECHO pin 7; Core timer polling',
        'Audio pin 26: OC1 / Timer2 PWM + Timer3 samples',
        'LCD soft SPI: 14 / 16 / 18 / 23 / 24',
        'UART2 TX 21 / RX 17; debug TX 11 / RX 15',
        'Both PICs retain separate ICSP and UART1 debug.',
    ], teal, '#eef9f7')
    path(parent, [(545, 230), (655, 230)], grey)
    path(parent, [(655, 275), (545, 275)], grey)
    text(parent, 600, 217, 'UART2', 16, grey, 700, 'middle')
    text(parent, 600, 307, '3.3 V', 15, grey, anchor='middle')
    block(parent, 25, 440, 245, 165, 'PAN / SPI1', [
        'Adafruit 2.9in E-ink',
        '296 x 128, 13-pin board',
        'Direct 3.3 V, no buffer',
        'IL0373 profile tested',
    ], blue, '#eff4ff')
    block(parent, 300, 440, 245, 165, 'STATUS / SPI2', [
        'U2: 11->9, 13->7, 15->5',
        '2 stacked strips, 8 drivers',
        '16 x 32: labels + values',
        'Last DOUT stays open',
    ], blue, '#eff4ff')
    path(parent, [(145, 395), (145, 440)], blue)
    path(parent, [(420, 395), (420, 440)], blue)
    block(parent, 25, 660, 520, 125, 'MAIN: S51 SPOON + TREAT', [
        'Spoon: PIC1.12 / OC4 -> U2 17/3 -> S51 (own 5 V).',
        'Treat: PIC1.14 / OC2 -> U2 2/18 -> MG995 (5 V rail).',
        'Both 50 Hz on Timer2; all grounds common.',
    ], grey)
    block(parent, 655, 440, 305, 235, 'U11 / MCP23S17', [
        'GPA0-4: ingredient switches',
        'GPA5: Finish switch',
        'GPA6: pan flip (KW1-103)',
        'GPA7: Start button (SW27)',
        'GPB0 -> U2 8->12 -> Q10 Finish',
        'GPB1 -> U2 4->16 -> Q11 Start',
        'Sensor reports states to main.',
        'Main commands lamp over UART.',
    ], teal, '#eef9f7')
    block(parent, 985, 440, 190, 155, 'ULTRASONIC', [
        'TRIG -> 5 V buffer',
        'ECHO -> divider',
        '-> PIC2 GPIO pin 7',
        'HC-SR04 type; verify.',
    ], teal, '#eef9f7')
    path(parent, [(805, 395), (805, 440)], teal)
    path(parent, [(1080, 395), (1080, 440)], teal)
    block(parent, 655, 715, 520, 70, 'LINK LOSS / RESTART', [
        'Lamps off and audio muted until link sync and on link loss.',
    ], grey)


def embedded_sheet(parent, source, x, y, width, height, prefix):
    node = copy.deepcopy(ET.parse(source).getroot())
    ids = {item.attrib['id']: f'{prefix}-{item.attrib["id"]}' for item in node.iter() if 'id' in item.attrib}
    for item in node.iter():
        for key, value in list(item.attrib.items()):
            if key == 'id':
                item.set(key, ids[value])
            else:
                for old, new in ids.items():
                    value = value.replace(f'url(#{old})', f'url(#{new})')
                    if value == f'#{old}':
                        value = f'#{new}'
                item.set(key, value)
    min_x, min_y, view_width, view_height = map(float, node.attrib['viewBox'].split())
    scale = min(width / view_width, height / view_height)
    offset_x = x + (width - view_width * scale) / 2
    offset_y = y + (height - view_height * scale) / 2
    # Plain transformed groups render consistently in browsers and SVG/PDF viewers.
    group = element(parent, 'g', {'id': f'sheet-{prefix}', 'transform': f'translate({offset_x} {offset_y}) scale({scale}) translate({-min_x} {-min_y})'})
    for child in node:
        group.append(child)


def compose(export_dir, netlist, destination, check_count):
    export_dir, destination = Path(export_dir), Path(destination)
    nets = checked_netlist(netlist)
    root = ET.Element(f'{{{SVG}}}svg', {'version': '1.1', 'width': '3720', 'height': '2135', 'viewBox': '0 0 3720 2135', 'role': 'img', 'aria-labelledby': 'overview-title overview-desc'})
    element(root, 'title', {'id': 'overview-title'}, 'Panic at the Pan — system schematic, as built')
    element(root, 'desc', {'id': 'overview-desc'}, 'One self-contained vector drawing: a system connection map and the five complete KiCad circuit sheets. Main SPI1 pan, main SPI2 status and sensor SPI1 expander are electrically separate. Repeated signal and power labels join the circuit panels. Provisional values and unverified power capacity remain marked.')
    element(root, 'metadata', text=json.dumps({'pin_map': 'As built 2026-11-26', 'source': 'native KiCad hierarchy and checked netlist', 'module_count': len(SHEETS), 'application_signals': {name: {'net': nets[pins[0]], 'pins': pins} for name, pins in SIGNALS.items()}}))
    rect(root, 0, 0, 3720, 2135, '#edf1f5', 'none', 0)
    text(root, 40, 63, 'PANIC AT THE PAN', 39, '#13263c', 700)
    text(root, 40, 101, 'AS BUILT FOR THE FINAL GAME  /  26 NOV 2026', 22, '#435975')
    text(root, 3680, 58, 'TWO PIC32s    |    THREE SEPARATE SPI BUSES', 23, '#13263c', 700, 'end')
    text(root, 3680, 94, f'{check_count} connection checks + ERC', 18, '#52627a', anchor='end')

    positions = [(30, 135), (1260, 135), (2490, 135), (30, 1085), (1260, 1085), (2490, 1085)]
    for index, (x, y) in enumerate(positions):
        rect(root, x, y, 1200, 920, '#ffffff', '#bcc8d5', 12)
        if index == 0:
            heading, subtitle = '00  SYSTEM CONNECTION MAP', 'Functional routing; complete component circuits are in panels 01-05.'
        else:
            module, sheet_name, heading, subtitle = SHEETS[index-1]
        text(root, x+22, y+33, heading, 23, '#13263c', 700)
        text(root, x+22, y+60, subtitle, 16, '#52627a')
        if index == 0:
            group = element(root, 'g', {'transform': f'translate({x} {y+83})'})
            connection_map(group)
        else:
            source = export_dir / f'{ROOT_NAME}-{sheet_name}.svg'
            embedded_sheet(root, source, x+8, y+76, 1184, 837, module)
    text(root, 40, 2044, 'READING THE DRAWING', 19, '#13263c', 700)
    text(root, 40, 2072, 'Identical global net labels connect across panels; identical local labels connect within a panel. Zoom in for component values and physical pin numbers.', 19, '#435975')
    text(root, 40, 2102, 'Provisional: lamp series resistors R29 / R38, audio filter values, ultrasonic model and measured power budgets.', 19, '#83502b')
    # Reject external images: the deliverable must remain portable and vector-only.
    if any(item.tag == f'{{{SVG}}}image' for item in root.iter()):
        raise ValueError('Overview contains a raster or external image')
    svg = '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding='unicode')
    destination.write_text('\n'.join(line.rstrip() for line in svg.splitlines()) + '\n')
