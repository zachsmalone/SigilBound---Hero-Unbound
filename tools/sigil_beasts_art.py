#!/usr/bin/env python3
"""Original Sigilbound beast sprites, drawn procedurally. No third-party art.

Writes, per beast, into engine/graphics/pokemon/sigil/<name>/:
  anim_front.png (64x128, two frames), back.png (64x64), icon.png (32x64),
  normal.pal, shiny.pal (JASC, 16 colours, index 0 = transparent).
Also writes a preview contact sheet to docs/art/beast_sheet.png.

Style rules: light from the top left, 3 tones per material (light/base/shade),
dark-tinted outline, no black, 15 colours + transparent.
Run: python3 tools/sigil_beasts_art.py
"""
import colorsys, os, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "engine/graphics/pokemon/sigil")
S = 64
YY, XX = np.mgrid[0:S, 0:S]


def hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def snap(c):  # 15-bit
    return tuple((v >> 3) << 3 | (v >> 5) for v in c)


# ---- shapes -------------------------------------------------------------
def ell(cx, cy, rx, ry):
    return ((XX + .5 - cx) / rx) ** 2 + ((YY + .5 - cy) / ry) ** 2 <= 1.0


def rect(x0, y0, x1, y1):
    return (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1)


def poly(pts):
    from PIL import ImageDraw
    im = Image.new("L", (S, S), 0)
    ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=1)
    return np.array(im, bool)


def shift(m, dx, dy):
    o = np.zeros_like(m)
    ys = slice(max(dy, 0), S + min(dy, 0)); yd = slice(max(-dy, 0), S + min(-dy, 0))
    xs = slice(max(dx, 0), S + min(dx, 0)); xd = slice(max(-dx, 0), S + min(-dx, 0))
    o[ys, xs] = m[yd, xd]
    return o


def flipx(m, cx=32):
    return m[:, ::-1] if cx == 32 else m


# ---- renderer -----------------------------------------------------------
class Art:
    def __init__(self, mats, outline):
        self.mats = mats          # name -> (light, base, shade) hex
        self.outline = hx(outline)
        self.parts = []

    def add(self, mat, mask, lit=2, edge=True, flat=False):
        self.parts.append((mat, mask, lit, edge, flat))
        return self

    def pix(self, c, mat="white"):  # single-colour detail parts
        return self

    def render(self):
        img = np.full((S, S, 3), -1, int)
        cover = np.zeros((S, S), bool)
        for mat, m, lit, edge, flat in self.parts:
            L, B, D = [hx(c) for c in self.mats[mat]]
            col = np.zeros((S, S, 3), int)
            col[:] = B
            if not flat:
                shade = m & ~shift(m, -lit, -lit)       # bottom-right rim
                light = m & ~shift(m, lit, lit) & ~shade  # top-left rim
                col[light] = L
                col[shade] = D
            img[m] = col[m]
            if edge:
                rim = m & ~(shift(m, 1, 0) & shift(m, -1, 0) & shift(m, 0, 1) & shift(m, 0, -1))
                touch = rim & (shift(cover, 1, 0) | shift(cover, -1, 0) | shift(cover, 0, 1) | shift(cover, 0, -1))
                # inner contour only where this part overlaps something already drawn
                inner = m & ~shift(m, -1, 0)  # keep the ring one pixel thin on one side
                ring = touch & cover
                img[ring] = self.outline
            cover |= m
        out = np.zeros((S, S), bool) | cover
        nb = shift(cover, 1, 0) | shift(cover, -1, 0) | shift(cover, 0, 1) | shift(cover, 0, -1)
        edge_px = nb & ~cover
        img[edge_px] = self.outline
        return img


def eye(a, cx, cy, w=3, h=4, glow=None):
    a.add("ink", rect(cx, cy, cx + w, cy + h), flat=True, edge=False)
    a.add("white", rect(cx, cy, cx + 1, cy + 1), flat=True, edge=False)


# Shared neutral ramps
INK = ("#2a2030", "#2a2030", "#2a2030")
WHITE = ("#fcfcfc", "#fcfcfc", "#fcfcfc")


def base_mats(**kw):
    m = {"ink": INK, "white": WHITE}
    m.update(kw)
    return m


