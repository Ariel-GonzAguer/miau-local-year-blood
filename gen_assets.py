#!/usr/bin/env python3
"""Genera los archivos .blood de assets con escapado byte-exacto desde src/."""
import re
import sys

ROOT = "/data/home/miau-local-year"
SRC = ROOT + "/src"
OUT = ROOT + "/blood"


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", path)


def blood_escape(s):
    out = []
    for ch in s:
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        else:
            out.append(ch)
    return "".join(out)


def extract_backtick(name, text):
    m = re.search(r"export const " + name + r" = `(.*?)`;", text, re.DOTALL)
    if not m:
        sys.exit("no match for " + name)
    return m.group(1)


def extract_string(name, text):
    m = re.search(r'export const ' + name + r' = "(.*?)";', text, re.DOTALL)
    if not m:
        sys.exit("no match for " + name)
    return m.group(1)


def extract_style(text):
    m = re.search(r"export const HTML_STYLE = `(.*?)`;", text, re.DOTALL)
    if not m:
        sys.exit("no match for HTML_STYLE")
    return m.group(1)


cat_front = read(SRC + "/cat-front.ts")
svg = extract_backtick("CAT_FRONT_SVG", cat_front)
script = extract_backtick("CAT_SCRIPT", cat_front)

sound = extract_string("MEOW_SOUND", read(SRC + "/cat-sound.ts"))
sprite = extract_string("CAT_SPRITE", read(SRC + "/cat-sprite.ts"))

html_ts = read(SRC + "/html.ts")
style = extract_style(html_ts)
assert "${CAT_SPRITE}" in style
style_blood = style.replace("${CAT_SPRITE}", "${walk_sprite_data_uri()}")

text_ts = read(SRC + "/text.ts")
m = re.search(r"export const CAT_ART = \[(.*?)\]\.join", text_ts, re.DOTALL)
if not m:
    sys.exit("no match for CAT_ART")
lines = re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1))
art = "\n".join(line.encode().decode("unicode_escape") if "\\" in line else line for line in lines)

csp_m = re.search(r'export const CSP =\s*"((?:[^"\\]|\\.)*)";', html_ts)
if not csp_m:
    sys.exit("no match for CSP")
csp = csp_m.group(1)

write(
    OUT + "/assets_cat_front.blood",
    'namespace miau_local_year\n\n'
    "/// Pose frontal del gato (SVG embebido).\n"
    "pub fn cat_front_svg() -> str {\n"
    '    "' + blood_escape(svg) + '"\n'
    "}\n\n"
    "/// Interacción del gato: click, burbuja y audio. Script estático sin datos del reporte.\n"
    "pub fn cat_script() -> str {\n"
    '    "' + blood_escape(script) + '"\n'
    "}\n",
)

write(
    OUT + "/assets_cat_sound.blood",
    'namespace miau_local_year\n\n'
    "/// Maullido de MichiCoins (Dan Crosby, CC BY-SA 3.0) como data URI.\n"
    "pub fn meow_sound_data_uri() -> str {\n"
    '    "' + blood_escape(sound) + '"\n'
    "}\n",
)

write(
    OUT + "/assets_cat_sprite.blood",
    'namespace miau_local_year\n\n'
    "/// Sprite WebP de 4 frames del gato caminando como data URI.\n"
    "pub fn walk_sprite_data_uri() -> str {\n"
    '    "' + blood_escape(sprite) + '"\n'
    "}\n",
)

write(
    OUT + "/assets_html.blood",
    'namespace miau_local_year\n\n'
    "/// Content-Security-Policy del informe HTML; compartida con el servidor.\n"
    "pub const CSP: str = \"" + blood_escape(csp) + '";\n\n'
    "/// Hoja de estilos completa del informe (HTML_STYLE en html.ts).\n"
    "pub fn html_style() -> str {\n"
    '    "' + blood_escape(style_blood) + '"\n'
    "}\n",
)

write(
    OUT + "/assets_cat_art.blood",
    'namespace miau_local_year\n\n'
    "/// Arte ASCII del gato (Hayley Jane Wakenshaw, Flump).\n"
    "pub fn cat_art() -> str {\n"
    '    "' + blood_escape(art) + '"\n'
    "}\n",
)
