#!/usr/bin/env python3
"""The Meridian Gazette -- front page for Saturday, 5 December 2026.

Generates a deterministic 1024x1024 PNG newspaper front page using only
the Python 3 standard library (zlib + struct for the PNG encoder, and a
hand-drawn 5x7 bitmap font defined below). No network, no clock, no
randomness: two runs produce byte-identical output.

Run:  python3 main.py
Out:  /output/entry.png
"""

import os
import struct
import zlib

# ---------------------------------------------------------------------------
# Palette: classic newsprint -- warm paper, near-black ink, one brick-red
# accent for the masthead rule and kickers.
# ---------------------------------------------------------------------------
PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (158, 32, 24)
GREY = (96, 92, 84)

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, written as strings of
# '0' (paper) and '1' (ink). Lowercase letters sit on the x-height rows
# with descenders where needed; digits and punctuation included.
# ---------------------------------------------------------------------------
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "00000", "01110", "10001", "10001", "01111", "01100"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11110", "01000", "01000", "01001", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "01110", "00000", "01110", "00000", "00000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '\u2019': ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '\u2014': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '\u2013': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
}

# Character advance in font units: 5 px glyph + 1 px gap.
ADVANCE = 6
GLYPH_H = 7

# ---------------------------------------------------------------------------
# Canvas: a flat RGB buffer, 1024 x 1024.
# ---------------------------------------------------------------------------
W, H = 1024, 1024


class Canvas:
    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)


# ---------------------------------------------------------------------------
# Text: measure, draw, and word-wrap with the bitmap font.
# ---------------------------------------------------------------------------
def text_width(text, scale):
    return len(text) * ADVANCE * scale - scale


