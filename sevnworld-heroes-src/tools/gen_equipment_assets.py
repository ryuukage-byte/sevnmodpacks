"""Generates all custom 3D Armor textures (128x64 outer + 64x32 inner),
28 detailed 32x32 armor inventory icons, and 7 thick multi-depth 3D sculpted voxel weapons
(+ 3 bow draw stages for Windstring) for sevnworld_heroes.

Also renders 2 visual QA preview sheets into tools/preview/ (and optional --preview-dir)
so every icon, armor texture, and 3D weapon can be inspected before shipping.

Run from sevnworld-heroes-src:
    python -I tools/gen_equipment_assets.py [--preview-dir <path>]
"""
import argparse
import json
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw

NS = "sevnworld_heroes"
RES = os.path.join("src", "main", "resources")
ASSETS = os.path.join(RES, "assets", NS)
TEX_ARMOR = os.path.join(ASSETS, "textures", "models", "armor")
TEX_ITEM = os.path.join(ASSETS, "textures", "item")
MOD_ITEM = os.path.join(ASSETS, "models", "item")

for d in (TEX_ARMOR, TEX_ITEM, MOD_ITEM):
    os.makedirs(d, exist_ok=True)


def rgb(hex_str: str, a: int = 255) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def shade(c: tuple[int, int, int, int], factor: float) -> tuple[int, int, int, int]:
    return (
        max(0, min(255, int(c[0] * factor))),
        max(0, min(255, int(c[1] * factor))),
        max(0, min(255, int(c[2] * factor))),
        c[3],
    )


def blend(c1, c2, t: float):
    return (
        int(c1[0] * (1 - t) + c2[0] * t),
        int(c1[1] * (1 - t) + c2[1] * t),
        int(c1[2] * (1 - t) + c2[2] * t),
        int(c1[3] * (1 - t) + c2[3] * t),
    )


# Exact palettes extracted from the SevnWorld Legendary Heroes concept sheet
PALETTES = {
    "berserker": {
        "primary": rgb("#9B2226"),    # Crimson Nordic plate
        "dark":    rgb("#2B2326"),    # Forged dark iron
        "trim":    rgb("#E9E2D8"),    # Snow-white fur / bone
        "accent":  rgb("#723D28"),    # War leather
        "glow":    rgb("#FF3B3B"),    # Bloodrage ember
        "metal":   rgb("#8F949C"),    # Runed steel edge
    },
    "druid": {
        "primary": rgb("#3B6E34"),    # Forest moss green
        "dark":    rgb("#4E3524"),    # Living bark brown
        "trim":    rgb("#F4A4C0"),    # Sakura blossom pink
        "accent":  rgb("#82B84A"),    # Fresh leaf highlight
        "glow":    rgb("#76F06A"),    # Nature sap emerald
        "metal":   rgb("#A68C63"),    # Antler wood
    },
    "knight": {
        "primary": rgb("#274B9A"),    # Royal cobalt blue
        "dark":    rgb("#2C3446"),    # Tempered slate steel
        "trim":    rgb("#E5B84B"),    # Royal gold filigree
        "accent":  rgb("#A5242B"),    # Heroic crimson cape
        "glow":    rgb("#69C9FF"),    # Oath azure energy
        "metal":   rgb("#CFD9E8"),    # Polished silver plate
    },
    "mage": {
        "primary": rgb("#231A44"),    # Midnight indigo robe
        "dark":    rgb("#151029"),    # Deep void cloth
        "trim":    rgb("#8658E6"),    # Arcane violet trim
        "accent":  rgb("#C6D0EB"),    # Silver rune clasp
        "glow":    rgb("#76EAFF"),    # Arcane crystal cyan
        "metal":   rgb("#4C3C78"),    # Enchanted amethyst metal
    },
    "paladin": {
        "primary": rgb("#EAEFF7"),    # Ivory radiant plate
        "dark":    rgb("#264694"),    # Royal blue tabard
        "trim":    rgb("#E8B944"),    # Dawn gold plating
        "accent":  rgb("#424C63"),    # Under-mail steel
        "glow":    rgb("#FFE985"),    # Dawn light glow
        "metal":   rgb("#F5D376"),    # Bright gilded gold
    },
    "ranger": {
        "primary": rgb("#2F5A33"),    # Deep pine cloak
        "dark":    rgb("#4F3725"),    # Woodland leather
        "trim":    rgb("#DDD4C0"),    # Cream fur & horn wrap
        "accent":  rgb("#C99E46"),    # Brass buckles
        "glow":    rgb("#77F77A"),    # Wind emerald glow
        "metal":   rgb("#876749"),    # Carved recurve wood
    },
    "rogue": {
        "primary": rgb("#2A2F3D"),    # Shadow slate cloak
        "dark":    rgb("#161822"),    # Obsidian leather
        "trim":    rgb("#6F7A94"),    # Brushed dagger steel
        "accent":  rgb("#5E3A87"),    # Shadowstep amethyst trim
        "glow":    rgb("#B47AFF"),    # Night-edge violet glow
        "metal":   rgb("#95A0B8"),    # Honed steel
    },
}


# =============================================================================
# 1. TEXTURED PAINTING HELPERS FOR ARMOR ATLAS (128x64 outer & 64x32 inner)
# =============================================================================

def paint_panel(img: Image.Image, x0: int, y0: int, w: int, h: int,
                base, border=None, highlight=None, grain: float = 0.06, pattern: str = "plate"):
    """Paints a richly shaded metallic/cloth/fur/bark UV rectangle with crisp bevels."""
    px = img.load()
    W, H = img.size
    for dy in range(h):
        for dx in range(w):
            x, y = x0 + dx, y0 + dy
            if not (0 <= x < W and 0 <= y < H):
                continue
            # Deterministic micro-grain
            n = (((x * 37 + y * 17) ^ (x * 13)) & 15) / 15.0 - 0.5
            # Vertical bevel gradient
            v = 1.08 - 0.18 * (dy / max(1, h - 1))
            if pattern == "fur":
                v += 0.14 * math.sin(dx * 1.9 + dy * 0.7)
            elif pattern == "bark":
                v += 0.15 * math.sin(dx * 1.4) + 0.05 * math.cos(dy * 0.8)
            elif pattern == "cloth":
                v += 0.07 * math.sin(dx * 0.9)
            c = shade(base, v + n * grain)
            if border and (dx == 0 or dy == 0 or dx == w - 1 or dy == h - 1):
                c = shade(border, 1.05 if (dy == 0 or dx == 0) else 0.85)
            elif highlight and dy == 1 and 1 <= dx <= w - 2:
                c = blend(c, highlight, 0.45)
            px[x, y] = c


def paint_box_uv(img: Image.Image, u: int, v: int, bw: int, bh: int, bd: int,
                 base, border=None, highlight=None, pattern: str = "plate"):
    """Paints all 6 Minecraft box UV faces for a cube of size (bw, bh, bd) at texOffs(u, v)."""
    # Top & bottom
    paint_panel(img, u + bd, v, bw, bd, shade(base, 1.12), border, highlight, pattern=pattern)
    paint_panel(img, u + bd + bw, v, bw, bd, shade(base, 0.78), border, None, pattern=pattern)
    # 4 sides (right, front, left, back)
    paint_panel(img, u, v + bd, bd, bh, shade(base, 0.92), border, highlight, pattern=pattern)
    paint_panel(img, u + bd, v + bd, bw, bh, base, border, highlight, pattern=pattern)
    paint_panel(img, u + bd + bw, v + bd, bd, bh, shade(base, 0.92), border, highlight, pattern=pattern)
    paint_panel(img, u + bd + bw + bd, v + bd, bw, bh, shade(base, 0.86), border, None, pattern=pattern)