# ---- creatures ----------------------------------------------------------
# Each builder returns an Art for view in ("front","back").
def emberkit(v):
    a = Art(base_mats(fur=("#f8b058", "#e0782c", "#a84420"), cream=("#fff0d0", "#f0d098", "#c89c68"),
                      flame=("#fff088", "#f8a830", "#d8502c")), "#3a1c1c")
    # tail with flame
    a.add("fur", poly([(40, 44), (50, 40), (56, 32), (58, 40), (52, 50), (42, 52)]))
    a.add("flame", poly([(52, 26), (58, 14), (60, 28), (63, 24), (60, 38), (54, 38)]), lit=2)
    a.add("fur", ell(30, 44, 15, 12))
    if v == "front":
        a.add("cream", ell(30, 48, 9, 8), lit=2)
    a.add("fur", rect(17, 50, 25, 58)); a.add("fur", rect(35, 50, 43, 58))
    a.add("cream", rect(16, 56, 26, 60), lit=1); a.add("cream", rect(34, 56, 44, 60), lit=1)
    a.add("fur", ell(30, 26, 14, 12))
    a.add("fur", poly([(16, 20), (18, 4), (27, 16)])); a.add("fur", poly([(44, 20), (42, 4), (33, 16)]))
    a.add("flame", poly([(19, 16), (19, 9), (24, 15)]), lit=1, edge=False)
    a.add("flame", poly([(41, 16), (41, 9), (36, 15)]), lit=1, edge=False)
    if v == "front":
        a.add("cream", ell(30, 31, 8, 5), lit=1)
        eye(a, 22, 24); eye(a, 37, 24)
        a.add("ink", rect(29, 28, 32, 30), flat=True, edge=False)
    return a


def tidepup(v):
    a = Art(base_mats(skin=("#78c8f0", "#3c8cd8", "#2c54a8"), belly=("#f4fcff", "#c8e8f4", "#88b8d8"),
                      fin=("#a8e8e0", "#58b8c0", "#38808c")), "#142c4c")
    a.add("fin", poly([(46, 44), (60, 38), (62, 52), (50, 54)]))
    a.add("skin", ell(32, 42, 20, 16))
    if v == "front":
        a.add("belly", ell(32, 48, 12, 9), lit=2)
    a.add("fin", poly([(10, 44), (2, 52), (14, 56)])); a.add("fin", poly([(54, 44), (62, 52), (50, 56)]))
    a.add("skin", ell(32, 24, 16, 14))
    a.add("fin", poly([(14, 22), (4, 12), (8, 26)])); a.add("fin", poly([(50, 22), (60, 12), (56, 26)]))
    if v == "front":
        a.add("belly", ell(32, 29, 9, 6), lit=1)
        eye(a, 21, 22, 3, 5); eye(a, 40, 22, 3, 5)
        a.add("ink", rect(30, 27, 34, 29), flat=True, edge=False)
        a.add("white", rect(12, 30, 18, 31), flat=True, edge=False); a.add("white", rect(46, 30, 52, 31), flat=True, edge=False)
    return a


def seedrake(v):
    a = Art(base_mats(skin=("#a8e060", "#58b040", "#2c7838"), belly=("#fff4b8", "#e8d880", "#b8a050"),
                      leaf=("#d0f070", "#80cc38", "#3c8c2c")), "#16301c")
    a.add("skin", poly([(42, 50), (60, 54), (62, 44), (54, 42)]))
    a.add("leaf", ell(61, 42, 3, 4), lit=1)
    a.add("skin", ell(30, 42, 14, 15))
    if v == "front":
        a.add("belly", ell(30, 46, 8, 11), lit=2)
    a.add("skin", rect(18, 52, 26, 60)); a.add("skin", rect(35, 52, 43, 60))
    a.add("skin", poly([(18, 36), (4, 24), (6, 42), (16, 46)]))
    a.add("skin", poly([(42, 36), (56, 24), (54, 42), (44, 46)]))
    a.add("skin", ell(30, 22, 13, 12))
    a.add("skin", ell(30, 28, 8, 6), lit=1)
    a.add("leaf", poly([(30, 12), (22, 0), (30, 4), (38, 0)]), lit=1)
    a.add("leaf", poly([(30, 12), (36, 2), (32, 12)]), lit=1, edge=False)
    if v == "front":
        eye(a, 22, 20, 3, 4); eye(a, 36, 20, 3, 4)
        a.add("ink", rect(27, 29, 33, 30), flat=True, edge=False)
    return a