def draw_text(cv, x, y, text, scale, color=INK):
    """Draw text at top-left (x, y); returns the x just past the text."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(GLYPH_H):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    cv.rect(cx + col * scale, y + row * scale,
                            scale, scale, color)
        cx += ADVANCE * scale
    return cx


def draw_text_centered(cv, cx, y, text, scale, color=INK):
    draw_text(cv, cx - text_width(text, scale) // 2, y, text, scale, color)


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split(' ')
    lines, cur = [], ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_paragraph(cv, x, y, text, max_width, scale, color=INK,
                   line_gap=None):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    if line_gap is None:
        line_gap = scale * 3
    for line in wrap_text(text, max_width, scale):
        draw_text(cv, x, y, line, scale, color)
        y += GLYPH_H * scale + line_gap
    return y


# ---------------------------------------------------------------------------
# PNG encoder: 8-bit RGB, no ancillary chunks, fully deterministic.
# ---------------------------------------------------------------------------
def _chunk(kind, data):
    out = struct.pack('>I', len(data)) + kind + data
    return out + struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)


def encode_png(cv):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        start = y * W * 3
        raw += cv.px[start:start + W * 3]
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n'
            + _chunk(b'IHDR', ihdr)
            + _chunk(b'IDAT', zlib.compress(bytes(raw), 9))
            + _chunk(b'IEND', b''))


# ---------------------------------------------------------------------------
# Stories: world news for Saturday, 5 December 2026, from reporting
# available in the first hours of the day (late 4 Dec / early 5 Dec UTC).
# ---------------------------------------------------------------------------
MASTHEAD = "THE MERIDIAN GAZETTE"
DATE_LINE = "SATURDAY, 5 DECEMBER 2026"

MAIN_KICKER = "WORLD MARKETS"
MAIN_HEADLINE = ["BITCOIN CRASHES", "BELOW $50,000"]
MAIN_BODY = (
    "Bitcoin fell below $50,000 early on Saturday as mounting worries "
    "over encryption security rattled crypto markets and pushed investor "
    "fear to a record low. Traders now watch whether the sell-off spreads "
    "to wider markets in the days ahead."
)

STORIES = [
    ("RUSSIA",
     "BLAST KILLS FIVE AT",
     "RUSSIA'S NUCLEAR CENTRE",
     "Five people died after an emergency triggered a fire at Russia's "
     "main nuclear research centre in Sarov. Officials said radiation "
     "levels were normal and there was no threat to the public."),
    ("MIDDLE EAST",
     "TANKERS HIT BY MINES",
     "IN STRAIT OF HORMUZ",
     "Iran said three tankers caught fire and exploded after striking "
     "mines in the Strait of Hormuz, the vital oil waterway. The blasts "
     "raised fresh fears for global energy supplies."),
    ("ASIA",
     "KIM WRAPS UP RARE",
     "STATE VISIT TO CHINA",
     "North Korean leader Kim Jong Un concluded his state visit to China "
     "after meeting President Xi Jinping, capping days of talks on ties "
     "between the two neighbours."),
    ("MIDDLE EAST",
     "RAINS FLOOD CAMPS",
     "IN GAZA",
     "Torrential winter rains flooded displacement camps in Gaza, "
     "worsening conditions for families already living in tents as aid "
     "agencies warned of a deepening humanitarian crisis."),
]

BOTTOM_KICKER = "UNITED NATIONS"
BOTTOM_HEADLINE = "UN SEEKS $2.8 BILLION TO FIGHT HUNGER"
BOTTOM_BODY = (
    "The United Nations appealed for $2.8 billion in humanitarian aid to "
    "tackle hunger and the risk of famine in the Horn of Africa."
)

FOOTER = "THE MERIDIAN GAZETTE  -  WORLD EDITION  -  PRICE: ONE STORY AT A TIME"


# ---------------------------------------------------------------------------
# Layout: classic broadsheet front page, flowing top to bottom with a
# cursor so nothing can overflow the page. Content width 944 px.
# ---------------------------------------------------------------------------
MARGIN = 40
CONTENT_W = W - 2 * MARGIN


def rule_pair(cv, y):
    """Thick rule over a thin rule, the newspaper standard."""
    cv.hline(MARGIN, y, CONTENT_W, INK, 4)
    cv.hline(MARGIN, y + 8, CONTENT_W, INK, 1)
    return y + 16


def draw_story(cv, x, y, width, kicker, head_lines, body, head_scale=3):
    """One boxed story: red kicker, headline lines, wrapped body."""
    draw_text(cv, x, y, kicker, 2, RED)
    y += GLYPH_H * 2 + 8
    for line in head_lines:
        draw_text(cv, x, y, line, head_scale, INK)
        y += GLYPH_H * head_scale + 6
    y += 2
    y = draw_paragraph(cv, x, y, body, width, 2, INK)
    return y


def build_page():
    cv = Canvas()

    # Double outer border.
    cv.rect(14, 14, W - 28, 3, INK)
    cv.rect(14, H - 17, W - 28, 3, INK)
    cv.rect(14, 14, 3, H - 28, INK)
    cv.rect(W - 17, 14, 3, H - 28, INK)
    cv.rect(24, 24, W - 48, 1, INK)
    cv.rect(24, H - 25, W - 48, 1, INK)
    cv.rect(24, 24, 1, H - 48, INK)
    cv.rect(W - 25, 24, 1, H - 48, INK)

    y = 44
    # Masthead.
    draw_text_centered(cv, W // 2, y, MASTHEAD, 7, INK)
    y += GLYPH_H * 7 + 12
    y = rule_pair(cv, y)

    # Dateline strip: edition left, date centre, volume right.
    draw_text(cv, MARGIN, y, "WORLD EDITION", 2, GREY)
    draw_text_centered(cv, W // 2, y, DATE_LINE, 2, INK)
    right = "VOL. I - NO. 1"
    draw_text(cv, W - MARGIN - text_width(right, 2), y, right, 2, GREY)
    y += GLYPH_H * 2 + 10
    y = rule_pair(cv, y)

    # Lead story: red kicker, two-line headline, wrapped summary.
    draw_text_centered(cv, W // 2, y, MAIN_KICKER, 2, RED)
    y += GLYPH_H * 2 + 10
    for line in MAIN_HEADLINE:
        draw_text_centered(cv, W // 2, y, line, 6, INK)
        y += GLYPH_H * 6 + 8
    y += 4
    y = draw_paragraph(cv, MARGIN + 30, y, MAIN_BODY, CONTENT_W - 60, 2, INK)
    y += 6
    y = rule_pair(cv, y)

    # Two-column grid of four stories.
    col_w = (CONTENT_W - 40) // 2
    left_x, right_x = MARGIN, MARGIN + col_w + 40
    mid_x = MARGIN + col_w + 20
    row1_y = y
    end_l = draw_story(cv, left_x, row1_y, col_w,
                       STORIES[0][0], STORIES[0][1:3], STORIES[0][3])
    end_r = draw_story(cv, right_x, row1_y, col_w,
                       STORIES[1][0], STORIES[1][1:3], STORIES[1][3])
    y = max(end_l, end_r) + 10
    cv.hline(MARGIN, y, CONTENT_W, INK, 1)
    y += 12
    cv.vline(mid_x, row1_y - 4, y - row1_y - 8, INK, 1)
    row2_y = y
    end_l = draw_story(cv, left_x, row2_y, col_w,
                       STORIES[2][0], STORIES[2][1:3], STORIES[2][3])
    end_r = draw_story(cv, right_x, row2_y, col_w,
                       STORIES[3][0], STORIES[3][1:3], STORIES[3][3])
    y = max(end_l, end_r) + 10
    cv.hline(MARGIN, y, CONTENT_W, INK, 1)
    y += 12
    cv.vline(mid_x, row2_y - 4, y - row2_y - 8, INK, 1)

    # Bottom strip story, full width.
    draw_text(cv, MARGIN, y, BOTTOM_KICKER, 2, RED)
    y += GLYPH_H * 2 + 8
    draw_text(cv, MARGIN, y, BOTTOM_HEADLINE, 3, INK)
    y += GLYPH_H * 3 + 8
    y = draw_paragraph(cv, MARGIN, y, BOTTOM_BODY, CONTENT_W, 2, INK)
    y += 4
    cv.hline(MARGIN, y, CONTENT_W, INK, 1)
    y += 12

    # Footer.
    draw_text_centered(cv, W // 2, y, FOOTER, 2, GREY)
    y += GLYPH_H * 2 + 8

    assert y < H - 30, "layout overflowed the page: y=%d" % y
    return cv


def main():
    cv = build_page()
    data = encode_png(cv)
    os.makedirs('/output', exist_ok=True)
    with open('/output/entry.png', 'wb') as fh:
        fh.write(data)
    print("wrote /output/entry.png (%d bytes)" % len(data))


if __name__ == '__main__':
    main()