def generate_armor_textures(hero: str):
    pal = PALETTES[hero]
    # ------------------------------------------------------------------
    # OUTER LAYER: 128x64 (<hero>_layer_1.png) — Helmet, Chestplate, Boots + 3D Ornaments
    # ------------------------------------------------------------------
    outer = Image.new("RGBA", (128, 64), (0, 0, 0, 0))
    px = outer.load()

    # Pattern choice per hero
    body_pat = "cloth" if hero in ("mage", "ranger", "rogue") else ("bark" if hero == "druid" else "plate")
    helm_base = pal["metal"] if hero in ("knight", "paladin") else pal["primary"]
    chest_base = pal["primary"]

    # Standard Humanoid Base UVs (0..63, 0..31)
    # Head (0, 0) 8x8x8
    paint_box_uv(outer, 0, 0, 8, 8, 8, helm_base, pal["trim"], pal["metal"], pattern=body_pat)
    # Carve face opening on front of helmet (x=8..15, y=8..15) so player's eyes/face read cleanly!
    for y in range(10, 14):
        for x in range(9, 15):
            if hero in ("knight", "paladin"):
                # Visor slit with subtle glow eyes
                px[x, y] = pal["dark"] if y in (11, 12) else shade(pal["metal"], 0.95)
            else:
                px[x, y] = (0, 0, 0, 0)
    # Glowing eyes / visor accent on helmet front
    if hero in ("knight", "paladin"):
        px[10, 11] = pal["glow"]
        px[13, 11] = pal["glow"]
    # Center brow crest jewel on helmet
    px[11, 9] = pal["glow"]
    px[12, 9] = pal["glow"]

    # Chest Body (16, 16) 8x12x4
    paint_box_uv(outer, 16, 16, 8, 12, 4, chest_base, pal["trim"], pal["metal"], pattern=body_pat)
    # Front chest emblem (x=20..27, y=20..31)
    for y in range(22, 29):
        px[23, y] = pal["trim"]
        px[24, y] = pal["trim"]
    for x in range(22, 26):
        px[x, 24] = pal["trim"]
    px[23, 24] = pal["glow"]
    px[24, 24] = pal["glow"]
    # Belt across waist (y=29..30)
    for x in range(16, 40):
        px[x, 29] = pal["dark"]
        px[x, 30] = pal["accent"]
    px[23, 29] = pal["trim"]
    px[24, 29] = pal["trim"]

    # Arms (40, 16) 4x12x4
    paint_box_uv(outer, 40, 16, 4, 12, 4, shade(chest_base, 0.95), pal["trim"], pal["metal"], pattern=body_pat)
    # Bracer / cuff highlight near wrists (y=28..30)
    for x in range(40, 56):
        px[x, 28] = pal["trim"]
        px[x, 29] = pal["dark"]
        px[x, 30] = pal["glow"] if (x % 4 == 1) else pal["trim"]

    # Boots on standard legs (0, 16) 4x12x4 (lower portion y=24..31)
    paint_box_uv(outer, 0, 16, 4, 12, 4, pal["dark"], pal["trim"], pal["metal"], pattern="plate")
    for y in range(20, 25):
        for x in range(0, 16):
            px[x, y] = (0, 0, 0, 0)  # Keep upper thigh clean so leggings show through!

    # Shared 3D Sculpted Boot Cuffs & Sabaton Toes (0..63, 32..47)
    boot_pat = "fur" if hero in ("berserker", "ranger") else ("bark" if hero == "druid" else "plate")
    paint_box_uv(outer, 0, 34, 5, 3, 5, pal["trim"] if boot_pat == "fur" else pal["primary"], pal["dark"], pal["metal"], pattern=boot_pat)
    paint_box_uv(outer, 20, 34, 4, 3, 2, pal["metal"] if hero in ("knight", "paladin") else pal["dark"], pal["trim"], pal["glow"])

    # Hero-Specific 3D Ornament Atlas (x=64..127, y=0..63) matching HeroArmorModels.java
    if hero == "berserker":
        paint_box_uv(outer, 64, 0, 10, 2, 10, pal["dark"], pal["trim"], pal["metal"])
        paint_box_uv(outer, 64, 14, 3, 2, 9, pal["trim"], pal["accent"], pal["trim"], pattern="fur")
        paint_box_uv(outer, 96, 0, 4, 3, 3, pal["trim"], pal["dark"], pal["trim"], pattern="bark")   # Horn base
        paint_box_uv(outer, 96, 8, 3, 5, 3, shade(pal["trim"], 0.92), pal["dark"], pal["trim"])     # Horn tip
        paint_box_uv(outer, 64, 28, 12, 4, 7, pal["trim"], shade(pal["trim"], 0.72), pal["trim"], pattern="fur")  # Snow fur mantle
        paint_box_uv(outer, 64, 42, 9, 4, 7, pal["accent"], pal["trim"], pal["glow"])               # War belt
        paint_box_uv(outer, 102, 26, 6, 5, 6, pal["primary"], pal["trim"], pal["metal"])            # Spiked pauldrons
        paint_box_uv(outer, 110, 40, 2, 2, 2, pal["metal"], pal["dark"], pal["trim"])               # Spikes
    elif hero == "druid":
        paint_box_uv(outer, 64, 0, 10, 3, 10, pal["dark"], pal["accent"], pal["glow"], pattern="bark")
        paint_box_uv(outer, 96, 0, 2, 7, 2, pal["metal"], pal["dark"], pal["accent"], pattern="bark")
        paint_box_uv(outer, 96, 10, 3, 2, 2, pal["metal"], pal["dark"], pal["accent"], pattern="bark")
        paint_box_uv(outer, 108, 0, 4, 4, 4, pal["trim"], shade(pal["trim"], 0.78), rgb("#FFD6E6"), pattern="fur")  # Sakura cluster
        paint_box_uv(outer, 108, 12, 3, 3, 3, pal["trim"], pal["accent"], rgb("#FFD6E6"), pattern="fur")
        paint_box_uv(outer, 64, 28, 11, 4, 7, pal["primary"], pal["accent"], pal["glow"], pattern="fur")
        paint_box_uv(outer, 64, 42, 9, 5, 6, pal["dark"], pal["primary"], pal["accent"], pattern="bark")
        paint_box_uv(outer, 102, 26, 5, 5, 6, pal["primary"], pal["dark"], pal["accent"], pattern="bark")
    elif hero == "knight":
        paint_box_uv(outer, 64, 0, 10, 4, 2, pal["metal"], pal["trim"], rgb("#FFFFFF"))              # Visor
        paint_box_uv(outer, 64, 10, 3, 3, 8, pal["primary"], pal["trim"], pal["glow"])              # Crest plume
        paint_box_uv(outer, 92, 0, 3, 6, 3, pal["accent"], pal["trim"], pal["glow"])                # Back plume tail
        paint_box_uv(outer, 64, 28, 10, 3, 7, pal["metal"], pal["trim"], rgb("#FFFFFF"))            # Collar
        paint_box_uv(outer, 64, 40, 9, 15, 2, pal["accent"], pal["trim"], shade(pal["accent"], 1.2), pattern="cloth")  # Crimson cape
        paint_box_uv(outer, 102, 26, 6, 6, 6, pal["metal"], pal["trim"], pal["primary"])            # Royal pauldrons
    elif hero == "mage":
        paint_box_uv(outer, 64, 0, 15, 2, 15, pal["primary"], pal["trim"], pal["glow"], pattern="cloth")  # Wide brim
        paint_box_uv(outer, 64, 18, 9, 5, 9, pal["primary"], pal["trim"], pal["glow"], pattern="cloth")   # Hat crown
        # Glowing violet/cyan hatband
        for x in range(64, 100):
            for y in range(29, 31):
                if 0 <= x < 128 and 0 <= y < 64:
                    px[x, y] = pal["glow"] if (x % 3 == 0) else pal["trim"]
        paint_box_uv(outer, 100, 18, 5, 6, 5, pal["dark"], pal["trim"], pal["glow"], pattern="cloth")     # Pointed tip
        paint_box_uv(outer, 64, 34, 11, 4, 7, pal["primary"], pal["accent"], pal["glow"], pattern="cloth")
        paint_box_uv(outer, 64, 46, 8, 6, 6, pal["dark"], pal["trim"], pal["glow"], pattern="cloth")
        paint_box_uv(outer, 102, 32, 5, 4, 6, pal["metal"], pal["accent"], pal["glow"])
        paint_box_uv(outer, 102, 44, 5, 3, 6, pal["primary"], pal["trim"], pal["glow"], pattern="cloth")
    elif hero == "paladin":
        paint_box_uv(outer, 64, 0, 10, 3, 10, pal["trim"], pal["metal"], pal["glow"])               # Royal crown
        paint_box_uv(outer, 104, 0, 3, 3, 2, pal["metal"], pal["trim"], pal["glow"])                # Center prong
        paint_box_uv(outer, 104, 6, 2, 2, 2, pal["metal"], pal["trim"], pal["glow"])                # Side prongs
        paint_box_uv(outer, 64, 28, 11, 4, 7, pal["primary"], pal["trim"], pal["glow"])             # Gorget
        paint_box_uv(outer, 64, 40, 8, 6, 7, pal["dark"], pal["trim"], pal["glow"], pattern="cloth")# Blue/gold tabard
        paint_box_uv(outer, 100, 24, 6, 6, 7, pal["primary"], pal["trim"], pal["glow"])             # Winged pauldrons
        paint_box_uv(outer, 102, 40, 3, 3, 4, pal["trim"], pal["metal"], pal["glow"])               # Pauldron wingtips
    elif hero == "ranger":
        paint_box_uv(outer, 64, 0, 10, 3, 11, pal["primary"], pal["dark"], pal["accent"], pattern="cloth")  # Hood
        paint_box_uv(outer, 64, 16, 7, 5, 3, pal["primary"], pal["dark"], pal["accent"], pattern="cloth")   # Hood drape
        paint_box_uv(outer, 64, 28, 11, 4, 7, pal["trim"], shade(pal["trim"], 0.78), pal["trim"], pattern="fur")  # Fur collar
        paint_box_uv(outer, 102, 26, 4, 10, 3, pal["dark"], pal["accent"], pal["metal"], pattern="bark")    # Quiver
        paint_box_uv(outer, 106, 14, 1, 3, 1, pal["trim"], pal["glow"], pal["trim"])                        # Arrow 1
        paint_box_uv(outer, 112, 14, 1, 3, 1, pal["glow"], pal["trim"], pal["glow"])                        # Arrow 2
        paint_box_uv(outer, 118, 14, 1, 3, 1, pal["trim"], pal["glow"], pal["trim"])                        # Arrow 3
        paint_box_uv(outer, 102, 42, 5, 5, 6, pal["primary"], pal["trim"], pal["accent"], pattern="cloth")
    elif hero == "rogue":
        paint_box_uv(outer, 64, 0, 10, 3, 10, pal["dark"], pal["accent"], pal["trim"], pattern="cloth")
        paint_box_uv(outer, 64, 15, 6, 5, 3, pal["primary"], pal["dark"], pal["accent"], pattern="cloth")
        paint_box_uv(outer, 64, 28, 10, 3, 7, pal["accent"], pal["dark"], pal["glow"], pattern="cloth")
        paint_box_uv(outer, 64, 42, 3, 10, 1, pal["dark"], pal["accent"], pal["glow"], pattern="cloth")
        paint_box_uv(outer, 74, 42, 3, 9, 1, pal["primary"], pal["accent"], pal["glow"], pattern="cloth")
        paint_box_uv(outer, 102, 28, 5, 4, 6, pal["primary"], pal["metal"], pal["glow"])

    outer.save(os.path.join(TEX_ARMOR, f"{hero}_layer_1.png"))

    # ------------------------------------------------------------------
    # INNER LAYER: 64x32 (<hero>_layer_2.png) — Leggings
    # ------------------------------------------------------------------
    inner = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    ipx = inner.load()
    # Waistband (16, 16) 8x12x4 (only lower waist portion visible)
    paint_box_uv(inner, 16, 16, 8, 12, 4, pal["dark"], pal["trim"], pal["accent"], pattern=body_pat)
    for y in range(16, 26):
        for x in range(16, 40):
            ipx[x, y] = (0, 0, 0, 0)
    # Leggings greaves (0, 16) 4x12x4
    paint_box_uv(inner, 0, 16, 4, 12, 4, shade(pal["primary"], 0.9), pal["trim"], pal["metal"], pattern=body_pat)
    # Knee-plate accent around y=24..26
    for x in range(4, 8):
        ipx[x, 24] = pal["trim"]
        ipx[x, 25] = pal["metal"]
        ipx[x, 26] = pal["dark"]
    ipx[5, 25] = pal["glow"]
    ipx[6, 25] = pal["glow"]
    inner.save(os.path.join(TEX_ARMOR, f"{hero}_layer_2.png"))
    return outer, inner


