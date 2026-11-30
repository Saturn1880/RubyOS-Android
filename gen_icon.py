#!/usr/bin/env python3
"""Generate the RubyOS launcher icon set: a faceted ruby gem (brand red
#FF1F3D family) on near-black #1A0408, matching the OS's ruby motif.

Outputs:
  icon-src/ruby-gem-512.png            — store listing icon (full composition)
  res/mipmap-*/ic_launcher.png         — legacy launcher icons (full composition)
  res/mipmap-*/ic_launcher_round.png   — round-masked variants
  res/mipmap-*/ic_launcher_foreground.png — gem only, transparent, adaptive-icon sized
"""
from PIL import Image, ImageDraw, ImageFilter
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(ROOT, 'res')
SRC = os.path.join(ROOT, 'icon-src')
os.makedirs(SRC, exist_ok=True)

BG = (26, 4, 8)            # #1A0408
RED = (255, 31, 61)        # #FF1F3D
RED_LIGHT = (255, 92, 116)
RED_PINK = (255, 138, 155)
RED_MID = (224, 16, 48)
RED_DARK = (196, 24, 47)
RED_DEEP = (125, 11, 25)


def draw_gem(size):
    """Draw the faceted gem alone (transparent background) at `size` px."""
    S = size
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, 'RGBA')
    # gem occupies the middle ~68% — inside the adaptive-icon safe zone
    cx, top, girdle_y, tip_y = S * 0.50, S * 0.185, S * 0.44, S * 0.83
    tl, tr = S * 0.315, S * 0.685          # table (top edge) corners
    gl, gr = S * 0.175, S * 0.825          # girdle corners
    # soft red glow behind the gem
    glow = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.polygon([(tl, top), (tr, top), (gr, girdle_y), (cx, tip_y), (gl, girdle_y)],
               fill=(255, 31, 61, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(S * 0.045))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img, 'RGBA')
    # pavilion (lower triangle fan)
    d.polygon([(gl, girdle_y), (S * 0.36, girdle_y), (cx, tip_y)], fill=RED_DARK + (255,))
    d.polygon([(S * 0.36, girdle_y), (S * 0.64, girdle_y), (cx, tip_y)], fill=RED + (255,))
    d.polygon([(S * 0.64, girdle_y), (gr, girdle_y), (cx, tip_y)], fill=RED_DEEP + (255,))
    # crown sides
    d.polygon([(tl, top), (gl, girdle_y), (S * 0.36, girdle_y), (S * 0.385, top)], fill=RED_MID + (255,))
    d.polygon([(tr, top), (gr, girdle_y), (S * 0.64, girdle_y), (S * 0.615, top)], fill=RED_DARK + (255,))
    # table (top centre facet, lightest)
    d.polygon([(S * 0.385, top), (S * 0.615, top), (S * 0.64, girdle_y), (S * 0.36, girdle_y)],
              fill=RED_LIGHT + (255,))
    # facet edge lines
    line_hi = (255, 255, 255, 110)
    line_lo = (90, 2, 12, 130)
    for pts in [[(tl, top), (gl, girdle_y)], [(tr, top), (gr, girdle_y)],
                [(gl, girdle_y), (gr, girdle_y)], [(S * 0.36, girdle_y), (cx, tip_y)],
                [(S * 0.64, girdle_y), (cx, tip_y)], [(tl, top), (tr, top)],
                [(S * 0.385, top), (S * 0.36, girdle_y)], [(S * 0.615, top), (S * 0.64, girdle_y)]]:
        d.line(pts, fill=line_hi, width=max(2, S // 170))
    d.line([(tl, top), (S * 0.385, top)], fill=line_lo, width=max(2, S // 170))
    d.line([(tr, top), (S * 0.615, top)], fill=line_lo, width=max(2, S // 170))
    # table gloss
    gloss = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    gd2 = ImageDraw.Draw(gloss)
    gd2.polygon([(S * 0.40, top + S * 0.012), (S * 0.52, top + S * 0.012),
                 (S * 0.47, girdle_y - S * 0.02), (S * 0.385, girdle_y - S * 0.02)],
                fill=(255, 255, 255, 60))
    img.alpha_composite(gloss)
    d = ImageDraw.Draw(img, 'RGBA')
    # sparkle (4-point star) at upper-left of the table
    sx, sy, r1, r2 = S * 0.415, S * 0.265, S * 0.055, S * 0.013
    d.polygon([(sx, sy - r1), (sx + r2, sy - r2), (sx + r1, sy), (sx + r2, sy + r2),
               (sx, sy + r1), (sx - r2, sy + r2), (sx - r1, sy), (sx - r2, sy - r2)],
              fill=(255, 255, 255, 235))
    return img


def full_icon(size):
    """Full composition: near-black background with a subtle radial glow + gem."""
    img = Image.new('RGBA', (size, size), BG + (255,))
    glow = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-size * 0.25, -size * 0.35, size * 1.25, size * 0.95], fill=(255, 31, 61, 46))
    glow = glow.filter(ImageFilter.GaussianBlur(size * 0.12))
    img.alpha_composite(glow)
    img.alpha_composite(draw_gem(size))
    return img.convert('RGB')


def round_icon(size):
    img = full_icon(size).convert('RGBA')
    mask = Image.new('L', (size, size), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([0, 0, size, size], fill=255)
    img.putalpha(mask)
    return img


DENS = {  # density -> (legacy icon px, adaptive foreground px)
    'mdpi': (48, 108), 'hdpi': (72, 162), 'xhdpi': (96, 216),
    'xxhdpi': (144, 324), 'xxxhdpi': (192, 432),
}

master = full_icon(1024)
master.resize((512, 512), Image.LANCZOS).save(os.path.join(SRC, 'ruby-gem-512.png'))
gem_master = draw_gem(864)

for dens, (legacy, fg) in DENS.items():
    outdir = os.path.join(RES, f'mipmap-{dens}')
    os.makedirs(outdir, exist_ok=True)
    master.resize((legacy, legacy), Image.LANCZOS).save(os.path.join(outdir, 'ic_launcher.png'))
    round_icon(1024).resize((legacy, legacy), Image.LANCZOS).save(os.path.join(outdir, 'ic_launcher_round.png'))
    gem_master.resize((fg, fg), Image.LANCZOS).save(os.path.join(outdir, 'ic_launcher_foreground.png'))
    print(dens, 'ok')

print('store icon:', os.path.join(SRC, 'ruby-gem-512.png'))
