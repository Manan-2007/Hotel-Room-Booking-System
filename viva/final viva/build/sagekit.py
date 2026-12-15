"""
Drawing helpers for the final viva deck (python-pptx).

Adapted from the evaluation 1 toolkit (viva/build/deckkit.py, first made for the Synora decks) so the
final deck has the same technical look: dot-and-number section labels, code windows with a file tab,
natively drawn diagrams and pipelines, stat cards and soft dots at the edges. The colours are
Sagewood's: sage, moss, mist, ivory and sand.

Every shape gets at most ONE <a:effectLst>. Two of them make PowerPoint offer to repair the file.
"""
import os
import re

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

EMU_IN = 914400
A_NS = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'

# ---- palette (Sagewood) ---------------------------------------------------------
INK = "1F2622"        # dark text, dark bands
INK_PANEL = "2A332E"
INK_SOFT = "34413A"
SAGE = "5E7261"       # brand green (sage-600)
SAGE_DK = "4E6151"
SAGE_SOFT = "E4EBE4"
SAGE_LT = "A7B8A7"    # moss
MIST = "E3E0D8"       # borders
SAND = "9C7B5B"       # warm accent, readable on ivory
SAND_LT = "C9BDAF"
SAND_SOFT = "F1E9DF"
CLAY = "A85A48"
CLAY_SOFT = "F6E6E1"
BG = "F8F5F0"         # ivory page
SURFACE = "FFFFFF"
TEXT = "1F2622"
MUTED = "5F6B63"
MUTED_D = "A3AFA6"    # muted on dark
CREAM = "F4EFE8"

CODEBG = "1B211E"
C_DEF = "E8ECE8"
C_KEY = "A9C7AC"      # keywords
C_STR = "DCC6A2"      # strings
C_COM = "7E8A81"      # comments
C_ANN = "E3B98F"      # annotations, tags
C_NUM = "BFD0D6"

HEAD = BODY = "Arial"
MONO = "Courier New"

HERE = os.path.dirname(os.path.abspath(__file__))


def rgb(h):
    return RGBColor.from_string(h)


class Deck:
    def __init__(self, w=13.333, h=7.5):
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(w), Inches(h)
        self.W, self.H = w, h
        self.blank = self.prs.slide_layouts[6]

    def slide(self, dark=False, motif=True):
        s = self.prs.slides.add_slide(self.blank)
        if dark:
            pic = s.shapes.add_picture(os.path.join(HERE, "img/texture_sage.png"), 0, 0,
                                       self.prs.slide_width, self.prs.slide_height)
            pic.shadow.inherit = False
        else:
            fill = s.background.fill
            fill.solid()
            fill.fore_color.rgb = rgb(BG)
        if motif:
            _motif(s, self.W, self.H, dark)
        return s

    def save(self, path):
        self.prs.save(path)


# ---- shadow (exactly one effect list per shape) -----------------------------
def shadow(shape, blur=0.10, dist=0.055, color=INK, alpha=18):
    spPr = shape._element.spPr
    for e in spPr.findall(qn("a:effectLst")):
        spPr.remove(e)
    spPr.append(parse_xml(
        f'<a:effectLst {A_NS}><a:outerShdw blurRad="{int(blur * EMU_IN)}" dist="{int(dist * EMU_IN)}" '
        f'dir="5400000" algn="t" rotWithShape="0"><a:srgbClr val="{color}"><a:alpha val="{int(alpha * 1000)}"/>'
        f'</a:srgbClr></a:outerShdw></a:effectLst>'))


# ---- shapes -----------------------------------------------------------------
def rect(slide, x, y, w, h, fill=None, line=None, lw=1.0, radius=None, shadow_=False, shalpha=16, dash=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius is not None else MSO_SHAPE.RECTANGLE,
                               Inches(x), Inches(y), Inches(w), Inches(h))
    if radius is not None:
        s.adjustments[0] = radius
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(lw)
        if dash:
            s.line._get_or_add_ln().append(parse_xml(f'<a:prstDash {A_NS} val="{dash}"/>'))
    s.shadow.inherit = False
    if shadow_:
        shadow(s, alpha=shalpha)
    return s


def oval(slide, x, y, d, fill, line=None):
    o = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    o.fill.solid()
    o.fill.fore_color.rgb = rgb(fill)
    if line:
        o.line.color.rgb = rgb(line)
        o.line.width = Pt(1)
    else:
        o.line.fill.background()
    o.shadow.inherit = False
    return o