# =============================================================================
# 2. HIGH-CRAFT 32x32 ARMOR INVENTORY ICONS (28 items)
# =============================================================================

def draw_outline(img: Image.Image, outline_color=(18, 16, 22, 255)):
    """Adds a crisp 1px dark silhouette outline around non-transparent pixels."""
    w, h = img.size
    src = img.load()
    out = img.copy()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + ox, y + oy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 180:
                        dst[x, y] = outline_color
                        break
    return out


def generate_armor_icons(hero: str) -> dict[str, Image.Image]:
    pal = PALETTES[hero]
    icons = {}

    # --- HELMET ICON (32x32) ---
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    helm_col = pal["metal"] if hero in ("knight", "paladin") else pal["primary"]
    if hero == "mage":
        # Iconic wide-brimmed pointed wizard hat
        d.polygon([(16, 3), (23, 8), (20, 18), (11, 18), (13, 9)], fill=pal["primary"])
        d.polygon([(16, 4), (21, 8), (19, 17), (15, 17)], fill=shade(pal["primary"], 1.25))
        d.rectangle([10, 17, 21, 19], fill=pal["trim"])
        d.rectangle([14, 17, 17, 19], fill=pal["glow"])
        d.polygon([(3, 21), (28, 21), (26, 25), (5, 25)], fill=pal["dark"])
        d.rectangle([4, 21, 27, 22], fill=pal["trim"])
    else:
        # Base dome
        d.rounded_rectangle([8, 10, 23, 24], radius=4, fill=helm_col)
        d.rectangle([9, 11, 22, 13], fill=shade(helm_col, 1.2))
        d.rectangle([8, 22, 23, 24], fill=pal["trim"])
        # Face / visor
        d.rectangle([11, 16, 20, 21], fill=pal["dark"])
        d.rectangle([12, 18, 14, 19], fill=pal["glow"])
        d.rectangle([17, 18, 19, 19], fill=pal["glow"])
        d.rectangle([15, 11, 16, 22], fill=pal["trim"])
        if hero == "berserker":
            # Curved Viking horns + white fur crest
            d.polygon([(8, 14), (3, 11), (4, 6), (7, 9), (9, 12)], fill=pal["trim"])
            d.polygon([(23, 14), (28, 11), (27, 6), (24, 9), (22, 12)], fill=pal["trim"])
            d.rectangle([10, 8, 21, 11], fill=pal["trim"])
        elif hero == "druid":
            # Antlers + pink sakura flowers
            d.line([(9, 11), (5, 5), (3, 7)], fill=pal["metal"], width=2)
            d.line([(22, 11), (26, 5), (28, 7)], fill=pal["metal"], width=2)
            d.ellipse([2, 3, 8, 8], fill=pal["trim"])
            d.ellipse([23, 3, 29, 8], fill=pal["trim"])
            d.rectangle([10, 9, 21, 12], fill=pal["accent"])
        elif hero == "knight":
            # Plume crest
            d.polygon([(14, 3), (18, 3), (20, 10), (12, 10)], fill=pal["primary"])
            d.rectangle([15, 4, 17, 9], fill=pal["trim"])
        elif hero == "paladin":
            # Golden royal crown
            d.polygon([(8, 11), (8, 5), (12, 8), (16, 4), (20, 8), (23, 5), (23, 11)], fill=pal["trim"])
            d.rectangle([15, 6, 16, 9], fill=pal["glow"])
        elif hero == "ranger":
            # Hood drape
            d.polygon([(7, 11), (16, 6), (24, 11), (25, 24), (22, 24), (21, 13), (10, 13), (9, 24), (6, 24)], fill=pal["primary"])
            d.rectangle([9, 12, 22, 13], fill=pal["trim"])
        elif hero == "rogue":
            d.polygon([(7, 12), (16, 5), (24, 12), (24, 24), (7, 24)], fill=pal["dark"])
            d.rectangle([10, 16, 21, 20], fill=rgb("#0A0A12"))
            d.rectangle([12, 17, 14, 18], fill=pal["glow"])
            d.rectangle([17, 17, 19, 18], fill=pal["glow"])
            d.rectangle([8, 21, 23, 24], fill=pal["accent"])
    icons["helmet"] = draw_outline(im)

    # --- CHESTPLATE ICON (32x32) ---
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Shoulder pauldrons
    d.rounded_rectangle([3, 6, 11, 15], radius=2, fill=pal["metal"] if hero in ("knight", "paladin") else pal["primary"])
    d.rounded_rectangle([20, 6, 28, 15], radius=2, fill=pal["metal"] if hero in ("knight", "paladin") else pal["primary"])
    d.rectangle([4, 7, 10, 9], fill=pal["trim"])
    d.rectangle([21, 7, 27, 9], fill=pal["trim"])
    # Torso core
    d.rectangle([9, 8, 22, 26], fill=pal["primary"])
    d.rectangle([10, 9, 21, 11], fill=pal["trim"])
    # Center heroic emblem & core glow
    d.rectangle([14, 11, 17, 24], fill=pal["dark"] if hero == "paladin" else pal["trim"])
    d.rectangle([12, 14, 19, 16], fill=pal["trim"])
    d.rectangle([15, 14, 16, 16], fill=pal["glow"])
    # Belt
    d.rectangle([9, 22, 22, 25], fill=pal["dark"])
    d.rectangle([14, 22, 17, 25], fill=pal["trim"])
    if hero in ("berserker", "ranger"):
        d.rectangle([6, 7, 25, 11], fill=pal["trim"])  # Fur mantle
    elif hero == "druid":
        d.ellipse([4, 5, 9, 10], fill=pal["trim"])     # Sakura shoulder bud
        d.ellipse([22, 5, 27, 10], fill=pal["trim"])
    elif hero == "knight":
        d.polygon([(7, 24), (24, 24), (26, 29), (5, 29)], fill=pal["accent"])  # Cape hint
    icons["chestplate"] = draw_outline(im)

    # --- LEGGINGS ICON (32x32) ---
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 5, 23, 10], fill=pal["dark"])
    d.rectangle([8, 6, 23, 8], fill=pal["trim"])
    d.rectangle([14, 5, 17, 9], fill=pal["glow"])
    # Left & right greaves
    d.rectangle([8, 10, 14, 27], fill=pal["primary"])
    d.rectangle([17, 10, 23, 27], fill=pal["primary"])
    d.rectangle([9, 11, 13, 25], fill=shade(pal["primary"], 1.15))
    d.rectangle([18, 11, 22, 25], fill=shade(pal["primary"], 1.15))
    # Knee guards
    d.rectangle([8, 16, 14, 20], fill=pal["trim"])
    d.rectangle([17, 16, 23, 20], fill=pal["trim"])
    d.rectangle([10, 17, 12, 19], fill=pal["glow"])
    d.rectangle([19, 17, 21, 19], fill=pal["glow"])
    icons["leggings"] = draw_outline(im)

    # --- BOOTS ICON (32x32) ---
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Left boot
    d.rectangle([5, 11, 13, 25], fill=pal["dark"])
    d.rectangle([3, 21, 13, 26], fill=pal["primary"])
    d.rectangle([5, 11, 13, 14], fill=pal["trim"])
    d.rectangle([4, 24, 13, 26], fill=pal["trim"])
    d.rectangle([8, 16, 10, 18], fill=pal["glow"])
    # Right boot
    d.rectangle([18, 11, 26, 25], fill=pal["dark"])
    d.rectangle([18, 21, 28, 26], fill=pal["primary"])
    d.rectangle([18, 11, 26, 14], fill=pal["trim"])
    d.rectangle([18, 24, 27, 26], fill=pal["trim"])
    d.rectangle([21, 16, 23, 18], fill=pal["glow"])
    icons["boots"] = draw_outline(im)

    for piece, icon_img in icons.items():
        iid = f"{hero}_{piece}"
        icon_img.save(os.path.join(TEX_ITEM, f"{iid}.png"))
        with open(os.path.join(MOD_ITEM, f"{iid}.json"), "w", encoding="utf-8") as f:
            json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{iid}"}}, f, indent=2)

    return icons


