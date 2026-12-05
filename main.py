#!/usr/bin/env python3
"""The World in One Day - Friday 4 December 2026.

A dense broadsheet front page drawn in code: 48 stories, 13 regions,
15 fields. Hero: Papua riots (62 dead in Papua, 64 in all). Leads: the
US jobs shock (-6,000 payrolls), Kyiv's day of mourning (14 killed,
then fresh missiles in the evening), Iran's claim of three tankers
hit by mines in Hormuz.

Facts re-checked 5 Dec 2026, ~04:30 UTC, after the day ended:
the US jobs report (BLS, 13:30 UTC 4 Dec) came in at -6,000 payrolls
vs +86-92k forecast, jobless 4.0%; the Papua police toll stayed 62
in Papua with a later total of 64 including 2 in Kendari; Kyiv's
2-3 Dec toll was revised 13 -> 14 and a fresh evening strike on
4 Dec killed 2 more; the IRGC's Hormuz claim is now three tankers,
still unnamed and unverified (CLAIM).

Python 3.13 standard library only. No network, no images, no
starter files. Writes /output/entry.png (1024x1024, <=1 MiB),
deterministic: two runs write identical bytes. The four graphics
are block diagrams: the Papua toll, the world map, the US jobs
bars and the Hormuz ships all read from blocks whose size and
colour encode the value (darker / stronger colour = larger value).
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette: newspaper collage, cream paper, dark ink, orange accent ----
PAPER = (245, 237, 216)
PAPER2 = (238, 228, 200)
INK = (28, 23, 16)
INK2 = (74, 66, 52)
ORANGE = (217, 93, 30)
RED = (168, 30, 30)
TAN = (212, 188, 128)
SEA = (220, 231, 226)
SEA_DK = (178, 198, 190)
GOLD = (201, 162, 39)
GREEN = (46, 125, 90)
BROWN = (170, 125, 60)
ASIA_G = (110, 145, 125)
OCEAN_B = (95, 115, 145)
CREAM_TXT = (245, 237, 216)
GREY = (120, 112, 96)

# ---- 5x7 bitmap font, 8 rows per glyph (capitals rows 0-6,
# lowercase x-height rows 2-6, descenders rows 2-7) ----
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001", "00000"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110", "00000"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110", "00000"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110", "00000"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111", "00000"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000", "00000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111", "00000"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001", "00000"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110", "00000"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100", "00000"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001", "00000"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111", "00000"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001", "00000"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001", "00000"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110", "00000"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000", "00000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101", "00000"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001", "00000"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110", "00000"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100", "00000"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110", "00000"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100", "00000"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001", "00000"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001", "00000"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100", "00000"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111", "00000"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110", "00000"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110", "00000"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111", "00000"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110", "00000"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010", "00000"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110", "00000"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110", "00000"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000", "00000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110", "00000"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100", "00000"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111", "00000"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110", "00000"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110", "00000"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111", "00000"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110", "00000"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000", "00000"),
    "g": ("00000", "00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001", "00000"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110", "00000"),
    "j": ("00010", "00000", "00110", "00010", "00010", "00010", "00010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010", "00000"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110", "00000"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101", "00000"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001", "00000"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110", "00000"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000", "00000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110", "00000"),
    "t": ("01000", "01000", "11110", "01000", "01000", "01000", "00110", "00000"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10001", "01111", "00000"),
    "v": ("00000", "00000", "10001", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010", "00000"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001", "00000"),
    "y": ("00000", "00000", "10001", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111", "00000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010", "00000"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000", "10000"),
    "%": ("10001", "10010", "00100", "01000", "01001", "10001", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101", "00000"),
    "+": ("00000", "00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010", "00000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110", "00000"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "°": ("01100", "10010", "10010", "01100", "00000", "00000", "00000", "00000"),
    "•": ("00000", "00000", "01110", "01110", "01110", "00000", "00000", "00000"),
    "—": ("00000", "00000", "00000", "11111", "00000", "00000", "00000", "00000"),
}


class Canvas:
    """An RGB pixel buffer with tiny drawing helpers."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.px[i], self.px[i + 1], self.px[i + 2] = c
                i += 3

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def frame(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, c)
                elif r * r - r <= d2 <= r * r:
                    self.set(xx, yy, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0:
                    self.set(xx, yy, c)

    def halftone(self, x, y, w, h, c, step=5):
        """A regular dot screen, the newspaper-collage texture."""
        for yy in range(y + 2, y + h, step):
            for xx in range(x + 2, x + w, step):
                self.set(xx, yy, c)

    def text(self, x, y, s, color, scale=1, align="l"):
        """Draw a string; scale 1 = 6x8 px per char. Returns width drawn."""
        if align in ("c", "r"):
            w = len(s) * 6 * scale - scale
            if align == "c":
                x -= w // 2
            else:
                x -= w
        for ch in s:
            g = FONT.get(ch)
            if g is None:
                x += 6 * scale
                continue
            for row in range(8):
                bits = g[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(x + col * scale, y + row * scale,
                                  scale, scale, color)
            x += 6 * scale
        return len(s) * 6 * scale - scale

    def text_w(self, s, scale=1):
        return len(s) * 6 * scale - scale

    def chip(self, x, y, label, bg, fg=CREAM_TXT, scale=1):
        """A small status tag: CONFIRMED / REPORTED / CLAIM."""
        pad = 3 * scale
        w = self.text_w(label, scale) + pad * 2
        h = 8 * scale + pad
        self.rect(x, y, w, h, bg)
        self.text(x + pad, y + pad // 2 + 1, label, fg, scale)
        return w


def wrap(text, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    lines, cur = [], ""
    for word in text.split(" "):
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        else:
            cur = cur + " " + word if cur else word
    if cur:
        lines.append(cur)
    return lines


def write_png(path, cv):
    """Whole PNG, filter 0 rows, zlib level 9, no ancillary chunks."""
    raw = bytearray()
    rowlen = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * rowlen:(y + 1) * rowlen]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", comp) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ---- the day's news, as drawn ----
# 48 stories: 1 hero + 3 leads + 12 cards + 32 briefs.
# Tags: CONFIRMED = 2+ major outlets or official source;
# REPORTED = one major outlet; CLAIM = unverified, attribution shown.

HERO_HEAD = "PAPUA RIOTS KILL 62"
HERO_DECK = "Police blame a hoax; 11,111 flee as Wamena counts 39 dead"
HERO_BODY = [
    "At least 62 people have died in two days of unrest across Papua, national police said Friday,",
    "with 39 killed in Wamena and 69 injured. Police blame a hoax about 18 students killed in Kendari;",
    "11,111 people have fled their homes. President Prabowo ordered forces to restore order.",
    "Total dead, with Kendari: 64.",
]

# (time, text) — the day in UTC
TIMELINE = [
    ("00:56", "BBC: 2026 among the most extraordinary weather years."),
    ("01:27", "Saudi defences down a Houthi missile aimed at Riyadh."),
    ("01:47", "Iran-linked ship tries to breach the US blockade."),
    ("04:30", "RBI hikes repo rate 50 bps to 6% as inflation tops 6%."),
    ("04:50", "Police confirm 62 killed in Papua unrest; Wamena 39."),
    ("13:30", "US jobs: payrolls -6,000; jobless 4.0%, lowest since Jan."),
    ("EVENING", "Fresh Russian missiles hit Kyiv: 2 killed, 12 injured."),
]

# (kicker, headline, body lines, tag, tag colour, outlet)
LEADS = [
    ("UNITED STATES", "US SHEDS 6,000 JOBS;",
     "JOBLESS 4.0%",
     ["Payrolls fall 6,000 in Nov vs +86k forecast;",
      "prior months cut 78k. Jobless 4.0%, lowest",
      "since Jan 2025; claims 181k, lowest since 1969."],
     "CONFIRMED", INK, "BLS / REUTERS"),
    ("UKRAINE", "KYIV MOURNS",
     "14 KILLED",
     ["Day of mourning for 14 killed in Russian",
      "strikes on 2-3 Dec; flags at half-mast.",
      "Evening: fresh missiles kill 2 more, injure 12."],
     "CONFIRMED", INK, "BBC / KYIV CITY"),
    ("STRAIT OF HORMUZ", "IRAN CLAIMS 3 TANKERS",
     "HIT BY MINES",
     ["IRGC says three tankers struck mines overnight;",
      "two more turned back. No ships named; Reuters",
      "and AP could not verify the claim."],
     "CLAIM", RED, "IRGC VIA REUTERS"),
]

# (region, headline, tag, tag colour, outlet)
CARDS = [
    ("SOUTH ASIA", "RBI HIKES 50 BPS TO 6% AS INFLATION TOPS 6%",
     "CONFIRMED", INK, "REUTERS"),
    ("SOUTH ASIA", "INDIA PASSES WOMEN'S RESERVATION BILLS 177-65",
     "REPORTED", ORANGE, "JAGRANJOSH"),
    ("SE ASIA", "ICJ: MYANMAR GUILTY OF GENOCIDE; ASEAN URGED TO CUT TIES",
     "CONFIRMED", INK, "ICJ"),
    ("EAST ASIA", "KIM RETURNS HOME BY TRAIN AFTER FIRST CHINA STATE VISIT",
     "CONFIRMED", INK, "KCNA"),
    ("EAST ASIA", "JAPAN SCRAMBLES JETS AS CHINESE BOMBER NEARS OKINAWA",
     "CONFIRMED", INK, "JAPAN MOD"),
    ("MARKETS", "NIKKEI TOPS 62,000; KOSPI IN BULL MARKET; SOFTBANK +10%",
     "CONFIRMED", INK, "CNBC"),
    ("MIDDLE EAST", "SAUDIS DOWN HOUTHI MISSILE OVER RIYADH, 2ND NIGHT",
     "CONFIRMED", INK, "COALITION"),
    ("MIDDLE EAST", "4 SYRIAN OFFICERS DIE IN SAUDI ARABIA; CAUSE DISPUTED",
     "CONFIRMED", INK, "SANA"),
    ("MIDDLE EAST", "HEZBOLLAH CLASHES WITH POLICE IN BEIRUT, 3RD NIGHT",
     "CONFIRMED", INK, "GUARDIAN"),
    ("MIDDLE EAST", "EISENKOT COALITION TALKS BACK ON TRACK IN ISRAEL",
     "CONFIRMED", INK, "CNA"),
    ("EUROPE", "EU AGREES ASYLUM POOL: 30,000 PLACES, 600M EUROS",
     "CONFIRMED", INK, "EURONEWS"),
    ("EUROPE", "ITALY STRIKE HALTS RAIL, SCHOOLS; MARCHES AT LA SCALA",
     "CONFIRMED", INK, "ANSA"),
]

# One-line briefs, two columns of 16. "CLAIM -" prefix marks the one
# unverified item among them.
BRIEFS = [
    "Rupiah record low; BI steps in",
    "Forestry fines total $990m",
    "ASEAN, China fail on sea code",
    "Sara Duterte takes the stand",
    "Quad unites on Indo-Pacific",
    "Iran-linked ship tests blockade",
    "Berlin summons Russian envoy",
    "CLAIM - Lavrov: Macron tape real",
    "Spain: PP first, Sanchez resigns",
    "Burnham BBC 'Netflix tax' row",
    "Rosebank decision slips to Jan",
    "UK plans ransomware pay ban",
    "Nvidia chips smuggled to China",
    "Trump signs permitting law",
    "Bolton faces sentencing today",
    "Trump at TSMC Arizona fab",
    "Gonzalez returns to Venezuela",
    "Mercosur: Milei takes chair",
    "Mexico: citizens lured to Russia",
    "DR Congo rebels seize Luvungi",
    "DRC launches Ebola vaccine trial",
    "UN: 19m face famine in Sudan",
    "Ethiopia votes presidential rule",
    "Sydney heatwave hits 40C",
    "Woolworths ran fake discounts",
    "Oil falls as US output hits record",
    "Bitcoin steadies near $93,000",
    "DeepSeek sets AI red-line tests",
    "Anthropic to join Nasdaq 100",
    "Big tech backs post-quantum shift",
    "Newcastle beat Man Utd 2-1",
    "Hakimi, Chawinga are Africa's best",
]

# (label, lon, lat) — 14 pins on the world map
PINS = [
    ("PAPUA", 139.5, -4.0), ("KYIV", 30.5, 50.4),
    ("HORMUZ", 56.5, 26.6), ("MUMBAI", 72.9, 19.1),
    ("BEIJING", 116.4, 39.9), ("TOKYO", 139.7, 35.7),
    ("CARACAS", -66.9, 10.5), ("ROME", 12.5, 41.9),
    ("MADRID", -3.7, 40.4), ("WASHINGTON", -77.0, 38.9),
    ("LONDON", -0.1, 51.5), ("SYDNEY", 151.2, -33.9),
    ("GOMA", 29.2, -1.7), ("ADDIS ABABA", 38.7, 9.0),
]


# ---- sections ----

def draw_kicker(cv):
    cv.rect(0, 0, W, 24, INK)
    cv.text(24, 8, "48 STORIES  •  13 REGIONS  •  15 FIELDS", CREAM_TXT, 1)
    cv.text(1000, 8, "FRIDAY 4 DECEMBER 2026", CREAM_TXT, 1, align="r")
    cv.rect(0, 24, W, 2, ORANGE)


def draw_masthead(cv):
    cv.text(512, 32, "THE WORLD IN ONE DAY", INK, 7, align="c")
    cv.hline(24, 94, 976, INK, 2)
    cv.text(24, 102, "FRIDAY 4 DECEMBER 2026", INK, 1)
    cv.text(512, 102, "THE DAY THE WORLD MADE THE NEWS", INK2, 1, align="c")
    cv.text(1000, 102, "NO. 338  •  ONE DAY, ONE PAGE", INK, 1, align="r")
    cv.text(512, 116, "Papua's deadliest day - America sheds jobs - Kyiv mourns, then missiles return",
            RED, 1, align="c")
    cv.hline(24, 130, 976, INK, 1)


def draw_hero(cv):
    x, y, w, h = 24, 138, 976, 132
    # left: the story
    cv.text(x, y + 2, "INDONESIA", ORANGE, 1)
    cv.chip(x + 108, y, "CONFIRMED", INK)
    cv.text(x + 228, y + 2, "REUTERS / AFP / POLRI", INK2, 1)
    cv.text(x, y + 20, HERO_HEAD, INK, 5)
    cv.text(x, y + 66, HERO_DECK, INK2, 1)
    yy = y + 84
    for line in HERO_BODY:
        cv.text(x, yy, line, INK, 1)
        yy += 11
    # right: halftone panel - a map of Papua, the big 62, the displaced
    px, py, pw, ph = 664, y, 336, h
    cv.rect(px, py, pw, ph, PAPER2)
    cv.frame(px, py, pw, ph, INK, 1)
    cv.halftone(px + 1, py + 1, pw - 2, ph - 2, (222, 208, 172), 6)
    # Block diagram: one segmented bar, deaths by place. Width and
    # colour both encode the toll - darker red = more dead.
    # Wamena 39 + rest of Papua 23 = 62 in Papua; Kendari 2 = 64 all.
    cv.text(px + 12, py + 6, "PAPUA - WAMENA WORST", INK, 1)
    bx, by = px + 12, py + 20
    segs = [("WAMENA", 39, RED, CREAM_TXT, 175),
            ("REST OF PAPUA", 23, ORANGE, CREAM_TXT, 103),
            ("KENDARI", 2, GOLD, INK, 34)]
    xx = bx
    for name, val, col, fg, wseg in segs:
        cv.rect(xx, by, wseg, 24, col)
        cv.frame(xx, by, wseg, 24, INK, 1)
        cv.text(xx + wseg // 2, by + 8, str(val), fg, 1, align="c")
        if name == "KENDARI":
            cv.text(xx, by + 28, name, INK, 1)
        else:
            cv.text(xx + wseg // 2, by + 28, name, INK, 1, align="c")
        xx += wseg
    cv.text(px + 14, py + 66, "62", INK, 5)
    cv.text(px + 108, py + 72, "DEAD IN PAPUA", INK, 1)
    cv.text(px + 108, py + 84, "64 IN ALL, WITH KENDARI", INK, 1)
    cv.text(px + 108, py + 96, "69 HURT  •  11,111 FLED", ORANGE, 1)


def draw_timeline(cv):
    x, y, w = 24, 278, 976
    cv.text(x, y, "THE DAY IN UTC", INK, 1)
    cv.hline(x, y + 12, w, INK, 1)
    colw = w // 7
    for i, (t, txt) in enumerate(TIMELINE):
        cx = x + i * colw
        if i:
            cv.vline(cx - 6, y + 18, 44, GREY, 1)
        cv.text(cx, y + 18, t, ORANGE, 1)
        lines = wrap(txt, 21)
        yy = y + 30
        for ln in lines[:3]:
            cv.text(cx, yy, ln, INK, 1)
            yy += 10
    cv.hline(x, y + 60, w, INK, 1)


def draw_jobs_chart(cv, x, y, w, h):
    """Block bar chart: US payrolls Sep +3k, Oct +144k, Nov -6k (BLS).
    Colour encodes the sign and size: deep green = big gain,
    pale gold = small gain, red = loss. Value labels sit inside
    every block; the zero line is drawn 2px. (Title and baseline sit
    2px inside the panel frame so no text is clipped by it.)"""
    base = y + h - 22
    cv.text(x, y + 2, "US PAYROLLS, 000s", INK2, 1)
    # legend, top right: green = gain, red = loss
    lx = x + w - 78
    cv.rect(lx, y + 3, 6, 6, GREEN)
    cv.text(lx + 9, y + 2, "GAIN", INK2, 1)
    lx2 = lx + 40
    cv.rect(lx2, y + 3, 6, 6, RED)
    cv.text(lx2 + 9, y + 2, "LOSS", INK2, 1)
    cv.hline(x, base, w, INK, 2)
    cv.text(x + 2, base + 4, "0", INK2, 1)
    vals = [("SEP", 3, GOLD, INK), ("OCT", 144, GREEN, CREAM_TXT),
            ("NOV", -6, RED, CREAM_TXT)]
    bw, gap = 56, 24
    bx0 = x + (w - (3 * bw + 2 * gap)) // 2
    for i, (lab, v, col, fg) in enumerate(vals):
        bx = bx0 + i * (bw + gap)
        bh = max(10, abs(v) * 40 // 144)
        if v >= 0:
            cv.rect(bx, base - bh, bw, bh, col)
            cv.frame(bx, base - bh, bw, bh, INK, 1)
            cv.text(bx + bw // 2, base - bh + 1,
                    ("+%d" % v) if v > 0 else "0", fg, 1, align="c")
            cv.text(bx + bw // 2, base + 4, lab, INK, 1, align="c")
        else:
            cv.rect(bx, base, bw, bh, col)
            cv.frame(bx, base, bw, bh, INK, 1)
            cv.text(bx + bw // 2, base + 1, str(v), fg, 1, align="c")
            cv.text(bx + bw // 2, base + bh + 4, lab, INK, 1, align="c")


def draw_kyiv_flag(cv, x, y, w, h):
    """A flag at half-mast over a dark sky, with 14 tally marks."""
    cv.rect(x, y, w, h, (38, 44, 66))
    cv.halftone(x, y, w, h, (58, 64, 88), 6)
    cv.vline(x + 14, y + 6, h - 12, CREAM_TXT, 2)
    # blue over yellow, lowered to half the pole
    cv.rect(x + 16, y + 26, 64, 12, (0, 91, 187))
    cv.rect(x + 16, y + 38, 64, 12, (255, 213, 0))
    cv.text(x + 92, y + 30, "14", CREAM_TXT, 3)
    cv.text(x + 130, y + 34, "KILLED 2-3 DEC", CREAM_TXT, 1)
    cv.text(x + 10, y + h - 14, "FLAGS AT HALF-MAST - DAY OF MOURNING", CREAM_TXT, 1)


def draw_hormuz_tanker(cv, x, y, w, h):
    """Block diagram: five ship blocks in the strait - 3 hit by mines
    (red, HIT) and 2 turned back (gold, BACK). The count reads from
    the blocks and their colour."""
    cv.rect(x, y, w, h, SEA)
    cv.halftone(x, y, w, h, SEA_DK, 6)
    cv.text(x + 4, y + 2, "5 SHIPS IN THE STRAIT, ONE NIGHT", INK2, 1)
    bw, bh, gap = 52, 36, 8
    bx0 = x + (w - (5 * bw + 4 * gap)) // 2
    by = y + 14
    for i in range(5):
        bx = bx0 + i * (bw + gap)
        hit = i < 3
        col, fg = (RED, CREAM_TXT) if hit else (GOLD, INK)
        cv.rect(bx, by, bw, bh, col)
        cv.frame(bx, by, bw, bh, INK, 1)
        # bridge
        cv.rect(bx + 34, by + 4, 12, 10, INK if hit else INK2)
        cv.text(bx + bw // 2, by + 16, "HIT" if hit else "BACK", fg, 1,
                align="c")
        # waterline
        cv.hline(bx, by + bh - 5, bw, fg, 1)
    cv.text(bx0 + (3 * bw + 2 * gap) // 2, by + bh + 6, "3 HIT BY MINES",
            RED, 1, align="c")
    cv.text(bx0 + 3 * (bw + gap) + (2 * bw + gap) // 2, by + bh + 6,
            "2 TURNED BACK", INK, 1, align="c")


def draw_leads(cv):
    x, y, w = 24, 346, 976
    cv.text(x, y, "THREE STORIES THAT LED THE DAY", INK, 1)
    cv.hline(x, y + 12, w, INK, 1)
    colw = 320
    art = [draw_jobs_chart, draw_kyiv_flag, draw_hormuz_tanker]
    for i, (kick, h1, h2, body, tag, tagc, outlet) in enumerate(LEADS):
        cx = x + i * (colw + 8)
        art[i](cv, cx, y + 18, colw, 80)
        cv.frame(cx, y + 18, colw, 80, INK, 1)
        cv.text(cx, y + 104, kick, ORANGE, 1)
        cv.text(cx, y + 118, h1, INK, 2)
        cv.text(cx, y + 136, h2, INK, 2)
        yy = y + 158
        for ln in body:
            cv.text(cx, yy, ln, INK, 1)
            yy += 11
        tw = cv.chip(cx, yy + 2, tag, tagc)
        cv.text(cx + tw + 6, yy + 4, outlet, INK2, 1)
    cv.hline(x, y + 216, w, INK, 1)


def draw_cards(cv):
    x, y, w = 24, 570, 976
    cv.text(x, y, "AROUND THE WORLD - 12 MORE", INK, 1)
    cv.hline(x, y + 12, w, INK, 1)
    colw = w // 4
    for r in range(3):
        ry = y + 18 + r * 54
        for c in range(4):
            i = r * 4 + c
            region, head, tag, tagc, outlet = CARDS[i]
            cx = x + c * colw
            if c:
                cv.vline(cx - 5, ry, 52, GREY, 1)
            cv.text(cx, ry + 2, region, ORANGE, 1)
            lines = wrap(head, 38)
            yy = ry + 14
            for ln in lines[:2]:
                cv.text(cx, yy, ln, INK, 1)
                yy += 10
            tw = cv.chip(cx, ry + 38, tag, tagc)
            cv.text(cx + tw + 6, ry + 40, outlet, INK2, 1)
        cv.hline(x, ry + 52, w, GREY, 1)


# Tile-block world map: 26 columns x 8 rows, one tile per block.
# Letters name the region each tile belongs to.
TILE_MAP = [
    ".NNNNNNNN.GG.EE.AAAAAAAAAA",
    ".NNNNNNNNN..EEEE.AAAAAAAAAA",
    "..NNNNNNN...EEE..AAAAAAAAA",
    "...NNNN.....FFFFF.AAAAA...",
    ".......SSS..FFFF....AAAA..",
    ".......SSSS.FFFF.....OOOO.",
    "........SSS..FFF.....OOO..",
    "........SS................",
]
TILE_COL = {"N": TAN, "G": TAN, "S": GOLD, "E": ORANGE,
            "F": BROWN, "A": ASIA_G, "O": OCEAN_B}


def draw_map(cv, x, y, w, h):
    """A tile-block world map: each continent a colour (N America tan,
    S America gold, Europe orange, Africa brown, Asia green,
    Oceania blue), 14 orange pins with dark rings on top."""
    cv.rect(x, y, w, h, SEA)
    cv.frame(x, y, w, h, INK, 1)
    cols, rows, step, tile = 26, 8, 19, 17
    ox = x + (w - cols * step) // 2
    for r, line in enumerate(TILE_MAP):
        for c, ch in enumerate(line):
            if ch == ".":
                continue
            cv.rect(ox + c * step, y + r * step, tile, tile,
                    TILE_COL[ch])
    # pins: dark ring so they read on any tile colour
    for label, lon, lat in PINS:
        c = int((lon + 180) / 360 * cols)
        r = int((75 - lat) / 130 * rows)
        px = ox + c * step + tile // 2
        py = y + r * step + tile // 2
        cv.circle(px, py, 5, INK)
        cv.circle(px, py, 4, ORANGE)
        cv.circle(px, py, 2, CREAM_TXT)
    # labels for the three lead places, on paper chips
    for label, lon, lat, dx, dy in (
            ("PAPUA", 139.5, -4.0, -52, 10),
            ("KYIV", 30.5, 50.4, 8, -12),
            ("HORMUZ", 56.5, 26.6, 8, 8)):
        c = int((lon + 180) / 360 * cols)
        r = int((75 - lat) / 130 * rows)
        px = ox + c * step + tile // 2
        py = y + r * step + tile // 2
        lx, ly = px + dx, py + dy
        tw = cv.text_w(label, 1)
        cv.rect(lx - 2, ly - 1, tw + 4, 10, PAPER)
        cv.text(lx, ly, label, RED, 1)


def draw_bottom(cv):
    x, y = 24, 756
    cv.text(x, y, "THE WORLD, PINNED - 14 PLACES", INK, 1)
    cv.text(556, y, "ALSO ON - 32 MORE STORIES", INK, 1)
    cv.hline(x, y + 12, 976, INK, 1)
    draw_map(cv, x, y + 18, 516, 152)
    # two brief columns of 16
    for col in range(2):
        bx = 556 + col * 224
        for i in range(16):
            b = BRIEFS[col * 16 + i]
            by = y + 18 + i * 9
            cv.rect(bx, by + 2, 3, 3, ORANGE)
            cv.text(bx + 8, by, b, INK, 1)
    cv.hline(x, y + 176, 976, INK, 1)


def draw_datecheck(cv):
    x, y = 24, 940
    tw = cv.chip(x, y, "DATE CHECK", ORANGE)
    cv.text(x + tw + 8, y + 2,
            "NOT 4 DEC - Spain vote 30 Nov  •  ICJ Myanmar ruling 19 Nov  •  ASEAN code talks fail 16 Nov  •  Japan bomber flight 2 Dec",
            INK, 1)
    cv.text(x, y + 13,
            "Nikkei top 3 Dec  •  Brent falls 3 Dec  •  DeepSeek policy 3 Dec  •  Post-quantum 3 Dec  -  NOT YET: Fed 9 Dec  •  Eisenkot 6 Dec  •  Rosebank Jan",
            INK, 1)


def draw_footer(cv):
    cv.hline(24, 970, 976, INK, 1)
    cv.text(24, 976,
            "HOW SURE - CONFIRMED: 2+ major outlets or official source  •  REPORTED: one major outlet  •  CLAIM: unverified, attribution shown",
            INK, 1)
    cv.text(24, 988,
            "Sources: Reuters  •  AFP  •  BBC  •  AP  •  Al Jazeera  •  Euronews  •  BLS  •  KCNA  •  GOV.UK  •  UN  •  ICJ  •  RBI  -  Checked 5 Dec 2026, 04:30 UTC",
            INK2, 1)


def build():
    cv = Canvas(W, H, PAPER)
    cv.halftone(0, 0, W, H, (233, 222, 192), 7)
    draw_kicker(cv)
    draw_masthead(cv)
    draw_hero(cv)
    draw_timeline(cv)
    draw_leads(cv)
    draw_cards(cv)
    draw_bottom(cv)
    draw_datecheck(cv)
    draw_footer(cv)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(path, build())
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