def _runs(p, runs):
    """runs: (text, size, color, bold=False, font=BODY, italic=False, spc=None)"""
    for spec in runs:
        t, size, color = spec[0], spec[1], spec[2]
        bold = spec[3] if len(spec) > 3 else False
        font = spec[4] if len(spec) > 4 and spec[4] else BODY
        italic = spec[5] if len(spec) > 5 else False
        spc = spec[6] if len(spec) > 6 else None
        r = p.add_run()
        r.text = t
        f = r.font
        f.size, f.name, f.bold, f.italic = Pt(size), font, bold, italic
        f.color.rgb = rgb(color)
        if spc:
            r._r.get_or_add_rPr().set("spc", str(int(spc)))


def _box(slide, x, y, w, h, anchor, wrap=True):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    return tb, tf


def text(slide, x, y, w, h, s, size=14, color=TEXT, bold=False, font=BODY, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=1.0, italic=False, after=0, spc=None, wrap=True):
    tb, tf = _box(slide, x, y, w, h, anchor, wrap)
    for i, ln in enumerate(s.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment, p.line_spacing = align, spacing
        if after:
            p.space_after = Pt(after)
        _runs(p, [(ln, size, color, bold, font, italic, spc)])
    return tb


def rich(slide, x, y, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0, wrap=True):
    tb, tf = _box(slide, x, y, w, h, anchor, wrap)
    p = tf.paragraphs[0]
    p.alignment, p.line_spacing = align, spacing
    _runs(p, runs)
    return tb


# ---- pictures ---------------------------------------------------------------
def picture(slide, path, x, y, w, h, focus_x=0.5, focus_y=0.0, radius=None, line=None):
    """An image filling the box: cropped, never stretched."""
    iw, ih = Image.open(path).size
    br, ir = w / h, iw / ih
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    if ir > br:
        cut = 1 - br / ir
        pic.crop_left, pic.crop_right = cut * focus_x, cut * (1 - focus_x)
    elif ir < br:
        cut = 1 - ir / br
        pic.crop_top, pic.crop_bottom = cut * focus_y, cut * (1 - focus_y)
    if radius:
        geom = pic._element.spPr.find(qn("a:prstGeom"))
        geom.set("prst", "roundRect")
        av = geom.find(qn("a:avLst"))
        if av is None:
            av = geom.makeelement(qn("a:avLst"), {})
            geom.append(av)
        av.append(parse_xml(f'<a:gd {A_NS} name="adj" fmla="val {int(min(50000, radius / min(w, h) * 100000))}"/>'))
    if line:
        pic.line.color.rgb = rgb(line)
        pic.line.width = Pt(0.75)
    pic.shadow.inherit = False
    return pic


def browser(slide, path, x, y, w, h, url, focus_y=0.0, dark=False):
    """A screenshot inside a browser window: traffic dots and an address bar, like eval 1's terminal."""
    bar = 0.4
    rect(slide, x, y, w, h, fill=INK_PANEL if dark else SURFACE, line=None if dark else MIST, radius=0.03,
         shadow_=True, shalpha=24)
    for i, c in enumerate(["E06C63", "E0B24B", "8FB98A"]):
        oval(slide, x + 0.2 + i * 0.18, y + 0.15, 0.1, c)
    rect(slide, x + 0.85, y + 0.09, min(4.2, w - 1.1), 0.23, fill=INK_SOFT if dark else "F1EEE8", radius=0.5)
    text(slide, x + 0.98, y + 0.09, min(4.0, w - 1.3), 0.23, url, 9.5, MUTED_D if dark else MUTED, font=MONO,
         anchor=MSO_ANCHOR.MIDDLE)
    picture(slide, path, x + 0.04, y + bar, w - 0.08, h - bar - 0.04, focus_y=focus_y)


# ---- chips --------------------------------------------------------------------
def chip_w(s, size, font=BODY, padx=0.16):
    per = 0.6 if font == MONO else 0.56
    return len(s) * size / 72 * per + 2 * padx


def chip(slide, x, y, s, fill=SAGE_SOFT, tc=SAGE_DK, size=11.5, bold=True, h=0.34, font=BODY, line=None,
         w=None, shadow_=False):
    w = w or chip_w(s, size, font)
    r = rect(slide, x, y, w, h, fill=fill, line=line, radius=0.5, shadow_=shadow_, shalpha=22)
    tf = r.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    _runs(p, [(s, size, tc, bold, font)])
    return x + w


def tag(slide, x, y, s, fill=INK, tc="FFFFFF", size=10):
    """A dark monospace label, e.g. a file name on a screenshot."""
    return chip(slide, x, y, s, fill=fill, tc=tc, size=size, font=MONO, h=0.3, shadow_=True)


# ---- lines and arrows -----------------------------------------------------------
def line(slide, x1, y1, x2, y2, color=SAND_LT, weight=1.5, head=False, dash=None, tail=False):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(weight)
    ln = c.line._get_or_add_ln()
    if dash:
        ln.append(parse_xml(f'<a:prstDash {A_NS} val="{dash}"/>'))
    if tail:
        ln.append(parse_xml(f'<a:headEnd {A_NS} type="triangle" w="med" len="med"/>'))
    if head:
        ln.append(parse_xml(f'<a:tailEnd {A_NS} type="triangle" w="med" len="med"/>'))
    return c


def tri_right(slide, cx, cy, size, color):
    a = slide.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(cx - size / 2), Inches(cy - size / 2),
                               Inches(size), Inches(size))
    a.rotation = 90
    a.fill.solid()
    a.fill.fore_color.rgb = rgb(color)
    a.line.fill.background()
    a.shadow.inherit = False