# =============================================================================
# 3. THICK MULTI-DEPTH 3D SCULPTED VOXEL WEAPON BUILDER (NEVER FLAT!)
# =============================================================================

class VoxelWeaponCanvas:
    """Paints a 2D texture + per-pixel Z-thickness relief map, then greedy-meshes it into
    a thick 3D Minecraft item JSON model with all 6 faces cleanly UV-mapped."""

    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.depth = np.zeros((height, width), dtype=np.float32)

    def put(self, x: int, y: int, color, thickness: float):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), color)
            self.depth[y, x] = max(self.depth[y, x], thickness)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color, thickness: float, bevel: bool = False):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                c = color
                t = thickness
                if bevel and (x == min(x0, x1) or x == max(x0, x1) or y == min(y0, y1) or y == max(y0, y1)):
                    c = shade(color, 0.85)
                    t = max(0.6, thickness * 0.72)
                self.put(x, y, c, t)

    def line(self, x0: float, y0: float, x1: float, y1: float, color, thickness: float, radius: float = 0.6):
        steps = max(1, int(math.hypot(x1 - x0, y1 - y0) * 3))
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            r_int = int(math.ceil(radius))
            for dy in range(-r_int, r_int + 1):
                for dx in range(-r_int, r_int + 1):
                    if math.hypot(dx, dy) <= radius + 0.15:
                        px, py = int(round(cx + dx)), int(round(cy + dy))
                        # Soft shading across width
                        c = shade(color, 1.12 if dx < 0 else (0.86 if dx > 0 else 1.0))
                        self.put(px, py, c, thickness)

    def disc(self, cx: float, cy: float, r: float, color, thickness: float, edge_color=None):
        ri = int(math.ceil(r))
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                dist = math.hypot(dx, dy)
                if dist <= r + 0.1:
                    frac = dist / max(0.01, r)
                    c = edge_color if (edge_color and frac > 0.72) else shade(color, 1.18 - 0.35 * frac)
                    t = thickness * (1.0 - 0.35 * frac)
                    self.put(int(round(cx + dx)), int(round(cy + dy)), c, max(0.6, t))

    def to_elements(self, scale: float = 0.72, y_offset: float = 0.0) -> list[dict]:
        """Greedy-meshes non-empty pixels by quantized thickness into clean 3D cubes."""
        arr = np.array(self.img)
        mask = arr[:, :, 3] > 20
        # Quantize depth to nearest 0.25 so greedy meshing merges smooth bands cleanly
        qdepth = np.where(mask, np.round(self.depth * 4.0) / 4.0, 0.0)
        visited = np.zeros((self.h, self.w), dtype=bool)
        elements = []

        # Center X around 8.0, map image bottom -> model Y = y_offset
        cx_img = self.w / 2.0
        for y in range(self.h):
            for x in range(self.w):
                if not mask[y, x] or visited[y, x]:
                    continue
                dval = float(qdepth[y, x])
                # Expand horizontally
                x1 = x + 1
                while x1 < self.w and mask[y, x1] and not visited[y, x1] and float(qdepth[y, x1]) == dval:
                    x1 += 1
                # Expand vertically
                y1 = y + 1
                while y1 < self.h:
                    ok = True
                    for xx in range(x, x1):
                        if not mask[y1, xx] or visited[y1, xx] or float(qdepth[y1, xx]) != dval:
                            ok = False
                            break
                    if not ok:
                        break
                    y1 += 1
                visited[y:y1, x:x1] = True

                # Model coordinates in Minecraft's [-16..32] item space
                mx0 = round(8.0 + (x - cx_img) * scale, 3)
                mx1 = round(8.0 + (x1 - cx_img) * scale, 3)
                # Image y=0 is top -> highest model Y
                my0 = round(y_offset + (self.h - y1) * scale, 3)
                my1 = round(y_offset + (self.h - y) * scale, 3)
                half_z = round(max(0.35, dval * scale * 0.55), 3)
                mz0 = round(8.0 - half_z, 3)
                mz1 = round(8.0 + half_z, 3)

                # Minecraft UV coordinates are ALWAYS in [0..16] regardless of texture resolution!
                u0 = round(x * 16.0 / self.w, 4)
                u1 = round(x1 * 16.0 / self.w, 4)
                v0 = round(y * 16.0 / self.h, 4)
                v1 = round(y1 * 16.0 / self.h, 4)
                # Edge UV samples the border strips of the rectangle
                ue = round(min(16.0, u0 + 16.0 / self.w), 4)
                ve = round(min(16.0, v0 + 16.0 / self.h), 4)
                u_end0 = round(max(0.0, u1 - 16.0 / self.w), 4)
                v_end0 = round(max(0.0, v1 - 16.0 / self.h), 4)

                elements.append({
                    "from": [mx0, my0, mz0],
                    "to": [mx1, my1, mz1],
                    "faces": {
                        "south": {"uv": [u0, v0, u1, v1], "texture": "#0"},
                        "north": {"uv": [u1, v0, u0, v1], "texture": "#0"},
                        "west":  {"uv": [u0, v0, ue, v1], "texture": "#0"},
                        "east":  {"uv": [u_end0, v0, u1, v1], "texture": "#0"},
                        "up":    {"uv": [u0, v0, u1, ve], "texture": "#0"},
                        "down":  {"uv": [u0, v_end0, u1, v1], "texture": "#0"},
                    },
                })
        return elements