def burrowbun(v):
    a = Art(base_mats(fur=("#d8a870", "#a87040", "#74481f"), cream=("#fff4e0", "#f0d8b0", "#c8a478"),
                      nose=("#f8b0b0", "#e88890", "#b05868")), "#32200f")
    a.add("fur", ell(18, 18, 5, 14)); a.add("fur", ell(42, 18, 5, 14))
    a.add("nose", ell(18, 18, 2, 10), flat=True, edge=False); a.add("nose", ell(42, 18, 2, 10), flat=True, edge=False)
    a.add("fur", ell(30, 46, 17, 14))
    if v == "front":
        a.add("cream", ell(30, 50, 10, 9), lit=2)
    else:
        a.add("cream", ell(30, 52, 6, 6), lit=2)  # fluffy tail from behind
    a.add("fur", ell(14, 58, 6, 4)); a.add("fur", ell(46, 58, 6, 4))
    a.add("fur", ell(30, 30, 15, 12))
    if v == "front":
        a.add("cream", ell(30, 35, 9, 6), lit=1)
        eye(a, 21, 27); eye(a, 37, 27)
        a.add("nose", rect(28, 31, 32, 33), flat=True, edge=False)
        a.add("ink", rect(30, 33, 31, 36), flat=True, edge=False)
    return a


def chirpwing(v):
    a = Art(base_mats(feather=("#9cc8f8", "#5c90e0", "#3c58a8"), belly=("#fffce8", "#f4e8c0", "#c8b888"),
                      beak=("#ffe890", "#f8b838", "#c07818")), "#1c2850")
    a.add("feather", poly([(24, 50), (18, 62), (30, 58), (36, 62), (40, 50)]))
    a.add("feather", ell(32, 38, 18, 18))
    if v == "front":
        a.add("belly", ell(32, 44, 11, 12), lit=2)
    a.add("feather", poly([(15, 32), (2, 40), (4, 52), (18, 50)]))
    a.add("feather", poly([(49, 32), (62, 40), (60, 52), (46, 50)]))
    a.add("beak", rect(26, 60, 29, 63), flat=True, edge=False); a.add("beak", rect(36, 60, 39, 63), flat=True, edge=False)
    a.add("feather", ell(32, 20, 13, 12))
    a.add("feather", poly([(26, 10), (32, 0), (38, 10)]), lit=1)
    if v == "front":
        a.add("beak", poly([(27, 24), (37, 24), (32, 32)]), lit=1)
        eye(a, 21, 18, 3, 4); eye(a, 40, 18, 3, 4)
    return a


def slimeling(v):
    a = Art(base_mats(gel=("#b8f080", "#70c850", "#3c8c3c"), core=("#f8f8a0", "#e0e060", "#a8a838")), "#183018")
    a.add("gel", poly([(8, 56), (10, 40), (20, 26), (32, 22), (44, 26), (54, 40), (56, 56), (48, 60), (16, 60)]))
    a.add("gel", ell(32, 44, 22, 16))
    a.add("gel", ell(10, 58, 5, 4)); a.add("gel", ell(54, 58, 5, 4))
    a.add("gel", poly([(30, 56), (34, 56), (33, 63), (31, 63)]), edge=False)
    a.add("gel", poly([(32, 12), (38, 22), (26, 22)]))
    a.add("white", rect(16, 32, 21, 34), flat=True, edge=False); a.add("white", rect(16, 34, 18, 38), flat=True, edge=False)
    if v == "front":
        eye(a, 22, 40, 4, 6); eye(a, 38, 40, 4, 6)
        a.add("ink", rect(29, 50, 36, 52), flat=True, edge=False)
    else:
        a.add("core", ell(32, 44, 6, 6), lit=2)
    return a


