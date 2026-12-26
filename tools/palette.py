#!/usr/bin/env python3
"""Regenerate palette.svg from the colorscheme and the base16 scheme."""
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIM = (ROOT / "colors/darkmodern.vim").read_text(encoding="utf-8")
BASE16 = (ROOT / "base16/schemes/darkmodern/darkmodern.yaml").read_text(encoding="utf-8")

# Color name -> usage example, in display order.
EXAMPLES = {
    "Back": "",
    "Gray": "#include",
    "Front": "normal text",
    "Silver": "MyNamespace",
    "LightBlue": "myVariable",
    "Blue": "public static void",
    "BlueGreen": "MyClass",
    "Green": "/* comment */",
    "LightGreen": "1.23f",
    "Yellow": "myFunction",
    "YellowOrange": "#selector",
    "Orange": '"string"',
    "LightRed": "/[0-9]+/",
    "Red": "error message",
    "Pink": "else if",
}

# Only unconditional definitions start a line, so these are the standard colors.
colors = dict(re.findall(r"^let s:cd(\w+) = \{'gui': '(#\w{6})'", VIM, re.M))
base16 = re.findall(r'^(base\w\w): "(\w{6})"', BASE16, re.M)

syntax = re.findall(r"^let s:cd(\w+) = \{", VIM.split('" Syntax colors:')[1], re.M)
missing = [n for n in syntax if n not in EXAMPLES] + [n for n in EXAMPLES if n not in colors]
if missing or len(base16) != 16:
    raise SystemExit(f"palette.py is out of step with the theme files: {missing}")


def label(name):
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name)


def dark(color):
    return max(int(color[i:i + 2], 16) for i in (1, 3, 5)) < 0x60


FRONT, BACK = colors["Front"], colors["Back"]
ROW, TOP = 22, 104
out = []


def text(x, y, body, fill=FRONT, size=15, extra=""):
    out.append(f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}"{extra}>{body}</text>')


def swatch(x, y, color):
    stroke = "#808080" if dark(color) else color
    out.append(f'<rect x="{x + .5}" y="{y - 12.5}" width="13" height="13" '
               f'fill="{color}" stroke="{stroke}"/>')


def readable(color):
    return "#808080" if dark(color) else color


bold, italic = ' font-weight="bold"', ' font-style="italic"'
text(20, 32, "vim-darkmodern", "#FFFFFF", 21)
text(20, 82, "Color", "#FFFFFF", 16, bold)
text(290, 82, "Usage Example", "#FFFFFF", 16, bold)
text(510, 82, "base16", "#FFFFFF", 16, bold)

for i, (name, example) in enumerate(EXAMPLES.items()):
    y, color = TOP + i * ROW, colors[name]
    used = len(re.findall(rf"s:cd{name}\b", VIM)) > 1
    body = escape(example)
    if not used:
        body = f'{body} <tspan font-style="italic">(unused)</tspan>'.strip()
    swatch(20, y, color)
    text(40, y, f"{color} ({label(name)})", readable(color))
    text(290, y, body, readable(color))
for i, (name, value) in enumerate(base16):
    y, color = TOP + i * ROW, "#" + value
    swatch(510, y, color)
    text(530, y, name, readable(color))

W, H = 610, TOP + max(len(EXAMPLES), len(base16)) * ROW
lines = "".join(f'<path d="M{x}.5 34V{H - 14}" stroke="#444444"/>\n' for x in (494,))
(ROOT / "palette.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
    'font-family="Consolas, Menlo, \'DejaVu Sans Mono\', monospace">\n'
    f'<rect width="{W}" height="{H}" fill="{BACK}"/>\n{lines}' + "\n".join(out) + "\n</svg>\n",
    encoding="utf-8")