def weapon_display(kind: str) -> dict:
    """Tuned 3D display transforms so every weapon sits naturally in-hand and looks hero-scale in GUI."""
    if kind == "bow":
        return {
            "thirdperson_righthand": {"rotation": [-80, 260, -40], "translation": [-1, -2, 2.5], "scale": [1.05, 1.05, 1.05]},
            "thirdperson_lefthand":  {"rotation": [-80, -280, 40], "translation": [-1, -2, 2.5], "scale": [1.05, 1.05, 1.05]},
            "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.75, 0.75, 0.75]},
            "firstperson_lefthand":  {"rotation": [0, 90, -25], "translation": [1.13, 3.2, 1.13], "scale": [0.75, 0.75, 0.75]},
            "gui":    {"rotation": [0, 0, -45], "translation": [0.0, 0.0, 0.0], "scale": [0.78, 0.78, 0.78]},
            "ground": {"rotation": [0, 0, 0],   "translation": [0, 3, 0],       "scale": [0.55, 0.55, 0.55]},
            "fixed":  {"rotation": [0, 180, 0], "translation": [0, 0, 0],       "scale": [0.85, 0.85, 0.85]},
        }
    if kind == "dagger":
        return {
            "thirdperson_righthand": {"rotation": [0, -90, 12], "translation": [0, 3.5, 1.2], "scale": [0.95, 0.95, 0.95]},
            "thirdperson_lefthand":  {"rotation": [0, 90, -12], "translation": [0, 3.5, 1.2], "scale": [0.95, 0.95, 0.95]},
            "firstperson_righthand": {"rotation": [0, -90, 20], "translation": [1.5, 3.6, 1.0], "scale": [0.72, 0.72, 0.72]},
            "firstperson_lefthand":  {"rotation": [0, 90, -20], "translation": [1.5, 3.6, 1.0], "scale": [0.72, 0.72, 0.72]},
            "gui":    {"rotation": [0, 0, -45], "translation": [0.0, -0.5, 0.0], "scale": [0.85, 0.85, 0.85]},
            "ground": {"rotation": [0, 0, 0],   "translation": [0, 3, 0],        "scale": [0.6, 0.6, 0.6]},
            "fixed":  {"rotation": [0, 180, 0], "translation": [0, 0, 0],        "scale": [0.85, 0.85, 0.85]},
        }
    # Long weapons: sword, axe, hammer, staffs
    scale_3p = 1.15 if kind in ("axe", "hammer", "staff") else 1.08
    return {
        "thirdperson_righthand": {"rotation": [0, -90, 8], "translation": [0, 5.2, 1.4], "scale": [scale_3p, scale_3p, scale_3p]},
        "thirdperson_lefthand":  {"rotation": [0, 90, -8], "translation": [0, 5.2, 1.4], "scale": [scale_3p, scale_3p, scale_3p]},
        "firstperson_righthand": {"rotation": [0, -90, 18], "translation": [1.8, 3.2, 0.8], "scale": [0.68, 0.68, 0.68]},
        "firstperson_lefthand":  {"rotation": [0, 90, -18], "translation": [1.8, 3.2, 0.8], "scale": [0.68, 0.68, 0.68]},
        "gui":    {"rotation": [0, 0, -45], "translation": [0.0, -0.8, 0.0], "scale": [0.72, 0.72, 0.72]},
        "ground": {"rotation": [0, 0, 0],   "translation": [0, 3.2, 0],      "scale": [0.52, 0.52, 0.52]},
        "fixed":  {"rotation": [0, 180, 0], "translation": [0, 0, 0],        "scale": [0.82, 0.82, 0.82]},
    }