def lumifly(v):
    a = Art(base_mats(wing=("#f4fcff", "#c8e4f4", "#98b8d4"), body=("#7c5c8c", "#4c3c64", "#2c2444"),
                      glow=("#fffcb0", "#f8e050", "#e0982c")), "#1c1428")
    a.add("wing", ell(14, 28, 12, 16), flat=True); a.add("wing", ell(50, 28, 12, 16), flat=True)
    a.add("wing", ell(16, 44, 8, 8), flat=True); a.add("wing", ell(48, 44, 8, 8), flat=True)
    a.add("glow", ell(32, 48, 11, 13), lit=3)
    a.add("body", rect(20, 36, 44, 40), edge=False)
    a.add("body", ell(32, 34, 10, 9))
    a.add("body", ell(32, 20, 11, 9))
    a.add("body", poly([(24, 14), (20, 2), (26, 12)]), edge=False); a.add("body", poly([(40, 14), (44, 2), (38, 12)]), edge=False)
    a.add("glow", ell(20, 2, 2, 2), lit=1, edge=False); a.add("glow", ell(44, 2, 2, 2), lit=1, edge=False)
    if v == "front":
        a.add("glow", rect(24, 17, 29, 23), flat=True, edge=False); a.add("glow", rect(35, 17, 40, 23), flat=True, edge=False)
        a.add("ink", rect(26, 18, 28, 22), flat=True, edge=False); a.add("ink", rect(37, 18, 39, 22), flat=True, edge=False)
    return a


def ripplet(v):
    a = Art(base_mats(skin=("#90e0f8", "#44a8e8", "#2c6cb8"), fin=("#d0f8fc", "#88d4ec", "#58a0c8"),
                      belly=("#fcfcff", "#d8ecf8", "#a0c0e0")), "#142a50")
    a.add("fin", poly([(26, 46), (14, 60), (20, 62), (32, 54), (44, 62), (50, 60), (38, 46)]))
    a.add("skin", poly([(32, 6), (46, 26), (50, 44), (32, 54), (14, 44), (18, 26)]))
    a.add("skin", ell(32, 36, 19, 18))
    a.add("fin", poly([(14, 40), (3, 34), (8, 48)])); a.add("fin", poly([(50, 40), (61, 34), (56, 48)]))
    if v == "front":
        a.add("belly", ell(32, 44, 10, 9), lit=2)
        eye(a, 20, 26, 4, 6); eye(a, 39, 26, 4, 6)
        a.add("ink", rect(28, 36, 36, 37), flat=True, edge=False)
    return a


def grubgob(v):
    a = Art(base_mats(skin=("#b8d870", "#7ca848", "#48702c"), cloth=("#d8a060", "#a8683c", "#704024"),
                      bone=("#fff8e0", "#e8dcb0", "#b0a478")), "#242c10")
    a.add("cloth", ell(32, 46, 18, 14))
    a.add("skin", ell(32, 46, 12, 8), lit=2)
    a.add("skin", rect(18, 54, 28, 62)); a.add("skin", rect(36, 54, 46, 62))
    a.add("skin", ell(10, 44, 8, 11)); a.add("skin", ell(54, 44, 8, 11))     # arms
    a.add("skin", ell(8, 52, 7, 6)); a.add("skin", ell(56, 52, 7, 6))        # fists
    a.add("skin", ell(32, 26, 15, 13))
    a.add("skin", poly([(18, 22), (4, 14), (16, 30)])); a.add("skin", poly([(46, 22), (60, 14), (48, 30)]))
    a.add("cloth", rect(18, 14, 46, 18), lit=1)
    if v == "front":
        eye(a, 22, 22, 3, 4); eye(a, 38, 22, 3, 4)
        a.add("ink", rect(24, 31, 40, 34), flat=True, edge=False)
        a.add("bone", rect(26, 31, 29, 33), flat=True, edge=False); a.add("bone", rect(35, 31, 38, 33), flat=True, edge=False)
    return a


