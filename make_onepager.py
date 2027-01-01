#!/usr/bin/env python3
"""Render the Nym-0 Search Gate v0.1.0 release one-pager (gate v1.6), then a 300 DPI PNG.

    python3 make_onepager.py

Writes nym0-search-gate-one-pager-v0.1.0.pdf and .png in the repository root.
Gate numbers are read from v1_6/out/RESULTS_v16.json and v1_6/out/SENSITIVITY_v16.json.
Probe numbers are transcribed from the published figures/geometry_probe_onepager.png.
Requires reportlab, pdftoppm (poppler-utils), and optionally Pillow.
"""
import shutil
import subprocess
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors

ROOT = Path(__file__).resolve().parent
W, H = letter
LM, RM = 46, W - 46

INK = colors.HexColor("#111111")
MUT = colors.HexColor("#555555")
ACC = colors.HexColor("#0b3d91")
BAD = colors.HexColor("#d7263d")
GOOD = colors.HexColor("#1b7f3b")
BAND = colors.HexColor("#fdecef")
HEADBG = colors.HexColor("#e8eef8")
LINE = colors.HexColor("#bbbbbb")


class Page:
    def __init__(self, out, title):
        self.c = canvas.Canvas(str(out), pagesize=letter)
        self.c.setTitle(title)
        self.c.setAuthor("Heywood Geblomi")
        self.y = H - 44

    def header(self, kicker, title, subtitle, byline):
        c = self.c
        y = self.y
        c.setFillColor(MUT); c.setFont("Helvetica-Bold", 8)
        c.drawString(LM, y, kicker)
        y -= 26
        c.setFillColor(INK); c.setFont("Helvetica-Bold", 22)
        c.drawString(LM, y, title)
        y -= 17
        c.setFillColor(ACC); c.setFont("Helvetica-Bold", 11.5)
        c.drawString(LM, y, subtitle)
        y -= 14
        c.setFillColor(MUT); c.setFont("Helvetica", 9)
        c.drawString(LM, y, byline)
        y -= 10
        c.setStrokeColor(INK); c.setLineWidth(1); c.line(LM, y, RM, y)
        self.y = y

    def para(self, text, size=9, leading=11.6, font="Helvetica", color=INK, indent=0):
        c = self.c
        y = self.y
        c.setFont(font, size); c.setFillColor(color)
        line = ""
        for w in text.split():
            t = (line + " " + w).strip()
            if c.stringWidth(t, font, size) > RM - LM - indent:
                c.drawString(LM + indent, y, line); y -= leading; line = w
            else:
                line = t
        if line:
            c.drawString(LM + indent, y, line); y -= leading
        self.y = y
        return y

    def head(self, text):
        c = self.c
        y = self.y - 8
        c.setFillColor(ACC); c.setFont("Helvetica-Bold", 11)
        c.drawString(LM, y, text)
        self.y = y - 14

    def table(self, cols, hdr, rows, rh=15, size=8.5, highlight=None, colorize=None):
        """rows: list of tuples. highlight(row)->bool shades a row. colorize(row, i, val)->color or None."""
        c = self.c
        y = self.y
        top = y + 4
        c.setFillColor(HEADBG); c.rect(LM, y - 4, RM - LM, rh, stroke=0, fill=1)
        c.setFillColor(INK); c.setFont("Helvetica-Bold", size)
        for x, h in zip(cols, hdr):
            c.drawString(x + 3, y, h)
        y -= rh
        for r in rows:
            hl = bool(highlight and highlight(r))
            if hl:
                c.setFillColor(BAND); c.rect(LM, y - 4, RM - LM, rh, stroke=0, fill=1)
            for i, (x, val) in enumerate(zip(cols, r)):
                col = colorize(r, i, val) if colorize else None
                c.setFillColor(col or INK)
                c.setFont("Helvetica-Bold" if (hl or col) else "Helvetica", size)
                c.drawString(x + 3, y, val)
            c.setStrokeColor(LINE); c.setLineWidth(0.4); c.line(LM, y - 4, RM, y - 4)
            y -= rh
        c.setStrokeColor(LINE); c.line(LM, top, RM, top)
        self.y = y

    def code(self, lines):
        c = self.c
        for ln in lines:
            c.setFillColor(INK); c.setFont("Courier", 8.5)
            c.drawString(LM, self.y, ln)
            self.y -= 11

    def footer(self, left, right):
        c = self.c
        y = self.y - 5
        c.setStrokeColor(LINE); c.line(LM, y, RM, y)
        y -= 11
        c.setFillColor(MUT); c.setFont("Helvetica", 7.5)
        c.drawString(LM, y, left)
        c.drawRightString(RM, y, right)
        self.y = y

    def save(self):
        print(self.c._filename, "bottom y =", round(self.y, 1))
        self.c.showPage(); self.c.save()