def save_weapon(wid: str, canvas: VoxelWeaponCanvas, kind: str, scale: float = 0.72, y_off: float = -3.0, overrides=None):
    canvas.img.save(os.path.join(TEX_ITEM, f"{wid}.png"))
    model = {
        "texture_size": [canvas.w, canvas.h],
        "textures": {"0": f"{NS}:item/{wid}", "particle": f"{NS}:item/{wid}"},
        "elements": canvas.to_elements(scale=scale, y_offset=y_off),
        "display": weapon_display(kind),
    }
    if overrides:
        model["overrides"] = overrides
    with open(os.path.join(MOD_ITEM, f"{wid}.json"), "w", encoding="utf-8") as f:
        json.dump(model, f, indent=2)
    return model


def build_weapons() -> dict[str, tuple[VoxelWeaponCanvas, dict]]:
    built = {}

    # 1. BERSERKER AXE ("Bloodreaver") — Heavy Double-Headed Crimson Nordic Battleaxe
    pal = PALETTES["berserker"]
    c = VoxelWeaponCanvas(24, 36)
    # Long leather-wrapped shaft + iron rings
    c.rect(11, 5, 12, 33, pal["accent"], 2.0)
    for y in (9, 17, 25, 31):
        c.rect(10, y, 13, y + 1, pal["dark"], 2.4)
    c.rect(10, 33, 13, 35, pal["metal"], 2.8, bevel=True)  # Heavy pommel
    # Top spear finial
    c.rect(11, 1, 12, 5, pal["metal"], 2.2)
    c.put(11, 0, pal["trim"], 1.4); c.put(12, 0, pal["trim"], 1.4)
    # Twin curved crescent axe blades (multi-depth sculpted bevel!)
    for side in (-1, 1):
        for dy in range(-6, 7):
            y = 10 + dy
            reach = int(8 - abs(dy) * 0.45)
            for dx in range(2, reach + 1):
                x = (12 + dx) if side == 1 else (11 - dx)
                if dx >= reach - 1:
                    c.put(x, y, pal["metal"] if abs(dy) < 5 else pal["trim"], 0.9)  # Razor edge
                elif dx >= reach - 3:
                    c.put(x, y, pal["primary"], 1.7)                                 # Crimson blade body
                else:
                    c.put(x, y, pal["dark"], 2.4)                                    # Heavy forged spine
    # Central glowing bloodrage socket
    c.rect(9, 7, 14, 13, pal["dark"], 3.2, bevel=True)
    c.rect(10, 8, 13, 12, pal["primary"], 3.4)
    c.rect(11, 9, 12, 11, pal["glow"], 3.6)
    built["berserker_axe"] = (c, save_weapon("berserker_axe", c, "axe", scale=0.68, y_off=-3.5))

    # 2. DRUID STAFF ("Rootwood Staff") — Organic Gnarled Sakura Branch Staff
    pal = PALETTES["druid"]
    c = VoxelWeaponCanvas(24, 36)
    # Organic curved gnarled wooden shaft
    for y in range(6, 35):
        cx = 11.5 + 1.4 * math.sin(y * 0.22)
        c.line(cx, y, cx, y, pal["dark"], 2.2, radius=1.1)
        if y % 4 == 0:
            c.put(int(round(cx + 1)), y, pal["primary"], 2.4)  # Moss vine wrap
    # Upper twisted fork branches
    c.line(12, 12, 7, 5, pal["dark"], 2.0, radius=0.9)
    c.line(12, 11, 17, 4, pal["dark"], 2.0, radius=0.9)
    c.line(12, 9, 12, 3, pal["dark"], 2.1, radius=0.9)
    # Glowing emerald nature core nestled in branches
    c.disc(12, 8, 2.4, pal["glow"], 3.2, edge_color=pal["accent"])
    # Lush 3D pink sakura blossom clusters
    c.disc(7, 5, 3.0, pal["trim"], 3.0, edge_color=shade(pal["trim"], 0.8))
    c.disc(17, 4, 3.2, pal["trim"], 3.2, edge_color=rgb("#FFD5E6"))
    c.disc(12, 2.5, 2.6, rgb("#FFB8D0"), 2.8, edge_color=pal["trim"])
    c.disc(15, 9, 2.1, pal["trim"], 2.5, edge_color=pal["accent"])
    # Small green leaves along shaft
    c.disc(9, 17, 1.6, pal["accent"], 2.2, edge_color=pal["primary"])
    c.disc(15, 23, 1.6, pal["accent"], 2.2, edge_color=pal["primary"])
    built["druid_staff"] = (c, save_weapon("druid_staff", c, "staff", scale=0.68, y_off=-3.5))

    # 3. KNIGHT SWORD ("Oathblade") — Sculpted Royal Broadsword with Golden Winged Guard
    pal = PALETTES["knight"]
    c = VoxelWeaponCanvas(20, 36)
    # Grip & royal sapphire pommel
    c.rect(9, 27, 10, 32, pal["primary"], 2.0)
    c.rect(8, 32, 11, 35, pal["trim"], 2.8, bevel=True)
    c.rect(9, 33, 10, 34, pal["glow"], 3.0)
    # Ornate winged golden crossguard
    c.rect(3, 24, 16, 26, pal["trim"], 2.8, bevel=True)
    c.rect(2, 23, 4, 25, pal["trim"], 2.2)
    c.rect(15, 23, 17, 25, pal["trim"], 2.2)
    c.rect(8, 23, 11, 26, pal["primary"], 3.2)
    c.rect(9, 24, 10, 25, pal["glow"], 3.4)
    # Wide diamond-beveled royal steel blade (thick ridge -> silver bevel -> bright edge)
    for y in range(2, 24):
        half_w = 2 if y >= 5 else (1 if y >= 3 else 0)
        for dx in range(-half_w, half_w + 1):
            x = 9 + dx if dx <= 0 else 10 + dx - 1
            # Fill symmetrical 2px center + sides
        c.put(9, y, pal["glow"] if (y >= 10 and y % 3 == 0) else pal["primary"], 2.4)
        c.put(10, y, pal["glow"] if (y >= 10 and y % 3 == 0) else pal["primary"], 2.4)
        if y >= 4:
            c.put(8, y, pal["metal"], 1.6); c.put(11, y, pal["metal"], 1.6)
        if y >= 6:
            c.put(7, y, rgb("#EBF2FF"), 0.9); c.put(12, y, rgb("#EBF2FF"), 0.9)
    c.put(9, 1, rgb("#FFFFFF"), 1.0); c.put(10, 1, rgb("#FFFFFF"), 1.0)
    built["knight_sword"] = (c, save_weapon("knight_sword", c, "sword", scale=0.68, y_off=-3.5))

    # 4. MAGE STAFF ("Arcane Staff") — Obsidian-Silver Scepter with Faceted Cyan-Violet Crystal
    pal = PALETTES["mage"]
    c = VoxelWeaponCanvas(22, 36)
    # Staff shaft with silver arcane rings
    c.rect(10, 12, 11, 33, pal["primary"], 2.0)
    for y in (14, 19, 24, 29):
        c.rect(9, y, 12, y + 1, pal["accent"], 2.4)
    # Bottom crystal finial
    c.rect(9, 33, 12, 34, pal["trim"], 2.6)
    c.rect(10, 35, 11, 35, pal["glow"], 2.0)
    # Ornate crescent cradle around floating crystal
    c.disc(10.5, 7.5, 6.2, pal["metal"], 2.4, edge_color=pal["accent"])
    # Carve hollow inside the cradle
    for y in range(3, 12):
        for x in range(6, 16):
            if math.hypot(x - 10.5, y - 7.5) < 4.1:
                c.img.putpixel((x, y), (0, 0, 0, 0))
                c.depth[y, x] = 0.0
    # Faceted 3D diamond arcane crystal floating in the center!
    for dy in range(-4, 5):
        w_half = max(0, 3 - abs(dy))
        for dx in range(-w_half, w_half + 1):
            x = int(10 + dx)
            y = int(7 + dy)
            col = rgb("#FFFFFF") if (abs(dx) <= 0 and abs(dy) <= 1) else (pal["glow"] if abs(dx) + abs(dy) <= 2 else pal["trim"])
            c.put(x, y, col, 3.6 - 0.5 * abs(dx))
    # Top spire prongs
    c.rect(10, 0, 11, 2, pal["glow"], 2.0)
    built["mage_staff"] = (c, save_weapon("mage_staff", c, "staff", scale=0.68, y_off=-3.5))

    # 5. PALADIN HAMMER ("Dawnhammer") — Massive Sculpted Golden Warhammer with Blue Cross Emblem
    pal = PALETTES["paladin"]
    c = VoxelWeaponCanvas(24, 36)
    # Gilded ringed shaft
    c.rect(11, 12, 12, 33, pal["trim"], 2.2)
    for y in (15, 21, 27, 32):
        c.rect(10, y, 13, y + 1, pal["dark"], 2.6)
    c.rect(10, 33, 13, 35, pal["metal"], 3.0, bevel=True)
    # Massive 3D hammer head block (extra thick Z = 4.6!)
    c.rect(3, 3, 20, 13, pal["trim"], 4.4, bevel=True)
    # Reinforced ivory-white striking faces on left & right ends
    c.rect(2, 2, 5, 14, pal["primary"], 4.8, bevel=True)
    c.rect(18, 2, 21, 14, pal["primary"], 4.8, bevel=True)
    c.rect(3, 3, 4, 13, pal["metal"], 5.0)
    c.rect(19, 3, 20, 13, pal["metal"], 5.0)
    # Royal blue & glowing dawn cross inlay in center of hammer head
    c.rect(8, 4, 15, 12, pal["dark"], 4.6)
    c.rect(11, 4, 12, 12, pal["glow"], 5.0)
    c.rect(8, 7, 15, 9, pal["glow"], 5.0)
    # Top crown cap
    c.rect(9, 1, 14, 3, pal["metal"], 3.4)
    built["paladin_hammer"] = (c, save_weapon("paladin_hammer", c, "hammer", scale=0.68, y_off=-3.5))

    # 6. RANGER BOW ("Windstring") — Sculpted 3D Recurve Longbow + 3 Pulling Stages!
    pal = PALETTES["ranger"]

    def make_bow(pull: int) -> VoxelWeaponCanvas:
        bw = VoxelWeaponCanvas(24, 32)
        bend = pull * 1.4
        # Curved wooden limbs with white leather wrap bands
        pts = [
            (7 + bend * 0.7, 3),
            (13 + bend * 0.25, 7),
            (16, 12),
            (17, 16),
            (16, 20),
            (13 + bend * 0.25, 25),
            (7 + bend * 0.7, 29),
        ]
        for i in range(len(pts) - 1):
            bw.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], pal["metal"], 2.3, radius=1.0)
        # Cream leather grip & limb wraps
        bw.rect(16, 14, 18, 18, pal["trim"], 2.6)
        bw.rect(12, 6, 14, 8, pal["trim"], 2.5)
        bw.rect(12, 24, 14, 26, pal["trim"], 2.5)
        # Horn tips
        bw.disc(pts[0][0], pts[0][1], 1.4, pal["trim"], 2.4, edge_color=pal["accent"])
        bw.disc(pts[-1][0], pts[-1][1], 1.4, pal["trim"], 2.4, edge_color=pal["accent"])
        # Glowing wind-emerald bowstring (pulls back with draw stage!)
        mid_x = 7.0 - pull * 2.2
        bw.line(pts[0][0], pts[0][1] + 1, mid_x, 16, pal["glow"], 0.9, radius=0.35)
        bw.line(mid_x, 16, pts[-1][0], pts[-1][1] - 1, pal["glow"], 0.9, radius=0.35)
        # Wind-charged arrow when pulling > 0
        if pull > 0:
            ax0 = int(round(mid_x))
            ax1 = int(round(ax0 + 13))
            bw.line(ax0, 16, min(22, ax1), 16, pal["trim"], 1.4, radius=0.45)
            # Emerald wind arrowhead
            tip = min(22, ax1)
            bw.rect(tip - 2, 15, tip, 17, pal["glow"], 2.0)
            # Feathered fletching
            bw.rect(max(1, ax0), 15, max(2, ax0 + 2), 17, pal["primary"], 1.6)
        return bw

    bow_overrides = [
        {"predicate": {"pulling": 1}, "model": f"{NS}:item/ranger_bow_pulling_0"},
        {"predicate": {"pulling": 1, "pull": 0.65}, "model": f"{NS}:item/ranger_bow_pulling_1"},
        {"predicate": {"pulling": 1, "pull": 0.9}, "model": f"{NS}:item/ranger_bow_pulling_2"},
    ]
    c0 = make_bow(0)
    built["ranger_bow"] = (c0, save_weapon("ranger_bow", c0, "bow", scale=0.68, y_off=-2.0, overrides=bow_overrides))
    for st in (0, 1, 2):
        cp = make_bow(st + 1)
        save_weapon(f"ranger_bow_pulling_{st}", cp, "bow", scale=0.68, y_off=-2.0)

    # 7. ROGUE DAGGER ("Shadowfang") — Sleek Curved 3D Assassin Dagger
    pal = PALETTES["rogue"]
    c = VoxelWeaponCanvas(18, 28)
    # Grip + amethyst pommel
    c.rect(8, 20, 9, 25, pal["dark"], 1.9)
    c.rect(7, 25, 10, 27, pal["accent"], 2.5, bevel=True)
    c.put(8, 26, pal["glow"], 2.7); c.put(9, 26, pal["glow"], 2.7)
    # Swept stealth guard
    c.rect(5, 18, 12, 20, pal["metal"], 2.4, bevel=True)
    c.put(4, 17, pal["accent"], 2.0); c.put(13, 19, pal["accent"], 2.0)
    # Curved beveled shadow blade with violet edge highlight
    for y in range(2, 18):
        shift = int(round(1.6 * math.sin((18 - y) * 0.17)))
        cx = 8 + shift
        c.put(cx, y, pal["primary"], 2.1)
        c.put(cx + 1, y, pal["metal"], 1.4)
        c.put(cx + 2, y, pal["glow"] if y < 12 else pal["accent"], 0.8)
        if y > 5:
            c.put(cx - 1, y, pal["dark"], 1.5)
    c.put(9, 1, pal["glow"], 0.9)
    built["rogue_dagger"] = (c, save_weapon("rogue_dagger", c, "dagger", scale=0.72, y_off=-1.0))

    return built