def wispet(v):
    a = Art(base_mats(wisp=("#d8a8f8", "#9460d0", "#5c3a98"), flame=("#fcf0ff", "#f0a8f4", "#c868d0"),
                      glow=("#fffcb0", "#f8e050", "#e0982c")), "#201040")
    a.add("wisp", poly([(32, 62), (22, 52), (26, 40), (18, 28), (32, 4), (46, 28), (38, 40), (42, 52)]))
    a.add("wisp", ell(32, 34, 15, 18))
    a.add("wisp", poly([(46, 20), (58, 12), (56, 24), (48, 30)]))     # tail curl
    a.add("flame", ell(32, 36, 9, 10), lit=2, edge=False)
    a.add("wisp", ell(14, 38, 5, 4)); a.add("wisp", ell(50, 38, 5, 4))
    if v == "front":
        a.add("ink", rect(22, 26, 27, 32), flat=True, edge=False); a.add("ink", rect(37, 26, 42, 32), flat=True, edge=False)
        a.add("glow", rect(23, 27, 26, 31), flat=True, edge=False); a.add("glow", rect(38, 27, 41, 31), flat=True, edge=False)
        a.add("ink", rect(24, 28, 26, 30), flat=True, edge=False); a.add("ink", rect(39, 28, 41, 30), flat=True, edge=False)
        a.add("ink", rect(29, 36, 35, 38), flat=True, edge=False)
    return a


def pixling(v):
    a = Art(base_mats(skin=("#fff0e4", "#f8d4c0", "#d0a090"), hair=("#f8a0d0", "#e060a8", "#a03c78"),
                      dress=("#c8a8f8", "#8c68d8", "#5c40a0"), wing=("#e0fcff", "#a8e4f4", "#78b4d0")), "#3c1c48")
    a.add("wing", poly([(24, 36), (2, 18), (4, 40), (22, 46)]), flat=True)
    a.add("wing", poly([(40, 36), (62, 18), (60, 40), (42, 46)]), flat=True)
    a.add("dress", poly([(22, 60), (24, 38), (40, 38), (42, 60)]))
    a.add("skin", rect(25, 58, 30, 63)); a.add("skin", rect(34, 58, 39, 63))
    a.add("skin", ell(20, 46, 3, 5)); a.add("skin", ell(44, 46, 3, 5))
    a.add("hair", ell(32, 22, 17, 17))
    a.add("hair", poly([(15, 28), (10, 44), (20, 38)])); a.add("hair", poly([(49, 28), (54, 44), (44, 38)]))
    if v == "front":
        a.add("skin", ell(32, 27, 12, 11))
        a.add("hair", poly([(20, 18), (32, 12), (44, 18), (32, 22)]), lit=1, edge=False)
        eye(a, 25, 26, 3, 4); eye(a, 36, 26, 3, 4)
        a.add("dress", rect(30, 34, 34, 35), flat=True, edge=False)
    a.add("dress", poly([(32, 0), (38, 8), (32, 6), (26, 8)]), lit=1)
    return a


def fernfawn(v):
    a = Art(base_mats(fur=("#e8c888", "#c09050", "#865c2c"), fern=("#c8f078", "#6cc448", "#2c8040"),
                      cream=("#fff8e4", "#f0e0b8", "#c4b080")), "#2c1c0c")
    a.add("fur", ell(30, 46, 17, 11))
    a.add("cream", ell(30, 50, 10, 6), lit=2)
    for x in (16, 24, 38, 46):
        a.add("fur", rect(x - 2, 52, x + 3, 62))
    a.add("fur", ell(50, 40, 5, 4))
    a.add("fur", poly([(24, 38), (28, 20), (38, 20), (42, 38)]))
    a.add("fur", ell(32, 20, 11, 10))
    a.add("fur", poly([(18, 14), (10, 8), (20, 22)])); a.add("fur", poly([(46, 14), (54, 8), (44, 22)]))
    a.add("fern", poly([(24, 10), (14, 0), (22, 6)]), lit=1); a.add("fern", poly([(24, 10), (8, 8), (18, 12)]), lit=1)
    a.add("fern", poly([(40, 10), (50, 0), (42, 6)]), lit=1); a.add("fern", poly([(40, 10), (56, 8), (46, 12)]), lit=1)
    a.add("cream", rect(20, 40, 22, 42), flat=True, edge=False); a.add("cream", rect(40, 44, 42, 46), flat=True, edge=False)
    if v == "front":
        a.add("cream", ell(32, 25, 6, 4), lit=1)
        eye(a, 24, 17, 3, 4); eye(a, 37, 17, 3, 4)
        a.add("ink", rect(30, 24, 33, 26), flat=True, edge=False)
    return a


