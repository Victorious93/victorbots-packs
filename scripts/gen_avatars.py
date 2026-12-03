#!/usr/bin/env python3
"""Generates the original neon avatars for the official packs (256x256 PNG, no third-party art).

Usage: python3 scripts/gen_avatars.py   (rewrites packs/*/avatar-*.png deterministically)
Palette: background #0B0F1A, accents #00E5FF and #FF2BD6.
"""
import math
import os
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


DESIGNS = {
    "qa-auditor-starter": ("qa-auditor", a_qa),
    "fleet-droidcommand-coach": ("droidcommand-coach", a_coach),
    "fleet-victorfiles-organizer": ("victorfiles-organizer", a_files),
    "fleet-victorlinux-admin": ("victorlinux-admin", a_linux),
    "fleet-android-crash-triage": ("android-crash-triage", a_triage),
    "fleet-pack-author": ("pack-author", a_pack),
    "fleet-readme-polisher": ("readme-polisher", a_readme),
    "fleet-release-notes": ("release-notes-writer", a_release),
    "fleet-shizukuv-explainer": ("shizukuv-explainer", a_shizuku),
}


def main():
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "packs")
    for pack, (bot, fn) in DESIGNS.items():
        im, d = canvas()
        frame(d)
        fn(d)
        im = glow(im, None).resize((S, S), Image.LANCZOS)
        out = os.path.join(root, pack, "avatar-%s.png" % bot)
        im.save(out, optimize=True)
        print(out, os.path.getsize(out))


if __name__ == "__main__":
    main()