# =============================================================================
# 4. VISUAL QA PREVIEW RENDERER (2D Icon Sheet + 3-Angle 3D Weapon Sheet)
# =============================================================================

def render_weapon_3d(model: dict, tex: Image.Image, yaw_deg: float, pitch_deg: float, size: int = 192) -> Image.Image:
    """Renders a true 3D orthographic/perspective shaded preview of a Minecraft JSON element list."""
    img = Image.new("RGBA", (size, size), (22, 24, 34, 255))
    draw = ImageDraw.Draw(img)
    yaw = math.radians(yaw_deg)
    pitch = math.radians(pitch_deg)
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)

    # Center of model
    xs, ys, zs = [], [], []
    for el in model["elements"]:
        xs += [el["from"][0], el["to"][0]]
        ys += [el["from"][1], el["to"][1]]
        zs += [el["from"][2], el["to"][2]]
    cx = (min(xs) + max(xs)) * 0.5
    cy0 = (min(ys) + max(ys)) * 0.5
    cz = (min(zs) + max(zs)) * 0.5
    span = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs), 1.0)
    sc = (size * 0.78) / span

    def proj(x, y, z):
        x -= cx; y -= cy0; z -= cz
        rx = x * cy - z * sy
        rz = x * sy + z * cy
        ry = y * cp - rz * sp
        rz2 = y * sp + rz * cp
        return (size * 0.5 + rx * sc, size * 0.5 - ry * sc, rz2)

    tw, th = tex.size
    tpx = tex.load()
    faces_to_draw = []
    face_shades = {"south": 1.0, "north": 0.92, "up": 1.15, "down": 0.68, "east": 0.86, "west": 0.80}

    for el in model["elements"]:
        x0, y0, z0 = el["from"]
        x1, y1, z1 = el["to"]
        verts = {
            "south": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
            "north": [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)],
            "east":  [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)],
            "west":  [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)],
            "up":    [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)],
            "down":  [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
        }
        for fname, pts in verts.items():
            finfo = el["faces"].get(fname)
            if not finfo:
                continue
            p2 = [proj(*p) for p in pts]
            # Average texture color inside UV rect
            u0, v0, u1, v1 = finfo["uv"]
            uc = max(0, min(tw - 1, int(((u0 + u1) * 0.5) * tw / 16.0)))
            vc = max(0, min(th - 1, int(((v0 + v1) * 0.5) * th / 16.0)))
            col = tpx[uc, vc]
            if col[3] < 20:
                continue
            depth = sum(p[2] for p in p2) * 0.25
            faces_to_draw.append((depth, [(p[0], p[1]) for p in p2], shade(col, face_shades[fname])))

    faces_to_draw.sort(key=lambda item: item[0])
    for _, poly, col in faces_to_draw:
        draw.polygon(poly, fill=col)
    return img