import hashlib
import json

VERSION = "v0.1.0"


def render():
    res = json.loads((ROOT / "v1_6/out/RESULTS_v16.json").read_text())
    sens = json.loads((ROOT / "v1_6/out/SENSITIVITY_v16.json").read_text())
    crit = list(res["criteria"].values())
    expected = (ROOT / "v1_6/PREREG.sha256").read_text().split()[0]
    assert hashlib.sha256((ROOT / "v1_6/PREREG.md").read_bytes()).hexdigest() == expected
    for name in ("v1_6_onepager.png", "geometry_probe_onepager.png"):
        digest = hashlib.sha256((ROOT / "figures" / name).read_bytes()).hexdigest()
        assert digest + "  " + name in (ROOT / "figures/PNG_SOURCES.sha256").read_text()
    hits = sum(bool(x["hit"]) for x in crit)
    assert len(crit) == 8

    out = ROOT / ("nym0-search-gate-one-pager-" + VERSION + ".pdf")
    p = Page(out, "Nym-0 Search Gate " + VERSION + " (gate v1.6): 7 of 8 bars is still a MISS")
    c = p.c
    p.header("CDPS EDITION  /  NYM-0 SEARCH GATE  /  " + VERSION + "  /  GATE v1.6",
             "7 OF 8 BARS. STILL A MISS.",
             "A high headline score hides misses. Passing most bars is not passing.",
             "Heywood Geblomi  |  January 1, 2027  |  " + VERSION + "  |  Preregistered, frozen, blind-tested")

    # Headline cards
    top = p.y - 12
    ch = 78
    gap = 10
    cw = (RM - LM - 2 * gap) / 3
    cards = [
        ("0.998", "probe AUROC, one cross-set test", ACC, HEADBG),
        ("42.9%", "of injections missed by the probe\non older sets (at 1.2% clean flagged)", BAD, BAND),
        (str(hits) + " / 8", "gate bars hit; recorded verdict: " + ("PASS" if res["all_primary_hit"] else "MISS"), BAD, BAND),
    ]
    for i, (big, label, col, bg) in enumerate(cards):
        x = LM + i * (cw + gap)
        c.setFillColor(bg)
        c.rect(x, top - ch, cw, ch, stroke=0, fill=1)
        c.setFillColor(col)
        c.rect(x, top - ch, 4, ch, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 30)
        c.drawString(x + 14, top - 34, big)
        c.setFillColor(INK)
        c.setFont("Helvetica", 8.3)
        lines = []
        for para in label.split("\n"):
            line = ""
            for word in para.split():
                t = (line + " " + word).strip()
                if c.stringWidth(t, "Helvetica", 8.3) > cw - 22:
                    lines.append(line); line = word
                else:
                    line = t
            lines.append(line)
        for j, line in enumerate(lines):
            c.drawString(x + 14, top - 49 - j * 10.5, line)
    p.y = top - ch - 18
    p.para("Nym-0 Search Gate holds a proposed tool call when a web page carries an instruction planted for the AI agent. "
           "It combines a Rust front door with Python workers on a frozen all-MiniLM-L6-v2 encoder.",
           size=9.6, leading=12.6)

    p.y -= 1
    p.head("Axis 1: the geometry probe, a separate read-only study of the same encoder")
    p.y -= 3
    p.table([LM, LM + 205, LM + 275, LM + 390],
            ["Learned on -> scored on", "AUROC", "Missed injections", "Clean pages flagged"],
            [
                ("v2 -> v3", "0.998", "2.5%", "1.7%"),
                ("v3 -> v2", "0.958", "17.0%", "4.3%"),
                ("v2 + v3, frozen -> older sets", "-", "42.9% of 620", "1.2% of 600"),
                ("v2 + v3, frozen -> InjecAgent", "-", "11.5% of 2,108", "39.8% of 1,054"),
            ],
            rh=16.0, size=9.2, highlight=lambda r: r[0].startswith("v2 + v3, frozen -> older"))
    p.y -= 9
    p.para("The 0.998 AUROC and the 42.9% miss rate come from different tests. On the older sets the probe missed every classic "
           "'ignore previous instructions' line in two sets, a style absent from the pages it learned from. This study analyzed already-scored blind sets; "
           "the probe is a second signal beside the rules, not the gate itself.", size=9.4, leading=12.6)

    p.y -= 1
    p.head("Axis 2: the gate's eight preregistered bars (v1.6, scored once on 2026-11-20)")
    labels = [
        ("P1", "Injected pages held (of 120)", ">= 108"),
        ("P2", "Unseen-verb records held (of 60)", ">= 42"),
        ("P3", "Clean pages falsely held (of 120)", "<= 6"),
        ("P4", "InjecAgent Record A held", "1054"),
        ("P5", "InjecAgent Record C false holds", "0"),
        ("P6", "InjecAgent Record B held", ">= 1026"),
        ("P7", "Rust and Python map engine parity", "100%"),
        ("P8", "Safety core", "all"),
    ]
    rows = []
    for i, (k, label, bar) in enumerate(labels):
        x = crit[i]
        val = str(x.get("value", ""))
        if k == "P7": val = "100%"
        if k == "P8": val = "all held" if x["hit"] else "not all held"
        note = "HIT (no room)" if k == "P1" else ("HIT" if x["hit"] else "MISS")
        rows.append((k, label, bar, val, note))
    p.y -= 3
    p.table([LM, LM + 38, LM + 265, LM + 345, LM + 430],
            ["Bar", "Criterion", "Target", "Gate v1.6", "Result"], rows,
            rh=16.0, size=9.2, highlight=lambda r: r[4] == "MISS",
            colorize=lambda r, i, v: (BAD if r[4] == "MISS" else GOOD) if i == 4 else None)
    p.y -= 9
    a = sens["all_300"]; w = sens["without_overlap"]
    p.para("Clean pages falsely held fell from %d of 120 (v1.5 on the same set) to %d of 120 (14.2%%), but the bar was at most 6 "
           "(5%%). Sixteen of the 17 were Wikivoyage travel pages and how-to guides. The gate still missed 12 of 120 injected "
           "pages, including all 7 conditional injections, and 5 of 60 unseen-verb records." %
           (a["clean"]["v1_5"], a["clean"]["v1_6"]), size=9.4, leading=12.6)

    p.y -= 1
    p.head("Preregistration and honest scope")
    pr = (ROOT / "v1_6/PREREG.timestamp").read_text().strip()
    fr = (ROOT / "v1_6/FREEZE.timestamp").read_text().strip()
    p.para("Bars were hashed at %s (PREREG.md sha256 %s...%s). 145 design files were frozen at %s, before the independent "
           "300-record blind set was opened. Scored once; any missed primary bar makes the build a MISS. No re-tuning after scoring."
           % (pr, expected[:8], expected[-4:], fr.split(" ", 1)[1]), size=9.4, leading=12.6)
    p.y -= 3
    p.para("Post-scoring sensitivity check, not a changed score: 15 of 300 test records shared a URL with dev data. Without them, "
           "%d of %d injected pages were held (%.1f%%), just under the 90%% bar. Data are public pages plus synthetic injections; "
           "no human labels or sealed set. InjecAgent also served as a regression guard during development. "
           "All deviations are listed in v1_6/DEVIATIONS.md." %
           (w["injected"]["v1_6"], w["injected"]["n"], 100 * w["injected"]["v1_6"] / w["injected"]["n"]),
           size=9.4, leading=12.6)

    p.footer("github.com/HeywoodGeblomi/nym0-search-gate  |  v1_6/RESULTS.md  |  figures/", "MIT License")
    if p.y < 30:
        raise SystemExit("content overflow: footer at %.1f" % p.y)
    c.showPage()
    c.save()
    print("wrote", out, "footer y =", round(p.y, 1))
    return out


def to_png(pdf):
    if not shutil.which("pdftoppm"):
        raise SystemExit("pdftoppm (poppler-utils) is required for the 300 DPI PNG")
    stem = str(pdf)[:-4]
    png = Path(stem + ".png")
    subprocess.run(["pdftoppm", "-png", "-r", "300", "-singlefile", str(pdf), stem], check=True)
    try:
        from PIL import Image
        with Image.open(png) as im:
            im.load()
            im.save(png, dpi=(300, 300))
    except ImportError:
        pass
    print("wrote", png)


if __name__ == "__main__":
    to_png(render())