def ashpup(v):
    a = Art(base_mats(fur=("#8c8c9c", "#58586c", "#383848"), ember=("#fff088", "#f8982c", "#d0442c"),
                      ash=("#e0e0e8", "#b4b4c4", "#80809c")), "#14141c")
    a.add("fur", poly([(44, 44), (56, 30), (62, 36), (52, 54)]))
    a.add("ember", ell(60, 32, 3, 4), lit=1)
    a.add("fur", ell(30, 44, 16, 13))
    a.add("ember", poly([(20, 36), (28, 32), (26, 40), (22, 42)]), lit=1, edge=False)
    a.add("ember", poly([(34, 34), (42, 38), (36, 42)]), lit=1, edge=False)
    a.add("fur", rect(17, 52, 25, 62)); a.add("fur", rect(36, 52, 44, 62))
    a.add("ash", rect(16, 59, 26, 62), lit=1); a.add("ash", rect(35, 59, 45, 62), lit=1)
    a.add("fur", ell(30, 24, 13, 12))
    a.add("fur", poly([(18, 18), (14, 2), (26, 12)])); a.add("fur", poly([(42, 18), (46, 2), (34, 12)]))
    if v == "front":
        a.add("ash", ell(30, 30, 8, 5), lit=1)
        a.add("ember", rect(21, 20, 26, 24), flat=True, edge=False); a.add("ember", rect(34, 20, 39, 24), flat=True, edge=False)
        a.add("ink", rect(23, 21, 25, 24), flat=True, edge=False); a.add("ink", rect(36, 21, 38, 24), flat=True, edge=False)
        a.add("ink", rect(28, 28, 32, 30), flat=True, edge=False)
    return a


def delvemole(v):
    a = Art(base_mats(fur=("#b8a090", "#806c60", "#544440"), claw=("#fffce8", "#e8dcb8", "#b0a078"),
                      nose=("#ffc0c0", "#f08c98", "#b85c68"), dirt=("#c89868", "#946838", "#604020")), "#201814")
    a.add("dirt", ell(32, 62, 28, 6), lit=1)
    a.add("fur", ell(32, 44, 20, 17))
    a.add("fur", ell(32, 24, 13, 12))
    a.add("fur", ell(12, 46, 8, 12)); a.add("fur", ell(52, 46, 8, 12))
    a.add("claw", poly([(4, 54), (8, 62), (12, 54)]), lit=1); a.add("claw", poly([(10, 56), (14, 63), (18, 56)]), lit=1)
    a.add("claw", poly([(60, 54), (56, 62), (52, 54)]), lit=1); a.add("claw", poly([(54, 56), (50, 63), (46, 56)]), lit=1)
    if v == "front":
        a.add("nose", ell(32, 32, 7, 5), lit=1)
        a.add("ink", rect(25, 20, 27, 22), flat=True, edge=False); a.add("ink", rect(37, 20, 39, 22), flat=True, edge=False)
        a.add("white", rect(25, 20, 26, 21), flat=True, edge=False); a.add("white", rect(37, 20, 38, 21), flat=True, edge=False)
        a.add("ink", rect(30, 36, 34, 37), flat=True, edge=False)
    return a