def render_previews(preview_dir: str, all_icons: dict, weapons: dict):
    os.makedirs(preview_dir, exist_ok=True)
    heroes = list(PALETTES.keys())

    # Sheet 1: 7 Heroes x 4 Armor Icons (scaled 3x -> 96x96 each)
    cell = 112
    sheet1 = Image.new("RGBA", (cell * 4 + 140, cell * len(heroes) + 40), (18, 20, 28, 255))
    d1 = ImageDraw.Draw(sheet1)
    d1.text((16, 12), "SEVNWORLD LEGENDARY ARMOR ICONS (7 HEROES x 4 PIECES)", fill=(235, 225, 195, 255))
    for r, h in enumerate(heroes):
        y = 36 + r * cell
        d1.text((16, y + 42), h.upper(), fill=PALETTES[h]["trim"])
        for c_idx, piece in enumerate(("helmet", "chestplate", "leggings", "boots")):
            ic = all_icons[h][piece].resize((96, 96), Image.Resampling.NEAREST)
            sheet1.alpha_composite(ic, (130 + c_idx * cell, y + 6))
    p1 = os.path.join(preview_dir, "armor_icons_preview.png")
    sheet1.save(p1)

    # Sheet 2: 7 Weapons x 3 3D Angles (Front/Side, 3/4 Isometric, Edge-On Thickness Check!)
    wcell = 180
    sheet2 = Image.new("RGBA", (wcell * 3 + 150, wcell * len(heroes) + 44), (16, 18, 26, 255))
    d2 = ImageDraw.Draw(sheet2)
    d2.text((16, 12), "SEVNWORLD 3D SCULPTED WEAPONS — FRONT | 3/4 ISO | EDGE-ON THICKNESS", fill=(235, 225, 195, 255))
    wids = list(weapons.keys())
    for r, wid in enumerate(wids):
        y = 40 + r * wcell
        canvas, model = weapons[wid]
        d2.text((14, y + 78), f"{wid}\n({len(model['elements'])} cubes)", fill=(220, 225, 240, 255))
        for col_i, (yaw, pitch) in enumerate([(0, 0), (42, 18), (82, 10)]):
            ren = render_weapon_3d(model, canvas.img, yaw, pitch, size=wcell - 10)
            sheet2.paste(ren, (145 + col_i * wcell, y + 5))
    p2 = os.path.join(preview_dir, "weapons_3d_preview.png")
    sheet2.save(p2)
    print(f"Saved QA previews:\n  - {p1}\n  - {p2}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview-dir", default=os.path.join("tools", "preview"))
    args = parser.parse_args()

    all_icons = {}
    for hero in PALETTES:
        generate_armor_textures(hero)
        all_icons[hero] = generate_armor_icons(hero)
    weapons = build_weapons()
    render_previews(args.preview_dir, all_icons, weapons)
    print(f"Generated 14 armor layer textures, 28 armor icons/models, and {len(weapons)} 3D sculpted weapons (+3 bow pull stages).")


if __name__ == "__main__":
    main()
