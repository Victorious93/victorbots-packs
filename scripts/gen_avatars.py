#!/usr/bin/env python3
"""Generates the original neon avatars for the official packs (256x256 PNG, no third-party art).

Usage: python3 scripts/gen_avatars.py   (rewrites packs/*/avatar-*.png deterministically)
Palette: background #0B0F1A, accents #00E5FF and #FF2BD6.
"""
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFilter

BG, CY, MG = (11, 15, 26), (0, 229, 255), (255, 43, 214)
S, K = 256, 4  # output size, supersampling


def canvas():
    im = Image.new("RGB", (S * K, S * K), BG)
    return im, ImageDraw.Draw(im)


def glow(im, color_layers):
    """Soft neon halo: blur a copy and blend lighter."""
    blur = im.filter(ImageFilter.GaussianBlur(10 * K))
    from PIL import ImageChops
    return ImageChops.add(im, blur.point(lambda v: int(v * 0.8)))


def ring(d, c, r, w, col):
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], outline=col, width=w)


def poly(n, c, r, rot=0):
    return [(c[0] + r * math.cos(rot + 2 * math.pi * i / n), c[1] + r * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)]


def frame(d, col=CY):
    m = 14 * K
    d.rounded_rectangle([m, m, S * K - m, S * K - m], radius=36 * K, outline=col, width=3 * K)