def pebbrute(v):
    a = Art(base_mats(rock=("#c8c8d4", "#8c8c9c", "#5c5c70"), moss=("#a8e068", "#5ca040", "#346428"),
                      crack=("#40404c", "#40404c", "#40404c")), "#20202c")
    a.add("rock", ell(32, 44, 20, 16))
    a.add("rock", rect(16, 54, 28, 63)); a.add("rock", rect(36, 54, 48, 63))
    a.add("rock", ell(10, 40, 9, 12)); a.add("rock", ell(54, 40, 9, 12))
    a.add("rock", ell(9, 52, 8, 7)); a.add("rock", ell(55, 52, 8, 7))
    a.add("rock", poly([(18, 28), (24, 14), (40, 14), (46, 28), (46, 38), (18, 38)]))
    a.add("rock", poly([(26, 14), (32, 4), (38, 14)]), lit=1)
    a.add("moss", ell(30, 12, 9, 4), lit=1)
    a.add("moss", ell(48, 36, 4, 3), lit=1)
    if v == "front":
        a.add("white", rect(22, 22, 28, 27), flat=True, edge=False); a.add("white", rect(36, 22, 42, 27), flat=True, edge=False)
        a.add("ink", rect(24, 23, 27, 27), flat=True, edge=False); a.add("ink", rect(37, 23, 40, 27), flat=True, edge=False)
        a.add("ink", rect(26, 32, 38, 34), flat=True, edge=False)
        a.add("crack", poly([(30, 40), (34, 40), (32, 50)]), flat=True, edge=False)
    return a


BEASTS = [emberkit, tidepup, seedrake, burrowbun, chirpwing, slimeling, lumifly, ripplet,
          grubgob, wispet, pixling, fernfawn, ashpup, delvemole, pebbrute]
ICON_PALS = [  # engine icon palettes 0..2 (r,g,b), index 0 transparent
    "98 156 131;131 131 115;189 189 189;255 255 255;189 164 65;246 246 41;213 98 65;246 148 41;139 123 255;98 74 205;238 115 156;255 180 164;164 197 255;106 172 156;98 98 90;65 65 65",
    "98 156 131;115 115 115;189 189 189;255 255 255;123 156 74;156 205 74;148 246 74;238 115 156;246 148 246;189 164 90;246 230 41;246 246 172;213 213 106;230 74 41;98 98 90;65 65 65",
    "98 156 131;123 123 123;189 189 180;255 255 255;115 115 205;164 172 246;180 131 90;238 197 139;197 172 41;246 246 41;246 98 82;148 123 205;197 164 205;189 41 156;98 98 90;65 65 65"]
ICON_PALS = [[tuple(int(x) for x in c.split()) for c in p.split(";")] for p in ICON_PALS]


def to_indexed(rgb, palette=None):
    """rgb (S,S,3) with -1 for transparent. Returns P image with index 0 transparent."""
    cols = {}
    h, w = rgb.shape[:2]
    idx = np.zeros((h, w), np.uint8)
    pal = [(255, 0, 255)] if palette is None else list(palette)
    for y in range(h):
        for x in range(w):
            c = tuple(int(v) for v in rgb[y, x])
            if c[0] < 0:
                continue
            c = snap(c)
            if palette is None:
                if c not in cols:
                    cols[c] = len(pal); pal.append(c)
                    if len(pal) > 16:
                        raise SystemExit("palette overflow")
                idx[y, x] = cols[c]
            else:
                idx[y, x] = min(range(1, 16), key=lambda i: sum((a - b) ** 2 for a, b in zip(pal[i], c)))
    pal += [(255, 0, 255)] * (16 - len(pal)) if palette is None else []
    im = Image.fromarray(idx, "P")
    flat = [v for c in pal for v in c] + [0] * (768 - 48)
    im.putpalette(flat)
    im.info["transparency"] = 0
    return im, pal


def shiny_pal(pal):
    out = [pal[0]]
    for r, g, b in pal[1:]:
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s > 0.15:
            h = (h + 0.33) % 1.0
        out.append(snap(tuple(int(c * 255) for c in colorsys.hsv_to_rgb(h, s, v))))
    return out


def write_pal(path, pal):
    with open(path, "w", newline="") as f:
        f.write("JASC-PAL\r\n0100\r\n16\r\n" + "".join("%d %d %d\r\n" % c for c in pal))