def chevron(slide, x, cy, size=0.24, color=SAND_LT):
    a = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(x), Inches(cy - size / 2), Inches(size * 1.1), Inches(size))
    a.fill.solid()
    a.fill.fore_color.rgb = rgb(color)
    a.line.fill.background()
    a.shadow.inherit = False


# ---- code -------------------------------------------------------------------------
KEYWORDS = set("""public private protected class interface enum extends implements return new try catch throw
throws final static void boolean int long double if else for while this super null true false import package
abstract""".split())
TOKEN = re.compile(r'(//.*$|<%--.*?--%>|"(?:[^"\\]|\\.)*"|@\w+|\b\d[\d_.]*\b|\b[A-Za-z_]\w*\b|<\/?[a-z]+:?\w*|.)')


def highlight(line_):
    """Colours one line of Java, JSP or SQL for a code window: [(text, colour), ...]."""
    if line_.strip().startswith(("//", "<%--", "--", "#")):
        return [(line_, C_COM)]
    out = []
    for m in TOKEN.finditer(line_):
        t = m.group(0)
        if t.startswith("//"):
            col = C_COM
        elif t.startswith('"'):
            col = C_STR
        elif t.startswith("@"):
            col = C_ANN
        elif t.startswith("<") and len(t) > 1 and (t[1].isalpha() or t[1] == "/"):
            col = C_ANN
        elif t in KEYWORDS or t in ("SELECT", "FROM", "WHERE", "FOR", "UPDATE", "INSERT", "INTO", "VALUES"):
            col = C_KEY
        elif t[0].isdigit():
            col = C_NUM
        else:
            col = C_DEF
        if out and out[-1][1] == col:
            out[-1] = (out[-1][0] + t, col)
        else:
            out.append((t, col))
    return out or [(" ", C_DEF)]


def code_panel(slide, x, y, w, lines, size=11.5, title=None, lh=1.18, pad=0.26, h=None):
    """A dark code window with traffic dots and a file tab. lines: strings (coloured automatically),
    or lists of (text, colour) runs for terminal output.
    Returns the bottom y."""
    body = len(lines) * size / 72 * lh * 1.2
    head = 0.42
    h = h or head + body + pad * 1.1
    rect(slide, x, y, w, h, fill=CODEBG, radius=min(0.5, 0.12 / min(w, h)), shadow_=True, shalpha=28)
    for i, c in enumerate(["E06C63", "E0B24B", "8FB98A"]):
        oval(slide, x + pad + i * 0.18, y + 0.17, 0.1, c)
    if title:
        text(slide, x + pad + 0.66, y + 0.1, w - 2 * pad - 0.66, 0.26, title, 10.5, "8E9A90", font=MONO,
             anchor=MSO_ANCHOR.MIDDLE)
    tb, tf = _box(slide, x + pad, y + head + pad * 0.3, w - 2 * pad, body + 0.1, MSO_ANCHOR.TOP, wrap=False)
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = lh
        for t, col in (ln if isinstance(ln, list) else highlight(ln)):
            _runs(p, [(t, size, col, False, MONO)])
    return y + h


# ---- motif: soft dots at the edges ------------------------------------------------
_DOTS = [(0.945, 0.05, 0.30, "a"), (0.895, 0.145, 0.15, "s"), (0.975, 0.175, 0.09, "s2"),
         (0.845, 0.055, 0.07, "a2"), (0.045, 0.90, 0.26, "s"), (0.115, 0.80, 0.12, "a"),
         (0.02, 0.75, 0.08, "s2"), (0.55, 0.025, 0.06, "s2"), (0.965, 0.74, 0.14, "s"), (0.30, 0.965, 0.09, "a2")]
_PAL_LIGHT = {"s": "E7E9E4", "s2": "EFE6DA", "a": "D9E3D9", "a2": "E6D9C6"}
_PAL_DARK = {"s": "2B352F", "s2": "39372F", "a": "34473B", "a2": "4A4232"}


def _motif(slide, W, H, dark):
    pal = _PAL_DARK if dark else _PAL_LIGHT
    for fx, fy, r, k in _DOTS:
        oval(slide, fx * W - r, fy * H - r, 2 * r, pal[k])