C = (S * K // 2, S * K // 2)
U = K  # one output pixel


def a_qa(d):  # target / crosshair
    for r, col in ((86, CY), (56, MG), (26, CY)):
        ring(d, C, r * U, 6 * U, col)
    d.line([C[0], 20 * U, C[0], 70 * U], fill=MG, width=6 * U)
    d.line([C[0], 186 * U, C[0], 236 * U], fill=MG, width=6 * U)


def a_coach(d):  # concentric ring with a check chevron
    ring(d, C, 84 * U, 8 * U, CY)
    ring(d, C, 52 * U, 8 * U, MG)
    d.ellipse([C[0] - 14 * U, C[1] - 14 * U, C[0] + 14 * U, C[1] + 14 * U], fill=CY)


def a_files(d):  # stacked file bars
    for i, (w, col) in enumerate(((150, CY), (110, MG), (170, CY), (80, MG))):
        y = (52 + i * 40) * U
        d.rounded_rectangle([40 * U, y, (40 + w) * U, y + 24 * U], radius=8 * U, fill=col)


def a_linux(d):  # prompt: chevron and underscore
    d.line([(60 * U, 80 * U), (120 * U, 128 * U), (60 * U, 176 * U)], fill=CY, width=14 * U, joint="curve")
    d.rounded_rectangle([140 * U, 164 * U, 204 * U, 180 * U], radius=6 * U, fill=MG)


def a_triage(d):  # warning triangle
    d.polygon(poly(3, (C[0], C[1] + 10 * U), 98 * U, -math.pi / 2), outline=MG, width=10 * U)
    d.line([C[0], 96 * U, C[0], 150 * U], fill=CY, width=12 * U)
    d.ellipse([C[0] - 8 * U, 168 * U, C[0] + 8 * U, 184 * U], fill=CY)


def a_pack(d):  # hexagon with spark
    d.polygon(poly(6, C, 90 * U, math.pi / 6), outline=CY, width=9 * U)
    d.polygon(poly(4, C, 44 * U, math.pi / 2), fill=MG)
    d.polygon(poly(4, C, 18 * U, math.pi / 2), fill=BG)


def a_readme(d):  # pilcrow-like: bars and bracket
    d.line([(70 * U, 60 * U), (70 * U, 196 * U)], fill=CY, width=12 * U)
    d.line([(70 * U, 60 * U), (190 * U, 60 * U)], fill=CY, width=12 * U)
    for i, w in enumerate((100, 70, 110)):
        y = (100 + i * 32) * U
        d.rounded_rectangle([100 * U, y, (100 + w) * U, y + 14 * U], radius=6 * U, fill=MG)


def a_release(d):  # rocket-less arrow up over a base line
    d.polygon([(C[0], 40 * U), (C[0] + 60 * U, 120 * U), (C[0] + 22 * U, 120 * U), (C[0] + 22 * U, 190 * U),
               (C[0] - 22 * U, 190 * U), (C[0] - 22 * U, 120 * U), (C[0] - 60 * U, 120 * U)], fill=CY)
    d.rounded_rectangle([50 * U, 210 * U, 206 * U, 222 * U], radius=6 * U, fill=MG)


def a_shizuku(d):  # diamond within diamond
    d.polygon(poly(4, C, 96 * U, math.pi / 2), outline=MG, width=10 * U)
    d.polygon(poly(4, C, 56 * U, math.pi / 2), outline=CY, width=10 * U)
    d.ellipse([C[0] - 12 * U, C[1] - 12 * U, C[0] + 12 * U, C[1] + 12 * U], fill=MG)


def a_threat(d):  # shield with a check
    d.polygon([(C[0] - 80 * U, 50 * U), (C[0] + 80 * U, 50 * U), (C[0] + 80 * U, 120 * U),
               (C[0], 210 * U), (C[0] - 80 * U, 120 * U)], outline=CY, width=10 * U)
    d.line([(C[0] - 38 * U, 118 * U), (C[0] - 8 * U, 148 * U), (C[0] + 44 * U, 90 * U)], fill=MG, width=12 * U, joint="curve")


def a_permission(d):  # list of rows with small switches
    for i in range(3):
        y = (66 + i * 52) * U
        d.rounded_rectangle([46 * U, y, 150 * U, y + 16 * U], radius=6 * U, fill=CY)
        col = MG if i != 1 else CY
        d.rounded_rectangle([168 * U, y - 6 * U, 214 * U, y + 22 * U], radius=14 * U, outline=col, width=5 * U)


def a_incident(d):  # clipboard with tick boxes
    d.rounded_rectangle([56 * U, 48 * U, 200 * U, 214 * U], radius=14 * U, outline=CY, width=8 * U)
    d.rounded_rectangle([100 * U, 36 * U, 156 * U, 62 * U], radius=8 * U, fill=MG)
    for i in range(3):
        y = (92 + i * 38) * U
        d.rectangle([78 * U, y, 100 * U, y + 22 * U], outline=MG, width=4 * U)
        d.rounded_rectangle([114 * U, y + 6 * U, 180 * U, y + 16 * U], radius=4 * U, fill=CY)


def a_tutor(d):  # question mark drawn from an arc, stem and dot
    d.arc([C[0] - 50 * U, 44 * U, C[0] + 50 * U, 144 * U], start=180, end=60, fill=CY, width=14 * U)
    d.line([(C[0] + 24 * U, 128 * U), (C[0], 160 * U), (C[0], 176 * U)], fill=CY, width=14 * U, joint="curve")
    d.ellipse([C[0] - 10 * U, 196 * U, C[0] + 10 * U, 216 * U], fill=MG)


def a_distill(d):  # funnel turning a wide top into a narrow spout
    d.polygon([(50 * U, 50 * U), (206 * U, 50 * U), (146 * U, 124 * U), (146 * U, 170 * U),
               (110 * U, 190 * U), (110 * U, 124 * U)], outline=CY, width=8 * U)
    d.rounded_rectangle([96 * U, 204 * U, 160 * U, 216 * U], radius=5 * U, fill=MG)


def a_cards(d):  # two stacked cards
    d.rounded_rectangle([78 * U, 44 * U, 206 * U, 176 * U], radius=14 * U, outline=MG, width=7 * U)
    d.rounded_rectangle([50 * U, 80 * U, 178 * U, 212 * U], radius=14 * U, fill=BG, outline=CY, width=8 * U)
    d.rounded_rectangle([74 * U, 116 * U, 154 * U, 130 * U], radius=5 * U, fill=MG)
    d.rounded_rectangle([74 * U, 146 * U, 130 * U, 160 * U], radius=5 * U, fill=CY)


def a_morning(d):  # sun rising over a horizon
    d.pieslice([C[0] - 60 * U, 80 * U, C[0] + 60 * U, 200 * U], start=180, end=360, fill=MG)
    for a in (-150, -120, -90, -60, -30):
        r = math.radians(a)
        d.line([(C[0] + 76 * U * math.cos(r), 140 * U + 76 * U * math.sin(r)),
                (C[0] + 98 * U * math.cos(r), 140 * U + 98 * U * math.sin(r))], fill=CY, width=8 * U)
    d.rounded_rectangle([40 * U, 150 * U, 216 * U, 162 * U], radius=5 * U, fill=CY)


def a_matrix(d):  # 3x3 grid with one highlighted cell
    x0, y0, cell, gap = 50, 50, 46, 8
    for r in range(3):
        for c in range(3):
            x = (x0 + c * (cell + gap)) * U
            y = (y0 + r * (cell + gap)) * U
            box = [x, y, x + cell * U, y + cell * U]
            if (r, c) == (1, 2):
                d.rounded_rectangle(box, radius=8 * U, fill=MG)
            else:
                d.rounded_rectangle(box, radius=8 * U, outline=CY, width=5 * U)


def a_followup(d):  # checklist with ticks
    for i in range(3):
        y = (62 + i * 52) * U
        d.rounded_rectangle([48 * U, y, 84 * U, y + 36 * U], radius=6 * U, outline=CY, width=5 * U)
        if i < 2:
            d.line([(56 * U, y + 18 * U), (64 * U, y + 27 * U), (78 * U, y + 9 * U)], fill=MG, width=6 * U, joint="curve")
        d.rounded_rectangle([102 * U, y + 12 * U, (206 - i * 20) * U, y + 24 * U], radius=5 * U, fill=CY)


def a_technical(d):  # angle brackets around a slash
    d.line([(92 * U, 70 * U), (48 * U, 128 * U), (92 * U, 186 * U)], fill=CY, width=12 * U, joint="curve")
    d.line([(164 * U, 70 * U), (208 * U, 128 * U), (164 * U, 186 * U)], fill=CY, width=12 * U, joint="curve")
    d.line([(146 * U, 60 * U), (110 * U, 196 * U)], fill=MG, width=10 * U)


def a_plain(d):  # dense lines becoming one clear line
    for i, w in enumerate((150, 120, 140)):
        y = (56 + i * 26) * U
        d.rounded_rectangle([52 * U, y, (52 + w) * U, y + 10 * U], radius=4 * U, fill=MG)
    d.line([(128 * U, 140 * U), (128 * U, 166 * U)], fill=CY, width=6 * U)
    d.polygon([(112 * U, 160 * U), (144 * U, 160 * U), (128 * U, 180 * U)], fill=CY)
    d.rounded_rectangle([52 * U, 192 * U, 204 * U, 210 * U], radius=8 * U, fill=CY)


def a_structure(d):  # outline tree
    d.rounded_rectangle([88 * U, 44 * U, 168 * U, 76 * U], radius=8 * U, fill=MG)
    d.line([(128 * U, 76 * U), (128 * U, 110 * U)], fill=CY, width=6 * U)
    d.line([(66 * U, 110 * U), (190 * U, 110 * U)], fill=CY, width=6 * U)
    for x in (66, 190):
        d.line([(x * U, 110 * U), (x * U, 140 * U)], fill=CY, width=6 * U)
        d.rounded_rectangle([(x - 32) * U, 140 * U, (x + 32) * U, 172 * U], radius=8 * U, outline=CY, width=6 * U)
    d.rounded_rectangle([34 * U, 188 * U, 98 * U, 214 * U], radius=6 * U, outline=MG, width=5 * U)
    d.line([(66 * U, 172 * U), (66 * U, 188 * U)], fill=CY, width=5 * U)


def a_service(d):  # gear-like ring with teeth and a core
    for i in range(8):
        a = math.pi * i / 4
        d.line([(C[0] + 62 * U * math.cos(a), C[1] + 62 * U * math.sin(a)),
                (C[0] + 92 * U * math.cos(a), C[1] + 92 * U * math.sin(a))], fill=CY, width=18 * U)
    ring(d, C, 64 * U, 12 * U, CY)
    d.ellipse([C[0] - 22 * U, C[1] - 22 * U, C[0] + 22 * U, C[1] + 22 * U], fill=MG)


def a_backup(d):  # circular arrow around stacked copies
    d.arc([48 * U, 48 * U, 208 * U, 208 * U], start=300, end=240, fill=CY, width=12 * U)
    d.polygon([(196 * U, 62 * U), (214 * U, 104 * U), (172 * U, 96 * U)], fill=CY)
    for i, col in enumerate((MG, CY, MG)):
        y = (100 + i * 22) * U
        d.rounded_rectangle([92 * U, y, 164 * U, y + 14 * U], radius=5 * U, fill=col)


def a_script(d):  # window with a prompt and lines
    d.rounded_rectangle([42 * U, 52 * U, 214 * U, 204 * U], radius=14 * U, outline=CY, width=8 * U)
    d.line([42 * U, 84 * U, 214 * U, 84 * U], fill=CY, width=5 * U)
    d.line([(70 * U, 112 * U), (96 * U, 134 * U), (70 * U, 156 * U)], fill=MG, width=9 * U, joint="curve")
    d.rounded_rectangle([110 * U, 150 * U, 160 * U, 160 * U], radius=4 * U, fill=MG)
    d.rounded_rectangle([70 * U, 176 * U, 186 * U, 186 * U], radius=4 * U, fill=CY)


# pack id -> list of (bot id, drawing function)
DESIGNS = {
    "qa-auditor-starter": [("qa-auditor", a_qa)],
    "fleet-droidcommand-coach": [("droidcommand-coach", a_coach)],
    "fleet-victorfiles-organizer": [("victorfiles-organizer", a_files)],
    "fleet-victorlinux-admin": [("victorlinux-admin", a_linux)],
    "fleet-android-crash-triage": [("android-crash-triage", a_triage)],
    "fleet-pack-author": [("pack-author", a_pack)],
    "fleet-readme-polisher": [("readme-polisher", a_readme)],
    "fleet-release-notes": [("release-notes-writer", a_release)],
    "fleet-shizukuv-explainer": [("shizukuv-explainer", a_shizuku)],
    "privacy-security-review": [("threat-model-reviewer", a_threat), ("permission-auditor", a_permission),
                                ("incident-checklist", a_incident)],
    "study-deep-research": [("socratic-tutor", a_tutor), ("paper-distiller", a_distill),
                            ("flashcard-builder", a_cards)],
    "daily-planning-triage": [("morning-brief", a_morning), ("decision-matrix", a_matrix),
                              ("meeting-follow-up", a_followup)],
    "writing-editorial-desk": [("technical-editor", a_technical), ("plain-english-rewriter", a_plain),
                               ("structure-tone-editor", a_structure)],
    "self-hosting-ops": [("service-troubleshooter", a_service), ("backup-restore-planner", a_backup),
                         ("shell-script-reviewer", a_script)],
}


def main():
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "packs")
    only = set(sys.argv[1:])  # optional pack ids; default is every pack
    for pack, bots in DESIGNS.items():
        if only and pack not in only:
            continue
        for bot, fn in bots:
            im, d = canvas()
            frame(d)
            fn(d)
            im = glow(im, None).resize((S, S), Image.LANCZOS)
            out = os.path.join(root, pack, "avatar-%s.png" % bot)
            im.save(out, optimize=True)
            print(out, os.path.getsize(out))


if __name__ == "__main__":
    main()