def icon_from(front_rgb):
    mask = front_rgb[..., 0] >= 0
    ys, xs = np.where(mask)
    crop = front_rgb[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    ch, cw = crop.shape[:2]
    sc = min(28 / cw, 28 / ch)
    nh, nw = max(1, round(ch * sc)), max(1, round(cw * sc))
    # nearest-neighbour resample of the RGB crop
    yi = (np.arange(nh) / sc).astype(int).clip(0, ch - 1)
    xi = (np.arange(nw) / sc).astype(int).clip(0, cw - 1)
    small = crop[yi][:, xi]
    best = None
    for pi, pal in enumerate(ICON_PALS):
        err = 0
        for c in small.reshape(-1, 3):
            if c[0] < 0: continue
            err += min(sum((a - b) ** 2 for a, b in zip(pal[i], c)) for i in range(1, 16))
        if best is None or err < best[0]:
            best = (err, pi)
    pi = best[1]
    frames = []
    for dy in (0, -2):
        can = np.full((32, 32, 3), -1, int)
        oy = 31 - nh + dy; ox = (32 - nw) // 2
        can[max(oy, 0):max(oy, 0) + nh, ox:ox + nw] = small[(max(oy, 0) - oy):, :][:32 - max(oy, 0)] if oy < 0 else small
        frames.append(can)
    sheet = np.concatenate(frames, 0)
    # outline pass in palette: leave as is
    im, _ = to_indexed(sheet, ICON_PALS[pi])
    return im, pi


def main():
    os.makedirs(os.path.join(ROOT, "docs/art"), exist_ok=True)
    sheet = Image.new("RGB", (4 * 140, 4 * 140), (150, 190, 170))
    icon_idx = {}
    for n, fn in enumerate(BEASTS):
        name = fn.__name__
        d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
        front = fn("front").render(); back = fn("back").render()
        f_im, pal = to_indexed(front)
        # frame 2: one-pixel downward squash for a tiny idle bob
        f2 = np.full_like(front, -1); f2[1:] = front[:-1]
        f2[0] = -1
        f2_im, _ = to_indexed(f2, pal)  # palette-matched
        stack = Image.new("P", (64, 128)); stack.putpalette(f_im.getpalette())
        stack.paste(f_im, (0, 0)); stack.paste(f2_im, (0, 64)); stack.info["transparency"] = 0
        stack.save(os.path.join(d, "anim_front.png"), transparency=0)
        b_im, _ = to_indexed(back, pal)
        b_im.save(os.path.join(d, "back.png"), transparency=0)
        i_im, pi = icon_from(front); i_im.save(os.path.join(d, "icon.png"), transparency=0)
        icon_idx[name] = pi
        write_pal(os.path.join(d, "normal.pal"), pal)
        write_pal(os.path.join(d, "shiny.pal"), shiny_pal(pal))
        # preview
        col, row = n % 4, n // 4
        prev = lambda a: Image.fromarray(np.where(a < 0, np.array([150, 190, 170]), a).astype(np.uint8)).resize((128, 128), Image.NEAREST)
        sheet.paste(prev(front), (col * 140 + 6, row * 140 + 6))
    sheet.save(os.path.join(ROOT, "docs/art/beast_sheet.png"))
    sheet2 = Image.new("RGB", (4 * 140, 4 * 140), (150, 190, 170))
    for n, fn in enumerate(BEASTS):
        d = os.path.join(OUT, fn.__name__)
        col, row = n % 4, n // 4
        b = Image.open(os.path.join(d, "back.png")).convert("RGBA")
        i = Image.open(os.path.join(d, "icon.png")).convert("RGBA").crop((0, 0, 32, 32)).resize((64, 64), Image.NEAREST)
        bg = Image.new("RGBA", (128, 128), (150, 190, 170, 255)); bb = b.resize((128, 128), Image.NEAREST)
        sheet2.paste(Image.alpha_composite(bg, bb).convert("RGB"), (col * 140 + 6, row * 140 + 6))
        sheet2.paste(i.convert("RGB").resize((64, 64)), (col * 140 + 70, row * 140 + 70)) if False else None
        ic = Image.alpha_composite(Image.new("RGBA", (64, 64), (150, 190, 170, 255)), i)
        sheet2.paste(ic.convert("RGB"), (col * 140 + 72, row * 140 + 72))
    sheet2.save(os.path.join(ROOT, "docs/art/beast_sheet_back_icon.png"))
    with open(os.path.join(OUT, "icon_pal_index.txt"), "w") as f:
        for k, v in icon_idx.items(): f.write("%s %d\n" % (k, v))
    print("ok", icon_idx)


if __name__ == "__main__":
    main()