# ---- icons: the eval 1 set (white PNGs), recoloured on demand ---------------------
def _icon_path(name, color):
    out = os.path.join(HERE, "icons_cache", f"{name}-{color}.png")
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        src = Image.open(os.path.join(HERE, "icons_src", f"{name}-white.png")).convert("RGBA")
        r, g, b = (int(color[i:i + 2], 16) for i in (0, 2, 4))
        Image.merge("RGBA", (*(Image.new("L", src.size, v) for v in (r, g, b)), src.getchannel("A"))).save(out)
    return out


def icon(slide, name, x, y, size, color=INK):
    p = slide.shapes.add_picture(_icon_path(name, color), Inches(x), Inches(y), Inches(size), Inches(size))
    p.shadow.inherit = False
    return p


def icon_chip(slide, name, x, y, d=0.62, fill=SAGE, icol="FFFFFF", ratio=0.5, shadow_=False):
    c = oval(slide, x, y, d, fill)
    if shadow_:
        shadow(c, alpha=16)
    s = d * ratio
    icon(slide, name, x + (d - s) / 2, y + (d - s) / 2, s, icol)
    return c


def eyebrow(slide, x, y, s, color=SAND, size=11.5):
    oval(slide, x, y + 0.04, 0.13, color)
    rich(slide, x + 0.26, y, 10, 0.3, [(s.upper(), size, color, True, BODY, False, 180)])


def flow(slide, steps, x, y, w, color=SAGE, alt=SAND, node=0.66, label=12.5, sub=10.5, rail=SAGE_SOFT, lab_w=None):
    """A row of icon nodes on a rail with arrowheads between them; labels below.
    steps: (icon, title, sub[, fill])"""
    n = len(steps)
    cy = y + node / 2
    fx, lx = x + node / 2, x + w - node / 2
    gap = (lx - fx) / (n - 1)
    rect(slide, fx, cy - 0.045, lx - fx, 0.09, fill=rail, radius=0.5)
    pos = [fx + i * gap for i in range(n)]
    for i in range(n - 1):
        tri_right(slide, (pos[i] + pos[i + 1]) / 2, cy, 0.2, color if i % 2 == 0 else alt)
    lab_w = lab_w or min(2.3, gap - 0.1)
    for i, st in enumerate(steps):
        fill = st[3] if len(st) > 3 else (color if i % 2 == 0 else alt)
        icon_chip(slide, st[0], pos[i] - node / 2, y, node, fill, shadow_=True)
        text(slide, pos[i] - lab_w / 2, y + node + 0.12, lab_w, 0.3, st[1], label, TEXT, True, align=PP_ALIGN.CENTER)
        if st[2]:
            text(slide, pos[i] - lab_w / 2, y + node + 0.43, lab_w, 0.5, st[2], sub, MUTED, font=MONO,
                 align=PP_ALIGN.CENTER, spacing=1.0)
    return pos


def title_block(slide, eyebrow_text, title, lede=None):
    eyebrow(slide, 0.62, 0.46, eyebrow_text)
    text(slide, 0.62, 0.78, 11.3, 0.6, title, 28, TEXT, True)
    if lede:
        text(slide, 0.62, 1.38, 11.3, 0.4, lede, 14, MUTED)


def tree(slide, x, y, root, nodes, size=11, lh=1.25, gap=3, w=7.0):
    """A monospace folder tree with an aligned description column, like `tree` in a terminal.
    nodes: (name, desc, is_folder, children)"""
    rows = []

    def walk(ns, prefix):
        for i, n in enumerate(ns):
            last = i == len(ns) - 1
            rows.append((prefix + ("└── " if last else "├── "), n[0], n[1], n[2]))
            if len(n) > 3 and n[3]:
                walk(n[3], prefix + ("    " if last else "│   "))
    walk(nodes, "")
    col = max(len(p) + len(nm) for p, nm, _, _ in rows) + gap
    tb, tf = _box(slide, x, y, w, 0.4, MSO_ANCHOR.TOP, wrap=False)
    p = tf.paragraphs[0]
    p.line_spacing = lh
    _runs(p, [(root, size, TEXT, True, MONO)])
    for prefix, name, desc, folder in rows:
        p = tf.add_paragraph()
        p.line_spacing = lh
        runs = [(prefix, size, "B3B9B2", False, MONO), (name, size, SAGE_DK if folder else TEXT, folder, MONO)]
        if desc:
            runs.append((" " * (col - len(prefix) - len(name)) + desc, size, "8B948D", False, MONO))
        _runs(p, runs)
    return tb


def notes(slide, s):
    slide.notes_slide.notes_text_frame.text = s
