"""Generates Studio-Grade 4x HD Armor Textures (512x256 outer & 256x128 inner),
32x32 Shaded RPG Armor Inventory Icons (28 items), and High-Resolution Sculpted 3D Voxel
Weapons (48x64 multi-depth bevels, 90-160 cubes each + 3 bow draw stages) for sevnworld_heroes.

Run from sevnworld-heroes-src:
    python -I tools/gen_equipment_assets.py [--preview-dir <path>]
"""
import argparse
import json
import math
import os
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

HD = 4  # 4x HD pixel-art scale: 128x64 -> 512x256 outer, 64x32 -> 256x128 inner


def rgb(hex_str: str, a: int = 255) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def shade(c, factor: float):
    return (
        max(0, min(255, int(c[0] * factor))),
        max(0, min(255, int(c[1] * factor))),
        max(0, min(255, int(c[2] * factor))),
        c[3],
    )


def blend(c1, c2, t: float):
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] * (1 - t) + c2[0] * t),
        int(c1[1] * (1 - t) + c2[1] * t),
        int(c1[2] * (1 - t) + c2[2] * t),
        int(c1[3] * (1 - t) + c2[3] * t),
    )


PALETTES = {
    "berserker": {
        "primary": rgb("#8E1E22"),    # Deep Nordic crimson plate
        "dark":    rgb("#261F22"),    # Forged black-iron
        "trim":    rgb("#EDE6DC"),    # Snow wolf fur / bone ivory
        "accent":  rgb("#6A3824"),    # Studded war leather
        "glow":    rgb("#FF3D3D"),    # Bloodrage ember rune
        "metal":   rgb("#9CA3AE"),    # Honed runed steel
        "gold":    rgb("#C79244"),    # Bronze rivets
    },
    "druid": {
        "primary": rgb("#33622E"),    # Deep forest moss
        "dark":    rgb("#4A3120"),    # Gnarled heartwood bark
        "trim":    rgb("#F49FBD"),    # Sakura blossom pink
        "accent":  rgb("#76B042"),    # Sunlit leaf green
        "glow":    rgb("#76F56B"),    # Living emerald sap
        "metal":   rgb("#9C825B"),    # Weathered antler wood
        "gold":    rgb("#FFD6E7"),    # Bright petal highlight
    },
    "knight": {
        "primary": rgb("#234796"),    # Royal cobalt enamel
        "dark":    rgb("#252C3E"),    # Tempered gunmetal undermail
        "trim":    rgb("#E8B946"),    # Royal filigree gold
        "accent":  rgb("#9F2028"),    # Heroic crimson cape
        "glow":    rgb("#69CEFF"),    # Oath azure crystal
        "metal":   rgb("#D2DCEB"),    # Mirror-polished silver steel
        "gold":    rgb("#FFE18A"),    # Bright gold specular
    },
    "mage": {
        "primary": rgb("#221942"),    # Midnight indigo velvet
        "dark":    rgb("#130E26"),    # Void cloth shadow
        "trim":    rgb("#8454E8"),    # Arcane violet trim
        "accent":  rgb("#CBD5F0"),    # Starlight silver filigree
        "glow":    rgb("#6CEEFF"),    # Faceted cyan arcane crystal
        "metal":   rgb("#4B397A"),    # Enchanted amethyst metal
        "gold":    rgb("#D2B6FF"),    # Lavender glow highlight
    },
    "paladin": {
        "primary": rgb("#EDF2F9"),    # Gleaming ivory-white plate
        "dark":    rgb("#22428F"),    # Ceremonial royal blue tabard
        "trim":    rgb("#E6B53E"),    # Sun-forged dawn gold
        "accent":  rgb("#3B465E"),    # Articulated steel under-plate
        "glow":    rgb("#FFEC8A"),    # Radiant dawn light
        "metal":   rgb("#F9DC82"),    # Polished gilded gold
        "gold":    rgb("#FFFFFF"),    # Specular white gleam
    },
    "ranger": {
        "primary": rgb("#2B5430"),    # Deep pine woodland cloak
        "dark":    rgb("#4B3322"),    # Oiled archer leather
        "trim":    rgb("#E0D7C3"),    # Cream wolf-fur & horn wrap
        "accent":  rgb("#C79A42"),    # Brass buckles & clasps
        "glow":    rgb("#74FA78"),    # Wind-spirit emerald
        "metal":   rgb("#856345"),    # Carved yew & horn bow wood
        "gold":    rgb("#F4EFE3"),    # Bright fur highlight
    },
    "rogue": {
        "primary": rgb("#282D3B"),    # Night-slate shadow cloth
        "dark":    rgb("#13151E"),    # Obsidian boiled leather
        "trim":    rgb("#7E8AA6"),    # Honed assassin steel
        "accent":  rgb("#623B91"),    # Shadowstep amethyst silk
        "glow":    rgb("#C382FF"),    # Night-edge violet rune
        "metal":   rgb("#A6B2CA"),    # Gleaming blade edge
        "gold":    rgb("#E3C2FF"),    # Bright rune gleam
    },
}


# =============================================================================
# 1. 4x HD PROCEDURAL FANTASY MATERIAL PAINTER FOR ARMOR ATLAS
# =============================================================================

def _hash(x: int, y: int) -> float:
    n = (x * 374761393 + y * 668265263) ^ (x * 1274126177)
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 255) / 255.0


def paint_hd_panel(img: Image.Image, lx0: int, ly0: int, lw: int, lh: int,
                   base, border=None, highlight=None, shadow=None,
                   material: str = "plate", rivets: bool = False, runes=None):
    """Paints a richly detailed 4x HD pixel-art panel inside logical UV rect (lx0, ly0, lw, lh)."""
    x0, y0, w, h = lx0 * HD, ly0 * HD, lw * HD, lh * HD
    if w <= 0 or h <= 0:
        return
    px = img.load()
    W, H = img.size
    sh_col = shadow if shadow else shade(base, 0.58)
    hi_col = highlight if highlight else shade(base, 1.32)

    for dy in range(h):
        ny = dy / max(1, h - 1)
        for dx in range(w):
            x, y = x0 + dx, y0 + dy
            if not (0 <= x < W and 0 <= y < H):
                continue
            nx = dx / max(1, w - 1)
            rnd = (_hash(x, y) - 0.5)

            # Base directional lighting (top-left key light + bottom AO)
            lit = 1.14 - 0.30 * ny + 0.08 * (0.5 - nx)

            if material == "plate":
                # Diagonal metallic specular sheen + subtle hammered grain
                sheen = math.exp(-((nx * 0.7 + ny * 0.6 - 0.35) ** 2) * 18.0) * 0.24
                lit += sheen + rnd * 0.06
                c = shade(base, lit)
                # Subtle horizontal forged armor segmentation lines
                if h >= 16 and dy in (h // 3, (2 * h) // 3):
                    c = blend(c, sh_col, 0.48)
                elif h >= 16 and dy in (h // 3 + 1, (2 * h) // 3 + 1):
                    c = blend(c, hi_col, 0.30)
            elif material == "fur":
                # Fluffy jagged overlapping wolf-fur tufts
                tuft = math.sin(dx * 0.85 + math.sin(dy * 0.45) * 2.2) * 0.16
                strand = math.cos((dx + dy * 0.35) * 1.4) * 0.09
                lit += tuft + strand + rnd * 0.12
                c = shade(base, lit)
                if dy >= h - 3 and ((dx + dy) % 3 == 0):
                    c = blend(c, sh_col, 0.45)
            elif material == "bark":
                # Deep vertical gnarled wood fissures + moss flecks
                groove = math.sin(dx * 0.75 + math.sin(dy * 0.18) * 1.8) * 0.22
                lit += groove + rnd * 0.10
                c = shade(base, lit)
                if _hash(x // 2, y // 2) > 0.82 and highlight:
                    c = blend(c, highlight, 0.55)  # Moss fleck
            elif material == "sakura":
                # Layered multi-shade cherry blossom petals
                petal = math.sin(dx * 0.9) * math.cos(dy * 0.9)
                if petal > 0.35:
                    c = blend(base, hi_col, 0.62)
                elif petal < -0.35:
                    c = blend(base, sh_col, 0.42)
                else:
                    c = shade(base, lit + rnd * 0.12)
                if _hash(x // 2, y // 2) > 0.90:
                    c = rgb("#FFF0F7")
            elif material == "cloth":
                # Woven fabric folds + diagonal textile micro-weave
                fold = math.sin(nx * math.pi * 3.0) * 0.11
                weave = 0.04 if ((dx + dy) % 2 == 0) else -0.04
                lit += fold + weave + rnd * 0.05
                c = shade(base, lit)
            elif material == "leather":
                # Grainy oiled hide with subtle stitching
                lit += rnd * 0.11
                c = shade(base, lit)
                if (dx == 3 or dx == w - 4) and (dy % 4 < 2):
                    c = blend(c, hi_col, 0.42)
            elif material == "horn":
                # Tapered weathered bone rings darkening toward tips
                ring = math.sin(dy * 0.65) * 0.12
                grad = 1.15 - 0.55 * (1.0 - ny)
                c = shade(base, grad + ring + rnd * 0.07)
            else:
                c = shade(base, lit + rnd * 0.06)

            # Recessed dark AO + crisp metallic/filigree border trim
            if border and w >= 8 and h >= 8:
                if dx == 0 or dy == 0 or dx == w - 1 or dy == h - 1:
                    c = shade(border, 0.72 if (dx == w - 1 or dy == h - 1) else 1.12)
                elif dx == 1 or dy == 1 or dx == w - 2 or dy == h - 2:
                    c = shade(border, 1.15 if (dy == 1 or dx == 1) else 0.88)
                elif dx == 2 or dy == 2 or dx == w - 3 or dy == h - 3:
                    c = blend(c, sh_col, 0.52)  # Inner bevel shadow!
            elif border:
                if dx == 0 or dy == 0 or dx == w - 1 or dy == h - 1:
                    c = shade(border, 0.92)

            # Ornamental rune band along bottom trim
            if runes and h >= 14 and dy in (h - 5, h - 4) and 4 <= dx <= w - 5:
                if ((dx // 2) % 3) == 0:
                    c = runes

            px[x, y] = c

    # Metallic corner rivets
    if rivets and w >= 12 and h >= 12:
        riv = hi_col
        for rx in (3, w - 4):
            for ry in (3, h - 4):
                if 0 <= x0 + rx < W and 0 <= y0 + ry < H:
                    px[x0 + rx, y0 + ry] = riv
                    if x0 + rx + 1 < W and y0 + ry + 1 < H:
                        px[x0 + rx + 1, y0 + ry + 1] = sh_col


def paint_hd_box(img: Image.Image, u: int, v: int, bw: int, bh: int, bd: int,
                 base, border=None, highlight=None, shadow=None,
                 material: str = "plate", rivets: bool = False, runes=None):
    """Paints all 6 box UV faces at 4x HD resolution."""
    paint_hd_panel(img, u + bd, v, bw, bd, shade(base, 1.12), border, highlight, shadow, material, rivets)
    paint_hd_panel(img, u + bd + bw, v, bw, bd, shade(base, 0.74), border, highlight, shadow, material)
    paint_hd_panel(img, u, v + bd, bd, bh, shade(base, 0.92), border, highlight, shadow, material, rivets, runes)
    paint_hd_panel(img, u + bd, v + bd, bw, bh, base, border, highlight, shadow, material, rivets, runes)
    paint_hd_panel(img, u + bd + bw, v + bd, bd, bh, shade(base, 0.92), border, highlight, shadow, material, rivets, runes)
    paint_hd_panel(img, u + bd + bw + bd, v + bd, bw, bh, shade(base, 0.85), border, highlight, shadow, material, rivets, runes)


def draw_chest_emblem(img: Image.Image, hero: str, pal: dict):
    """Draws an intricate 4x HD hero crest on the chest front (logical x=20..28, y=20..32 -> px 80..112, 80..128)."""
    d = ImageDraw.Draw(img)
    cx, cy = 96, 100
    if hero == "berserker":
        # Leather X-straps + iron rings + glowing Nordic bloodrage rune
        d.line([(82, 82), (110, 118)], fill=pal["accent"], width=4)
        d.line([(110, 82), (82, 118)], fill=pal["accent"], width=4)
        d.line([(82, 82), (110, 118)], fill=pal["gold"], width=1)
        d.polygon([(cx, cy - 9), (cx + 7, cy), (cx, cy + 9), (cx - 7, cy)], fill=pal["dark"], outline=pal["metal"])
        d.polygon([(cx, cy - 5), (cx + 4, cy), (cx, cy + 5), (cx - 4, cy)], fill=pal["glow"])
    elif hero == "druid":
        # Intertwined living vines + glowing emerald leaf heart + tiny sakura buds
        d.arc([83, 84, 109, 116], 0, 360, fill=pal["dark"], width=3)
        d.polygon([(cx, cy - 11), (cx + 8, cy - 1), (cx, cy + 11), (cx - 8, cy - 1)], fill=pal["accent"], outline=pal["dark"])
        d.polygon([(cx, cy - 7), (cx + 4, cy - 1), (cx, cy + 7), (cx - 4, cy - 1)], fill=pal["glow"])
        for ox, oy in ((-10, -8), (10, -8), (-9, 8), (9, 8)):
            d.ellipse([cx + ox - 3, cy + oy - 3, cx + ox + 3, cy + oy + 3], fill=pal["trim"])
    elif hero == "knight":
        # Royal Golden Oath Anchor/Cross Crest on Cobalt Enamel
        d.rectangle([cx - 3, cy - 13, cx + 3, cy + 12], fill=pal["trim"], outline=pal["dark"])
        d.rectangle([cx - 10, cy - 6, cx + 10, cy - 1], fill=pal["trim"], outline=pal["dark"])
        d.arc([cx - 10, cy - 2, cx + 10, cy + 14], 15, 165, fill=pal["trim"], width=3)
        d.ellipse([cx - 4, cy - 15, cx + 4, cy - 8], fill=pal["gold"], outline=pal["dark"])
        d.rectangle([cx - 2, cy - 5, cx + 2, cy - 2], fill=pal["glow"])
    elif hero == "mage":
        # Luminous Arcane Diamond Sigil & Silver Scrollwork
        d.polygon([(cx, cy - 14), (cx + 10, cy), (cx, cy + 14), (cx - 10, cy)], fill=pal["dark"], outline=pal["accent"])
        d.polygon([(cx, cy - 9), (cx + 6, cy), (cx, cy + 9), (cx - 6, cy)], fill=pal["trim"])
        d.polygon([(cx, cy - 5), (cx + 3, cy), (cx, cy + 5), (cx - 3, cy)], fill=pal["glow"])
        d.line([(82, 86), (110, 86)], fill=pal["accent"], width=2)
        d.line([(82, 114), (110, 114)], fill=pal["trim"], width=2)
    elif hero == "paladin":
        # Royal Blue Center Tabard with Radiant Golden Sunburst Cross
        d.rectangle([cx - 7, 81, cx + 7, 126], fill=pal["dark"], outline=pal["trim"])
        d.rectangle([cx - 2, cy - 12, cx + 2, cy + 12], fill=pal["trim"])
        d.rectangle([cx - 8, cy - 3, cx + 8, cy + 2], fill=pal["trim"])
        d.rectangle([cx - 2, cy - 2, cx + 2, cy + 2], fill=pal["glow"])
    elif hero == "ranger":
        # Diagonal Woodland Bandolier + Brass Buckles + Emerald Wind Brooch
        d.line([(82, 82), (110, 120)], fill=pal["dark"], width=6)
        d.line([(82, 82), (110, 120)], fill=pal["accent"], width=2)
        d.rectangle([cx - 4, cy - 4, cx + 4, cy + 4], fill=pal["accent"], outline=pal["dark"])
        d.rectangle([cx - 2, cy - 2, cx + 2, cy + 2], fill=pal["glow"])
    elif hero == "rogue":
        # Assassin Strapped Harness + Twin Silver Throwing Knife Hilts
        d.line([(83, 82), (109, 118)], fill=pal["dark"], width=5)
        d.line([(109, 82), (83, 118)], fill=pal["dark"], width=5)
        for ox in (-6, 0, 6):
            d.rectangle([cx + ox - 1, cy - 5, cx + ox + 1, cy + 5], fill=pal["metal"])
            d.rectangle([cx + ox - 2, cy - 2, cx + ox + 2, cy - 1], fill=pal["accent"])
        d.rectangle([cx - 2, cy + 1, cx + 2, cy + 4], fill=pal["glow"])


def generate_armor_textures(hero: str):
    pal = PALETTES[hero]
    body_mat = "cloth" if hero in ("mage", "ranger", "rogue") else ("bark" if hero == "druid" else "plate")
    helm_base = pal["metal"] if hero in ("knight", "paladin") else pal["primary"]
    rivets = hero in ("berserker", "knight", "paladin")

    # =========================================================================
    # 512x256 OUTER LAYER (<hero>_layer_1.png) — 4x HD!
    # =========================================================================
    outer = Image.new("RGBA", (128 * HD, 64 * HD), (0, 0, 0, 0))
    px = outer.load()
    d = ImageDraw.Draw(outer)

    # Standard Humanoid Base UVs (logical 0..63, 0..31)
    # Keep trim restrained on Druid (moss/bark trim so sakura pink stays exclusive to blossoms) and Mage (deep velvet trim)
    armor_border = pal["dark"] if hero == "druid" else (shade(pal["trim"], 0.65) if hero == "mage" else pal["trim"])
    paint_hd_box(outer, 0, 0, 8, 8, 8, helm_base, armor_border, pal["gold"], pal["dark"], material=body_mat, rivets=rivets)
    # Detailed visor/face opening on helmet front (logical x=8..16, y=8..16 -> px 32..64, 32..64)
    if hero in ("knight", "paladin"):
        # Sculpted steel helmet visor with dark breathing vents + glowing heroic eyes
        d.rectangle([36, 42, 60, 52], fill=pal["dark"], outline=pal["trim"])
        d.rectangle([40, 45, 45, 48], fill=pal["glow"])
        d.rectangle([51, 45, 56, 48], fill=pal["glow"])
        d.rectangle([47, 34, 49, 60], fill=pal["trim"])
        for vx in range(39, 58, 4):
            d.rectangle([vx, 55, vx + 1, 60], fill=pal["dark"])
    else:
        # Clean shadowed face opening so player face shines through with crisp brow & cheek trim
        for y in range(40, 59):
            for x in range(36, 60):
                px[x, y] = (0, 0, 0, 0)
        d.rectangle([35, 38, 60, 40], fill=armor_border)
        d.rectangle([46, 34, 50, 39], fill=pal["glow"])

    # Chest Body (16, 16) 8x12x4
    paint_hd_box(outer, 16, 16, 8, 12, 4, pal["primary"], armor_border, pal["gold"], pal["dark"],
                 material=body_mat, rivets=rivets, runes=pal["glow"] if hero in ("mage", "druid", "rogue") else None)
    draw_chest_emblem(outer, hero, pal)
    # Heavy sculpted belt across waist (logical y=29..31 -> px 116..124)
    d.rectangle([64, 116, 159, 125], fill=pal["dark"])
    d.rectangle([64, 117, 159, 118], fill=armor_border)
    d.rectangle([64, 123, 159, 124], fill=shade(armor_border, 0.78))
    d.rectangle([90, 115, 102, 126], fill=pal["trim"] if hero != "druid" else pal["accent"], outline=pal["dark"])
    d.rectangle([93, 118, 99, 123], fill=pal["glow"])

    # Arms (40, 16) 4x12x4
    paint_hd_box(outer, 40, 16, 4, 12, 4, shade(pal["primary"], 0.95), armor_border, pal["gold"], pal["dark"],
                 material=body_mat, rivets=rivets)

    # Standard Boots lower portion (0, 16) 4x12x4
    paint_hd_box(outer, 0, 16, 4, 12, 4, pal["dark"], armor_border, pal["metal"], shade(pal["dark"], 0.6), material="plate")
    # Clear upper thigh on outer layer so leggings show crisply
    for y in range(64, 100):
        for x in range(0, 64):
            px[x, y] = (0, 0, 0, 0)

    # Shared 3D Forearm Gauntlets (logical x=34..63, y=32..47)
    g_mat = "leather" if hero in ("ranger", "rogue") else ("bark" if hero == "druid" else "plate")
    paint_hd_box(outer, 34, 34, 5, 4, 5, pal["metal"] if hero in ("knight", "paladin") else pal["dark"],
                 armor_border, pal["gold"], shade(pal["dark"], 0.6), material=g_mat, rivets=True, runes=pal["glow"])
    paint_hd_box(outer, 54, 34, 1, 4, 4, armor_border, pal["dark"], pal["glow"], material="plate")

    # Shared 4-piece Sculpted Boots (logical x=0..33, y=32..63)
    b_mat = "fur" if hero in ("berserker", "ranger") else ("bark" if hero == "druid" else "plate")
    paint_hd_box(outer, 0, 34, 5, 3, 5, pal["trim"] if b_mat == "fur" else pal["primary"], pal["dark"], pal["gold"], material=b_mat)
    paint_hd_box(outer, 0, 44, 5, 3, 2, pal["metal"] if hero in ("knight", "paladin") else pal["primary"], armor_border, pal["glow"], material="plate", rivets=True)
    paint_hd_box(outer, 16, 44, 5, 3, 2, pal["dark"], armor_border, pal["metal"], material="plate")
    paint_hd_box(outer, 20, 34, 3, 2, 1, armor_border, pal["dark"], pal["gold"], material="plate")

    # =========================================================================
    # HERO-SPECIFIC 3D ORNAMENT UV ATLAS (logical x=64..127, y=0..63)
    # =========================================================================
    if hero == "berserker":
        paint_hd_box(outer, 64, 0, 10, 3, 10, pal["dark"], pal["metal"], pal["gold"], material="plate", rivets=True)
        paint_hd_box(outer, 64, 14, 4, 3, 9, pal["trim"], shade(pal["trim"], 0.72), rgb("#FFFFFF"), material="fur")
        paint_hd_box(outer, 88, 14, 2, 4, 2, pal["metal"], pal["dark"], rgb("#FFFFFF"), material="plate")
        paint_hd_box(outer, 96, 0, 4, 3, 3, pal["trim"], pal["dark"], rgb("#FFFFFF"), material="horn")
        paint_hd_box(outer, 96, 7, 3, 4, 3, shade(pal["trim"], 0.88), pal["dark"], pal["trim"], material="horn")
        paint_hd_box(outer, 108, 7, 2, 4, 2, shade(pal["dark"], 1.25), pal["dark"], pal["trim"], material="horn")
        paint_hd_box(outer, 64, 26, 12, 4, 8, pal["trim"], shade(pal["trim"], 0.7), rgb("#FFFFFF"), material="fur")
        paint_hd_box(outer, 64, 40, 8, 5, 2, pal["primary"], pal["metal"], pal["glow"], material="plate", rivets=True)
        # Nordic X-straps & glowing bloodrage diamond directly on 3D breastplate front (px 264..296, 168..188)
        d.line([(266, 170), (294, 186)], fill=pal["accent"], width=3)
        d.line([(294, 170), (266, 186)], fill=pal["accent"], width=3)
        d.polygon([(280, 171), (286, 178), (280, 185), (274, 178)], fill=pal["dark"], outline=pal["gold"])
        d.polygon([(280, 174), (283, 178), (280, 182), (277, 178)], fill=pal["glow"])
        paint_hd_box(outer, 64, 48, 10, 3, 7, pal["accent"], pal["gold"], pal["metal"], material="leather", rivets=True)
        paint_hd_box(outer, 86, 40, 7, 6, 2, pal["primary"], pal["trim"], pal["glow"], material="cloth", runes=pal["gold"])
        paint_hd_box(outer, 102, 24, 6, 6, 7, pal["primary"], pal["dark"], pal["metal"], material="plate", rivets=True, runes=pal["glow"])
        paint_hd_box(outer, 102, 38, 4, 2, 5, pal["trim"], shade(pal["trim"], 0.7), rgb("#FFFFFF"), material="fur")
        paint_hd_box(outer, 114, 48, 2, 2, 2, pal["metal"], pal["dark"], rgb("#FFFFFF"), material="plate")
    elif hero == "druid":
        paint_hd_box(outer, 64, 0, 10, 3, 10, pal["dark"], pal["accent"], pal["glow"], material="bark")
        paint_hd_box(outer, 64, 14, 9, 5, 2, pal["primary"], pal["accent"], pal["glow"], material="cloth")
        paint_hd_box(outer, 96, 0, 2, 6, 2, pal["metal"], pal["dark"], pal["accent"], material="bark")
        paint_hd_box(outer, 96, 9, 3, 2, 2, pal["metal"], pal["dark"], pal["accent"], material="bark")
        paint_hd_box(outer, 106, 0, 5, 4, 5, pal["trim"], shade(pal["trim"], 0.72), pal["gold"], material="sakura")
        paint_hd_box(outer, 106, 10, 3, 3, 3, pal["gold"], pal["trim"], rgb("#FFFFFF"), material="sakura")
        paint_hd_box(outer, 64, 26, 12, 5, 7, pal["primary"], pal["accent"], pal["glow"], material="fur")
        paint_hd_box(outer, 64, 40, 8, 5, 2, pal["dark"], pal["accent"], pal["glow"], material="bark", runes=pal["glow"])
        # Glowing emerald leaf heart on Druid 3D breastplate (px 264..296, 168..188)
        d.polygon([(280, 170), (287, 178), (280, 186), (273, 178)], fill=pal["accent"], outline=pal["dark"])
        d.polygon([(280, 173), (284, 178), (280, 183), (276, 178)], fill=pal["glow"])
        paint_hd_box(outer, 64, 48, 10, 5, 6, pal["primary"], pal["dark"], pal["accent"], material="cloth")
        paint_hd_box(outer, 86, 40, 8, 7, 2, pal["primary"], pal["accent"], pal["dark"], material="cloth")
        paint_hd_box(outer, 102, 24, 6, 5, 6, pal["dark"], pal["primary"], pal["accent"], material="bark")
    elif hero == "knight":
        paint_hd_box(outer, 64, 0, 10, 5, 2, pal["metal"], pal["trim"], rgb("#FFFFFF"), material="plate", rivets=True)
        # Knight sculpted visor slit + glowing azure eyes on front visor plate (px 264..304, 8..28)
        d.rectangle([269, 13, 298, 20], fill=pal["dark"], outline=pal["trim"])
        d.rectangle([273, 15, 279, 18], fill=pal["glow"])
        d.rectangle([288, 15, 294, 18], fill=pal["glow"])
        d.rectangle([282, 10, 285, 26], fill=pal["trim"])
        paint_hd_box(outer, 64, 10, 3, 3, 9, pal["primary"], pal["trim"], pal["glow"], material="fur")
        paint_hd_box(outer, 90, 0, 3, 2, 7, pal["trim"], pal["gold"], rgb("#FFFFFF"), material="plate")
        paint_hd_box(outer, 94, 10, 3, 7, 3, pal["accent"], pal["trim"], shade(pal["accent"], 1.3), material="fur")
        paint_hd_box(outer, 64, 26, 10, 3, 7, pal["metal"], pal["trim"], rgb("#FFFFFF"), material="plate", rivets=True)
        paint_hd_box(outer, 64, 38, 8, 6, 2, pal["primary"], pal["trim"], pal["glow"], material="plate", rivets=True)
        # Royal Golden Oath Anchor Crest directly on Knight 3D breastplate (px 264..296, 160..184)
        d.rectangle([278, 163, 282, 181], fill=pal["trim"], outline=pal["dark"])
        d.rectangle([271, 168, 289, 172], fill=pal["trim"], outline=pal["dark"])
        d.arc([271, 171, 289, 183], 15, 165, fill=pal["trim"], width=3)
        d.rectangle([279, 169, 281, 171], fill=pal["glow"])
        paint_hd_box(outer, 86, 38, 9, 4, 7, pal["metal"], pal["trim"], pal["primary"], material="plate", rivets=True)
        paint_hd_box(outer, 64, 48, 10, 15, 2, pal["accent"], pal["trim"], pal["gold"], material="cloth", runes=pal["trim"])
        paint_hd_box(outer, 90, 48, 4, 5, 2, pal["metal"], pal["trim"], pal["primary"], material="plate", rivets=True)
        paint_hd_box(outer, 102, 22, 6, 6, 7, pal["metal"], pal["trim"], rgb("#FFFFFF"), material="plate", rivets=True)
        paint_hd_box(outer, 102, 36, 5, 2, 6, pal["primary"], pal["trim"], pal["gold"], material="plate", rivets=True)
    elif hero == "mage":
        m_edge = shade(pal["trim"], 0.65)
        paint_hd_box(outer, 64, 0, 16, 2, 16, pal["primary"], m_edge, pal["glow"], material="cloth", runes=pal["accent"])
        paint_hd_box(outer, 64, 18, 9, 4, 9, pal["primary"], m_edge, pal["glow"], material="cloth", runes=pal["glow"])
        paint_hd_box(outer, 100, 18, 6, 5, 6, pal["dark"], m_edge, pal["glow"], material="cloth")
        paint_hd_box(outer, 108, 0, 3, 5, 3, pal["dark"], m_edge, pal["glow"], material="cloth")
        paint_hd_box(outer, 64, 34, 11, 5, 7, pal["primary"], m_edge, pal["glow"], material="cloth", runes=pal["trim"])
        paint_hd_box(outer, 64, 46, 8, 6, 6, pal["dark"], m_edge, pal["glow"], material="cloth", runes=pal["glow"])
        paint_hd_box(outer, 94, 46, 8, 8, 2, pal["primary"], m_edge, pal["accent"], material="cloth", runes=pal["glow"])
        paint_hd_box(outer, 102, 30, 5, 5, 6, pal["metal"], pal["accent"], pal["glow"], material="plate", rivets=True)
        paint_hd_box(outer, 102, 42, 5, 4, 6, pal["primary"], m_edge, pal["glow"], material="cloth", runes=pal["accent"])
    elif hero == "paladin":
        paint_hd_box(outer, 64, 0, 10, 3, 10, pal["trim"], pal["metal"], pal["gold"], material="plate", rivets=True)
        paint_hd_box(outer, 104, 0, 3, 3, 2, pal["metal"], pal["trim"], pal["gold"], material="plate")
        paint_hd_box(outer, 104, 6, 2, 2, 2, pal["metal"], pal["trim"], pal["gold"], material="plate")
        paint_hd_box(outer, 64, 14, 2, 5, 4, pal["trim"], pal["primary"], pal["gold"], material="plate")
        paint_hd_box(outer, 64, 26, 11, 4, 7, pal["primary"], pal["trim"], pal["gold"], material="plate", rivets=True)
        paint_hd_box(outer, 64, 38, 9, 6, 2, pal["primary"], pal["trim"], pal["glow"], material="plate", rivets=True)
        # Radiant Royal Blue & Golden Sunburst Cross directly on Paladin 3D breastplate (px 264..300, 160..184)
        d.rectangle([274, 161, 290, 183], fill=pal["dark"], outline=pal["trim"])
        d.rectangle([280, 163, 284, 181], fill=pal["trim"])
        d.rectangle([275, 169, 289, 174], fill=pal["trim"])
        d.rectangle([281, 170, 283, 173], fill=pal["glow"])
        paint_hd_box(outer, 64, 48, 7, 7, 7, pal["dark"], pal["trim"], pal["glow"], material="cloth", runes=pal["trim"])
        paint_hd_box(outer, 94, 48, 7, 8, 2, pal["dark"], pal["trim"], pal["glow"], material="cloth", runes=pal["trim"])
        paint_hd_box(outer, 100, 22, 6, 6, 7, pal["primary"], pal["trim"], pal["gold"], material="plate", rivets=True)
        paint_hd_box(outer, 100, 36, 4, 3, 6, pal["trim"], pal["metal"], pal["gold"], material="plate")
    elif hero == "ranger":
        paint_hd_box(outer, 64, 0, 10, 3, 12, pal["primary"], pal["dark"], pal["accent"], material="cloth")
        paint_hd_box(outer, 64, 16, 2, 6, 9, pal["primary"], pal["dark"], pal["accent"], material="cloth")
        paint_hd_box(outer, 88, 16, 7, 6, 3, pal["primary"], pal["dark"], pal["accent"], material="cloth")
        paint_hd_box(outer, 64, 28, 12, 4, 7, pal["trim"], shade(pal["trim"], 0.72), pal["gold"], material="fur")
        paint_hd_box(outer, 64, 42, 9, 5, 6, pal["primary"], pal["dark"], pal["accent"], material="cloth", runes=pal["accent"])
        paint_hd_box(outer, 102, 24, 4, 10, 3, pal["dark"], pal["accent"], pal["metal"], material="leather", rivets=True)
        paint_hd_box(outer, 102, 38, 5, 2, 4, pal["trim"], pal["dark"], pal["gold"], material="fur")
        for ax, col in ((106, pal["trim"]), (111, pal["glow"]), (116, pal["trim"]), (121, pal["glow"])):
            paint_hd_box(outer, ax, 12, 1, 4, 1, col, pal["dark"], rgb("#FFFFFF"), material="cloth")
        paint_hd_box(outer, 102, 44, 5, 5, 6, pal["primary"], pal["dark"], pal["accent"], material="leather", rivets=True)
    elif hero == "rogue":
        paint_hd_box(outer, 64, 0, 10, 3, 11, pal["dark"], pal["accent"], pal["trim"], material="cloth")
        paint_hd_box(outer, 64, 15, 6, 5, 3, pal["primary"], pal["dark"], pal["accent"], material="cloth")
        paint_hd_box(outer, 86, 15, 9, 3, 2, pal["dark"], pal["accent"], pal["glow"], material="cloth")
        paint_hd_box(outer, 64, 28, 11, 4, 7, pal["accent"], pal["dark"], pal["glow"], material="cloth", runes=pal["glow"])
        paint_hd_box(outer, 64, 42, 9, 3, 6, pal["dark"], pal["metal"], pal["accent"], material="leather", rivets=True)
        paint_hd_box(outer, 94, 42, 3, 12, 1, pal["accent"], pal["dark"], pal["glow"], material="cloth")
        paint_hd_box(outer, 104, 42, 3, 11, 1, pal["primary"], pal["accent"], pal["glow"], material="cloth")
        paint_hd_box(outer, 102, 24, 6, 5, 6, pal["primary"], pal["metal"], pal["glow"], material="plate", rivets=True)
        paint_hd_box(outer, 102, 35, 3, 2, 4, pal["metal"], pal["dark"], pal["glow"], material="plate")

    outer.save(os.path.join(TEX_ARMOR, f"{hero}_layer_1.png"))

    # =========================================================================
    # 256x128 INNER LAYER (<hero>_layer_2.png) — 4x HD Leggings!
    # =========================================================================
    inner = Image.new("RGBA", (64 * HD, 32 * HD), (0, 0, 0, 0))
    ipx = inner.load()
    idraw = ImageDraw.Draw(inner)
    paint_hd_box(inner, 16, 16, 8, 12, 4, pal["dark"], pal["trim"], pal["accent"], material=body_mat)
    for y in range(64, 104):
        for x in range(64, 160):
            ipx[x, y] = (0, 0, 0, 0)
    paint_hd_box(inner, 0, 16, 4, 12, 4, shade(pal["primary"], 0.9), armor_border, pal["metal"], pal["dark"],
                 material=body_mat, rivets=rivets)
    # Detailed sculpted knee-guards on front of leggings (logical x=4..8, y=24..27 -> px 16..32, 96..108)
    idraw.rectangle([17, 96, 30, 108], fill=pal["metal"] if hero in ("knight", "paladin", "berserker") else pal["dark"], outline=armor_border)
    idraw.rectangle([20, 99, 27, 105], fill=armor_border)
    idraw.rectangle([22, 100, 25, 104], fill=pal["glow"])
    # Straps around thighs
    idraw.rectangle([0, 84, 63, 87], fill=pal["dark"])
    idraw.rectangle([0, 85, 63, 86], fill=armor_border)
    inner.save(os.path.join(TEX_ARMOR, f"{hero}_layer_2.png"))
    return outer, inner


# =============================================================================
# 2. SHADED 32x32 RPG ARMOR INVENTORY ICONS (28 items)
# =============================================================================

def shade_icon(img: Image.Image, outline_col=(14, 12, 18, 255)) -> Image.Image:
    """Applies directional RPG specular lighting + crisp 1px dark silhouette outline."""
    w, h = img.size
    src = img.load()
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dst = out.load()
    for y in range(h):
        for x in range(w):
            c = src[x, y]
            if c[3] > 20:
                lit = 1.16 - 0.28 * (y / h) + 0.10 * (0.5 - x / w)
                n = (_hash(x, y) - 0.5) * 0.08
                dst[x, y] = shade(c, lit + n)
    # 1px dark crisp outline
    fin = out.copy()
    fpx = fin.load()
    for y in range(h):
        for x in range(w):
            if dst[x, y][3] == 0:
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + ox, y + oy
                    if 0 <= nx < w and 0 <= ny < h and dst[nx, ny][3] > 180:
                        fpx[x, y] = outline_col
                        break
    return fin


def generate_armor_icons(hero: str) -> dict[str, Image.Image]:
    pal = PALETTES[hero]
    icons = {}
    helm_col = pal["metal"] if hero in ("knight", "paladin") else pal["primary"]

    # HELMET
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if hero == "mage":
        d.polygon([(17, 2), (24, 7), (21, 18), (10, 18), (13, 8)], fill=pal["primary"])
        d.polygon([(17, 3), (22, 8), (19, 17), (15, 17)], fill=shade(pal["primary"], 1.3))
        d.rectangle([10, 16, 21, 19], fill=pal["trim"])
        d.rectangle([14, 16, 17, 19], fill=pal["glow"])
        d.polygon([(2, 20), (29, 20), (27, 25), (4, 25)], fill=pal["dark"])
        d.rectangle([3, 20, 28, 22], fill=pal["trim"])
    else:
        d.rounded_rectangle([8, 10, 23, 25], radius=4, fill=helm_col)
        d.rectangle([9, 11, 22, 13], fill=pal["gold"] if hero in ("knight", "paladin") else shade(helm_col, 1.2))
        d.rectangle([8, 23, 23, 25], fill=pal["trim"])
        d.rectangle([11, 16, 20, 22], fill=pal["dark"])
        d.rectangle([12, 18, 14, 19], fill=pal["glow"])
        d.rectangle([17, 18, 19, 19], fill=pal["glow"])
        d.rectangle([15, 10, 16, 23], fill=pal["trim"])
        if hero == "berserker":
            d.polygon([(8, 15), (2, 12), (3, 5), (6, 8), (9, 12)], fill=pal["trim"])
            d.polygon([(23, 15), (29, 12), (28, 5), (25, 8), (22, 12)], fill=pal["trim"])
            d.rectangle([3, 5, 5, 7], fill=pal["dark"]); d.rectangle([26, 5, 28, 7], fill=pal["dark"])
            d.rectangle([10, 8, 21, 11], fill=pal["trim"])
        elif hero == "druid":
            d.line([(9, 11), (4, 5), (2, 8)], fill=pal["metal"], width=2)
            d.line([(22, 11), (27, 5), (29, 8)], fill=pal["metal"], width=2)
            d.ellipse([2, 2, 9, 8], fill=pal["trim"]); d.ellipse([4, 3, 7, 6], fill=pal["gold"])
            d.ellipse([22, 2, 29, 8], fill=pal["trim"]); d.ellipse([24, 3, 27, 6], fill=pal["gold"])
            d.rectangle([10, 9, 21, 12], fill=pal["accent"])
        elif hero == "knight":
            d.polygon([(14, 2), (18, 2), (20, 10), (12, 10)], fill=pal["primary"])
            d.rectangle([15, 3, 17, 9], fill=pal["trim"])
        elif hero == "paladin":
            d.polygon([(7, 11), (7, 4), (11, 8), (16, 3), (20, 8), (24, 4), (24, 11)], fill=pal["trim"])
            d.rectangle([15, 5, 16, 9], fill=pal["glow"])
        elif hero == "ranger":
            d.polygon([(6, 11), (16, 5), (25, 11), (26, 25), (22, 25), (21, 13), (10, 13), (9, 25), (5, 25)], fill=pal["primary"])
            d.rectangle([9, 12, 22, 13], fill=pal["trim"])
        elif hero == "rogue":
            d.polygon([(6, 12), (16, 4), (25, 12), (25, 25), (6, 25)], fill=pal["dark"])
            d.rectangle([10, 15, 21, 20], fill=rgb("#080810"))
            d.rectangle([12, 17, 14, 18], fill=pal["glow"]); d.rectangle([17, 17, 19, 18], fill=pal["glow"])
            d.rectangle([7, 21, 24, 25], fill=pal["accent"])
    icons["helmet"] = shade_icon(im)

    # CHESTPLATE
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pcol = pal["metal"] if hero in ("knight", "paladin") else pal["primary"]
    d.rounded_rectangle([2, 5, 11, 15], radius=2, fill=pcol)
    d.rounded_rectangle([20, 5, 29, 15], radius=2, fill=pcol)
    d.rectangle([3, 6, 10, 8], fill=pal["trim"]); d.rectangle([21, 6, 28, 8], fill=pal["trim"])
    d.rectangle([9, 7, 22, 27], fill=pal["primary"])
    d.rectangle([10, 8, 21, 10], fill=pal["trim"])
    d.rectangle([14, 11, 17, 24], fill=pal["dark"] if hero == "paladin" else pal["trim"])
    d.rectangle([12, 14, 19, 16], fill=pal["trim"])
    d.rectangle([15, 14, 16, 16], fill=pal["glow"])
    d.rectangle([9, 22, 22, 25], fill=pal["dark"])
    d.rectangle([14, 22, 17, 25], fill=pal["trim"])
    if hero in ("berserker", "ranger"):
        d.rectangle([5, 6, 26, 11], fill=pal["trim"])
    elif hero == "druid":
        d.ellipse([3, 4, 9, 10], fill=pal["trim"]); d.ellipse([22, 4, 28, 10], fill=pal["trim"])
    elif hero == "knight":
        d.polygon([(7, 24), (24, 24), (27, 29), (4, 29)], fill=pal["accent"])
    icons["chestplate"] = shade_icon(im)

    # LEGGINGS
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 4, 23, 10], fill=pal["dark"])
    d.rectangle([8, 5, 23, 8], fill=pal["trim"])
    d.rectangle([14, 5, 17, 9], fill=pal["glow"])
    d.rectangle([8, 10, 14, 28], fill=pal["primary"]); d.rectangle([17, 10, 23, 28], fill=pal["primary"])
    d.rectangle([8, 16, 14, 21], fill=pal["trim"]); d.rectangle([17, 16, 23, 21], fill=pal["trim"])
    d.rectangle([10, 17, 12, 19], fill=pal["glow"]); d.rectangle([19, 17, 21, 19], fill=pal["glow"])
    icons["leggings"] = shade_icon(im)

    # BOOTS
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([5, 10, 13, 25], fill=pal["dark"]); d.rectangle([2, 21, 13, 27], fill=pal["primary"])
    d.rectangle([5, 10, 13, 13], fill=pal["trim"]); d.rectangle([3, 25, 13, 27], fill=pal["trim"])
    d.rectangle([8, 15, 10, 18], fill=pal["glow"])
    d.rectangle([18, 10, 26, 25], fill=pal["dark"]); d.rectangle([18, 21, 29, 27], fill=pal["primary"])
    d.rectangle([18, 10, 26, 13], fill=pal["trim"]); d.rectangle([18, 25, 28, 27], fill=pal["trim"])
    d.rectangle([21, 15, 23, 18], fill=pal["glow"])
    icons["boots"] = shade_icon(im)

    for piece, icon_img in icons.items():
        iid = f"{hero}_{piece}"
        icon_img.save(os.path.join(TEX_ITEM, f"{iid}.png"))
        with open(os.path.join(MOD_ITEM, f"{iid}.json"), "w", encoding="utf-8") as f:
            json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{iid}"}}, f, indent=2)
    return icons


# =============================================================================
# 3. HIGH-RESOLUTION SCULPTED 3D VOXEL WEAPONS (48x64, 90-160 BEVELED CUBES!)
# =============================================================================

class HDWeaponCanvas:
    """High-res 48x64 sculpted 3D weapon canvas with continuous multi-depth relief & greedy meshing."""

    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.depth = np.zeros((height, width), dtype=np.float32)

    def put(self, x: int, y: int, color, thickness: float, force: bool = False):
        if 0 <= x < self.w and 0 <= y < self.h:
            if force or thickness >= self.depth[y, x] - 0.05 or self.img.getpixel((x, y))[3] == 0:
                self.img.putpixel((x, y), color)
                self.depth[y, x] = max(self.depth[y, x], thickness)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color, thickness: float, bevel: bool = False, stripe=None):
        xa, xb = min(x0, x1), max(x0, x1)
        ya, yb = min(y0, y1), max(y0, y1)
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                lit = 1.12 - 0.22 * ((x - xa) / max(1, xb - xa))
                c = shade(color, lit)
                t = thickness
                if stripe and ((y - ya) % 3 == 0):
                    c = blend(c, stripe, 0.55)
                if bevel and (x in (xa, xb) or y in (ya, yb)):
                    c = shade(color, 0.72 if (x == xb or y == yb) else 1.24)
                    t = max(0.7, thickness * 0.74)
                self.put(x, y, c, t, force=True)

    def line(self, x0: float, y0: float, x1: float, y1: float, color, thickness: float, radius: float = 1.2, bark: bool = False):
        steps = max(1, int(math.hypot(x1 - x0, y1 - y0) * 3))
        for i in range(steps + 1):
            t = i / steps
            cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            ri = int(math.ceil(radius))
            for dy in range(-ri, ri + 1):
                for dx in range(-ri, ri + 1):
                    dist = math.hypot(dx, dy)
                    if dist <= radius + 0.15:
                        px, py = int(round(cx + dx)), int(round(cy + dy))
                        lit = 1.18 - 0.32 * (dx / max(1.0, radius))
                        if bark:
                            lit += 0.14 * math.sin(py * 0.7 + dx * 1.1)
                        c = shade(color, lit)
                        self.put(px, py, c, thickness * (1.0 - 0.25 * (dist / max(0.5, radius))))

    def disc(self, cx: float, cy: float, r: float, color, thickness: float, edge_color=None, hi_color=None):
        ri = int(math.ceil(r))
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                dist = math.hypot(dx, dy)
                if dist <= r + 0.12:
                    frac = dist / max(0.01, r)
                    if edge_color and frac > 0.75:
                        c = edge_color
                    elif hi_color and dx < 0 and dy < 0 and frac < 0.55:
                        c = blend(color, hi_color, 0.6)
                    else:
                        c = shade(color, 1.20 - 0.42 * frac)
                    t = max(0.7, thickness * (1.0 - 0.38 * frac))
                    self.put(int(round(cx + dx)), int(round(cy + dy)), c, t, force=True)

    def to_elements(self, scale: float = 0.40, y_offset: float = -4.5) -> list[dict]:
        arr = np.array(self.img)
        mask = arr[:, :, 3] > 20
        # Quantize depth to 0.5 steps so greedy meshing produces ~80-160 ultra-clean sculpted cubes
        qdepth = np.where(mask, np.round(self.depth * 2.0) / 2.0, 0.0)
        visited = np.zeros((self.h, self.w), dtype=bool)
        elements = []
        cx_img = self.w / 2.0

        for y in range(self.h):
            for x in range(self.w):
                if not mask[y, x] or visited[y, x]:
                    continue
                dval = float(qdepth[y, x])
                x1 = x + 1
                while x1 < self.w and mask[y, x1] and not visited[y, x1] and float(qdepth[y, x1]) == dval:
                    x1 += 1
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

                mx0 = round(8.0 + (x - cx_img) * scale, 3)
                mx1 = round(8.0 + (x1 - cx_img) * scale, 3)
                my0 = round(y_offset + (self.h - y1) * scale, 3)
                my1 = round(y_offset + (self.h - y) * scale, 3)
                half_z = round(max(0.32, dval * scale * 0.68), 3)
                mz0 = round(8.0 - half_z, 3)
                mz1 = round(8.0 + half_z, 3)

                u0 = round(x * 16.0 / self.w, 4)
                u1 = round(x1 * 16.0 / self.w, 4)
                v0 = round(y * 16.0 / self.h, 4)
                v1 = round(y1 * 16.0 / self.h, 4)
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
    if kind == "bow":
        return {
            "thirdperson_righthand": {"rotation": [-80, 260, -40], "translation": [-1, -2, 2.5], "scale": [1.08, 1.08, 1.08]},
            "thirdperson_lefthand":  {"rotation": [-80, -280, 40], "translation": [-1, -2, 2.5], "scale": [1.08, 1.08, 1.08]},
            "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.76, 0.76, 0.76]},
            "firstperson_lefthand":  {"rotation": [0, 90, -25], "translation": [1.13, 3.2, 1.13], "scale": [0.76, 0.76, 0.76]},
            "gui":    {"rotation": [0, 0, -45], "translation": [0.0, 0.0, 0.0], "scale": [0.74, 0.74, 0.74]},
            "ground": {"rotation": [0, 0, 0],   "translation": [0, 3, 0],       "scale": [0.52, 0.52, 0.52]},
            "fixed":  {"rotation": [0, 180, 0], "translation": [0, 0, 0],       "scale": [0.85, 0.85, 0.85]},
        }
    if kind == "dagger":
        return {
            "thirdperson_righthand": {"rotation": [0, -90, 12], "translation": [0, 3.5, 1.2], "scale": [0.96, 0.96, 0.96]},
            "thirdperson_lefthand":  {"rotation": [0, 90, -12], "translation": [0, 3.5, 1.2], "scale": [0.96, 0.96, 0.96]},
            "firstperson_righthand": {"rotation": [0, -90, 20], "translation": [1.5, 3.6, 1.0], "scale": [0.72, 0.72, 0.72]},
            "firstperson_lefthand":  {"rotation": [0, 90, -20], "translation": [1.5, 3.6, 1.0], "scale": [0.72, 0.72, 0.72]},
            "gui":    {"rotation": [0, 0, -45], "translation": [0.0, -0.5, 0.0], "scale": [0.82, 0.82, 0.82]},
            "ground": {"rotation": [0, 0, 0],   "translation": [0, 3, 0],        "scale": [0.58, 0.58, 0.58]},
            "fixed":  {"rotation": [0, 180, 0], "translation": [0, 0, 0],        "scale": [0.85, 0.85, 0.85]},
        }
    scale_3p = 1.18 if kind in ("axe", "hammer", "staff") else 1.10
    return {
        "thirdperson_righthand": {"rotation": [0, -90, 8], "translation": [0, 5.4, 1.4], "scale": [scale_3p, scale_3p, scale_3p]},
        "thirdperson_lefthand":  {"rotation": [0, 90, -8], "translation": [0, 5.4, 1.4], "scale": [scale_3p, scale_3p, scale_3p]},
        "firstperson_righthand": {"rotation": [0, -90, 18], "translation": [1.8, 3.2, 0.8], "scale": [0.68, 0.68, 0.68]},
        "firstperson_lefthand":  {"rotation": [0, 90, -18], "translation": [1.8, 3.2, 0.8], "scale": [0.68, 0.68, 0.68]},
        "gui":    {"rotation": [0, 0, -45], "translation": [0.0, -0.8, 0.0], "scale": [0.70, 0.70, 0.70]},
        "ground": {"rotation": [0, 0, 0],   "translation": [0, 3.2, 0],      "scale": [0.50, 0.50, 0.50]},
        "fixed":  {"rotation": [0, 180, 0], "translation": [0, 0, 0],        "scale": [0.82, 0.82, 0.82]},
    }


def save_weapon(wid: str, canvas: HDWeaponCanvas, kind: str, scale: float = 0.40, y_off: float = -4.5, overrides=None):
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


def build_weapons() -> dict[str, tuple[HDWeaponCanvas, dict]]:
    built = {}

    # -------------------------------------------------------------------------
    # 1. BERSERKER AXE ("Bloodreaver") — 48x64 Sculpted Nordic Double Greataxe
    # -------------------------------------------------------------------------
    pal = PALETTES["berserker"]
    c = HDWeaponCanvas(48, 64)
    # Leather-wrapped ribbed haft + forged iron rings + spiked pommel
    c.rect(22, 10, 25, 58, pal["accent"], 3.0, stripe=pal["dark"])
    for y in (15, 25, 36, 46, 54):
        c.rect(21, y, 26, y + 2, pal["dark"], 3.6, bevel=True)
        c.rect(22, y + 1, 25, y + 1, pal["gold"], 3.8)
    c.rect(20, 58, 27, 62, pal["metal"], 4.2, bevel=True)
    c.rect(22, 62, 25, 63, pal["glow"], 3.0)
    # Top spear finial
    for y in range(2, 11):
        hw = max(0, (y - 2) // 3)
        c.rect(23 - hw, y, 24 + hw, y, pal["metal"] if y < 6 else pal["dark"], 3.0 - (10 - y) * 0.15)
    # Twin scalloped Nordic crescent axe blades (multi-depth sculpted bevels!)
    for side in (-1, 1):
        for dy in range(-12, 13):
            y = 19 + dy
            # Scalloped crescent outer curve + inner cutout
            outer_r = int(17.5 - (dy * dy) * 0.045 + 2.2 * math.cos(dy * 0.32))
            inner_r = 4 if abs(dy) < 7 else int(4 + (abs(dy) - 6) * 0.9)
            for dx in range(inner_r, outer_r + 1):
                x = (24 + dx) if side == 1 else (23 - dx)
                dist_edge = outer_r - dx
                if dist_edge <= 1:
                    c.put(x, y, rgb("#E6ECF5") if dist_edge == 0 else pal["metal"], 1.0, force=True)
                elif dist_edge <= 3:
                    c.put(x, y, shade(pal["metal"], 0.88), 1.6, force=True)
                elif dist_edge <= 8:
                    # Crimson blade body with glowing blood-rune channel
                    is_rune = (dist_edge == 5 and abs(dy) <= 7 and (dy % 2 == 0))
                    c.put(x, y, pal["glow"] if is_rune else shade(pal["primary"], 1.12 - abs(dy) * 0.02), 2.4, force=True)
                else:
                    c.put(x, y, pal["dark"], 3.4, force=True)
    # Heavy embossed central crimson socket with iron rivets & ember gem
    c.rect(19, 13, 28, 25, pal["dark"], 4.6, bevel=True)
    c.rect(20, 15, 27, 23, pal["primary"], 5.0, bevel=True)
    c.disc(23.5, 19, 2.8, pal["glow"], 5.6, edge_color=pal["gold"], hi_color=rgb("#FFFFFF"))
    built["berserker_axe"] = (c, save_weapon("berserker_axe", c, "axe", scale=0.40, y_off=-4.8))

    # -------------------------------------------------------------------------
    # 2. DRUID STAFF ("Rootwood Staff") — 48x64 Organic Gnarled Sakura Branch Staff
    # -------------------------------------------------------------------------
    pal = PALETTES["druid"]
    c = HDWeaponCanvas(48, 64)
    # Organic twisting bark shaft + flaring bottom roots
    for y in range(14, 62):
        cx = 23.5 + 2.6 * math.sin(y * 0.14) + 0.9 * math.cos(y * 0.31)
        rad_s = 2.1 if y < 56 else 2.6
        c.line(cx, y, cx, y, pal["dark"], 3.4, radius=rad_s, bark=True)
        if y % 6 in (0, 1):
            c.put(int(round(cx + 2)), y, pal["accent"], 3.8, force=True)
    c.line(23, 56, 18, 62, pal["dark"], 2.8, radius=1.2, bark=True)
    c.line(25, 56, 30, 62, pal["dark"], 2.8, radius=1.2, bark=True)
    # Twisted upper branches cradling emerald nature orb
    c.line(24, 22, 13, 10, pal["dark"], 3.0, radius=1.6, bark=True)
    c.line(24, 20, 35, 9, pal["dark"], 3.0, radius=1.6, bark=True)
    c.line(24, 18, 23, 5, pal["dark"], 3.2, radius=1.5, bark=True)
    c.line(16, 13, 10, 16, pal["dark"], 2.4, radius=1.1, bark=True)
    c.line(32, 12, 38, 15, pal["dark"], 2.4, radius=1.1, bark=True)
    # Radiant emerald heartwood sap orb
    c.disc(24, 15, 4.2, pal["glow"], 5.2, edge_color=pal["accent"], hi_color=rgb("#E4FFE0"))
    # Lush layered 3D sakura blossom clusters
    for bx, by, br in ((12, 9, 5.2), (35, 8, 5.5), (23, 5, 4.8), (10, 16, 3.6), (37, 15, 3.8), (28, 18, 3.4)):
        c.disc(bx, by, br, pal["trim"], 4.6, edge_color=shade(pal["trim"], 0.72), hi_color=pal["gold"])
        c.disc(bx - 1, by - 1, br * 0.45, pal["gold"], 5.2, hi_color=rgb("#FFFFFF"))
    # Fresh green sprouting leaves along trunk
    for lx, ly in ((18, 28), (30, 34), (19, 44), (29, 50)):
        c.disc(lx, ly, 2.6, pal["accent"], 3.4, edge_color=pal["primary"], hi_color=pal["glow"])
    built["druid_staff"] = (c, save_weapon("druid_staff", c, "staff", scale=0.40, y_off=-4.8))

    # -------------------------------------------------------------------------
    # 3. KNIGHT SWORD ("Oathblade") — 40x64 Royal Winged Greatsword
    # -------------------------------------------------------------------------
    pal = PALETTES["knight"]
    c = HDWeaponCanvas(40, 64)
    # Wrapped cobalt leather grip + ornate golden crown pommel with sapphire jewel
    c.rect(18, 48, 21, 58, pal["primary"], 3.0, stripe=pal["dark"])
    c.rect(16, 57, 23, 62, pal["trim"], 4.2, bevel=True)
    c.disc(19.5, 59.5, 2.0, pal["glow"], 4.8, edge_color=pal["primary"], hi_color=rgb("#FFFFFF"))
    # Sculpted golden winged crossguard sweeping upward
    c.rect(6, 43, 33, 47, pal["trim"], 4.4, bevel=True)
    c.line(7, 45, 3, 40, pal["trim"], 3.8, radius=1.7)
    c.line(32, 45, 36, 40, pal["trim"], 3.8, radius=1.7)
    c.rect(15, 41, 24, 48, pal["gold"], 5.0, bevel=True)
    c.disc(19.5, 44.5, 2.6, pal["glow"], 5.6, edge_color=pal["primary"], hi_color=rgb("#FFFFFF"))
    # Wide diamond-beveled royal greatsword blade with fuller groove & glowing oath runes
    for y in range(4, 42):
        # Taper cleanly to a razor point at y=2..10
        hw = 5 if y >= 11 else max(1, int((y - 2) * 0.62))
        for dx in range(-hw, hw + 1):
            x = 19 + dx if dx <= 0 else 20 + dx - 1
            adx = abs(dx)
            if adx >= hw:
                c.put(x, y, rgb("#F4F8FF"), 1.0, force=True)                    # Razor edge
            elif adx >= hw - 1:
                c.put(x, y, pal["metal"], 1.8, force=True)                      # Bright silver bevel
            elif adx == 0:
                col = pal["glow"] if (18 <= y <= 38 and y % 4 == 0) else pal["primary"]
                c.put(x, y, col, 3.6, force=True)                               # Central oath ridge
            else:
                c.put(x, y, shade(pal["metal"], 0.88 if dx > 0 else 1.06), 2.8, force=True)
    c.rect(19, 2, 20, 4, rgb("#FFFFFF"), 1.2)
    built["knight_sword"] = (c, save_weapon("knight_sword", c, "sword", scale=0.40, y_off=-4.8))

    # -------------------------------------------------------------------------
    # 4. MAGE STAFF ("Arcane Staff") — 44x64 Crystal Scepter with Orbiting Prongs
    # -------------------------------------------------------------------------
    pal = PALETTES["mage"]
    c = HDWeaponCanvas(44, 64)
    # Obsidian-indigo staff shaft with silver filigree bands & glowing runes
    c.rect(20, 22, 23, 58, pal["primary"], 3.0, stripe=pal["dark"])
    for y in (25, 34, 43, 52):
        c.rect(19, y, 24, y + 2, pal["accent"], 3.8, bevel=True)
        c.rect(20, y + 1, 23, y + 1, pal["glow"], 4.0)
    # Bottom faceted arcane finial
    c.rect(19, 58, 24, 60, pal["metal"], 3.8, bevel=True)
    c.rect(20, 61, 23, 63, pal["glow"], 3.2)
    # Intricate sculpted arcane crescent halo cradle
    for ang_deg in range(0, 360, 4):
        ang = math.radians(ang_deg)
        # Outer silver-amethyst ring with gap at very top
        if 75 < ang_deg < 105:
            continue
        rx = 21.5 + 10.5 * math.cos(ang)
        ry = 13.5 - 10.5 * math.sin(ang)
        c.disc(rx, ry, 1.7, pal["accent"] if (ang_deg % 20 < 10) else pal["metal"], 3.6, edge_color=pal["trim"])
    # Sweeping inner violet prongs cradling the crystal
    c.line(21.5, 23, 12, 17, pal["accent"], 3.8, radius=1.4)
    c.line(21.5, 23, 31, 17, pal["accent"], 3.8, radius=1.4)
    c.line(12, 17, 15, 7, pal["trim"], 3.4, radius=1.2)
    c.line(31, 17, 28, 7, pal["trim"], 3.4, radius=1.2)
    # Monumental 3D faceted cyan-violet diamond crystal floating in center!
    for dy in range(-7, 8):
        hw = max(0, int(5.4 - abs(dy) * 0.72))
        for dx in range(-hw, hw + 1):
            x, y = int(21.5 + dx), int(13.5 + dy)
            dist = abs(dx) + abs(dy) * 0.7
            if dist <= 1.8:
                col = rgb("#FFFFFF")
            elif dist <= 3.8:
                col = pal["glow"]
            else:
                col = pal["trim"] if dx >= 0 else pal["gold"]
            c.put(x, y, col, 5.6 - dist * 0.55, force=True)
    # Top floating spark spire
    c.rect(21, 0, 22, 3, pal["glow"], 2.8)
    built["mage_staff"] = (c, save_weapon("mage_staff", c, "staff", scale=0.40, y_off=-4.8))

    # -------------------------------------------------------------------------
    # 5. PALADIN HAMMER ("Dawnhammer") — 48x64 Monumental Golden Warhammer
    # -------------------------------------------------------------------------
    pal = PALETTES["paladin"]
    c = HDWeaponCanvas(48, 64)
    # Gilded ringed haft + royal blue grip wraps + crown pommel
    c.rect(22, 22, 25, 58, pal["trim"], 3.4, stripe=pal["dark"])
    for y in (26, 35, 44, 53):
        c.rect(20, y, 27, y + 2, pal["dark"], 4.0, bevel=True)
        c.rect(21, y + 1, 26, y + 1, pal["metal"], 4.2)
    c.rect(20, 58, 27, 62, pal["metal"], 4.6, bevel=True)
    c.rect(22, 59, 25, 61, pal["glow"], 4.8)
    # Monumental beveled golden warhammer head (thick Z = 7.6!)
    c.rect(7, 6, 40, 23, pal["trim"], 6.8, bevel=True)
    # Heavy chamfered ivory-steel striking faces on both ends
    c.rect(4, 4, 10, 25, pal["primary"], 7.4, bevel=True)
    c.rect(37, 4, 43, 25, pal["primary"], 7.4, bevel=True)
    c.rect(5, 5, 9, 24, pal["metal"], 7.8)
    c.rect(38, 5, 42, 24, pal["metal"], 7.8)
    # Recessed royal blue panels inlaid with radiant golden-white dawn cross
    c.rect(14, 8, 33, 21, pal["dark"], 7.0, bevel=True)
    c.rect(22, 8, 25, 21, pal["trim"], 7.6)
    c.rect(15, 13, 32, 16, pal["trim"], 7.6)
    c.rect(23, 9, 24, 20, pal["glow"], 8.0)
    c.rect(16, 14, 31, 15, pal["glow"], 8.0)
    # Golden crown finial atop hammer head
    c.rect(17, 3, 30, 6, pal["metal"], 5.2, bevel=True)
    c.rect(22, 1, 25, 4, pal["glow"], 4.6)
    built["paladin_hammer"] = (c, save_weapon("paladin_hammer", c, "hammer", scale=0.40, y_off=-4.8))

    # -------------------------------------------------------------------------
    # 6. RANGER BOW ("Windstring") — 44x60 Recurve Horn-Wood Longbow + 3 Pulls
    # -------------------------------------------------------------------------
    pal = PALETTES["ranger"]

    def make_bow(pull: int) -> HDWeaponCanvas:
        bw = HDWeaponCanvas(44, 60)
        bend = pull * 2.4
        pts = [
            (12 + bend * 0.8, 4),
            (22 + bend * 0.35, 11),
            (30 + bend * 0.15, 20),
            (32, 30),
            (30 + bend * 0.15, 40),
            (22 + bend * 0.35, 49),
            (12 + bend * 0.8, 56),
        ]
        # Layered sculpted yew limbs with dark backing & wood belly
        for i in range(len(pts) - 1):
            bw.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], pal["metal"], 3.8, radius=2.1, bark=True)
            bw.line(pts[i][0] - 1.2, pts[i][1], pts[i + 1][0] - 1.2, pts[i + 1][1], pal["dark"], 3.2, radius=1.2)
        # Cream leather grip & brass-banded limb wraps + emerald rune inlays
        bw.rect(30, 26, 35, 34, pal["trim"], 4.4, bevel=True, stripe=pal["accent"])
        bw.rect(24, 13, 28, 17, pal["trim"], 4.2, bevel=True)
        bw.rect(24, 43, 28, 47, pal["trim"], 4.2, bevel=True)
        bw.put(32, 29, pal["glow"], 4.8, force=True); bw.put(32, 30, pal["glow"], 4.8, force=True)
        # Sculpted curved ivory horn tips
        bw.disc(pts[0][0], pts[0][1], 2.5, pal["trim"], 4.2, edge_color=pal["accent"], hi_color=rgb("#FFFFFF"))
        bw.disc(pts[-1][0], pts[-1][1], 2.5, pal["trim"], 4.2, edge_color=pal["accent"], hi_color=rgb("#FFFFFF"))
        # Glowing emerald wind bowstring
        mid_x = 13.0 - pull * 3.8
        bw.line(pts[0][0], pts[0][1] + 2, mid_x, 30, pal["glow"], 1.3, radius=0.6)
        bw.line(mid_x, 30, pts[-1][0], pts[-1][1] - 2, pal["glow"], 1.3, radius=0.6)
        # Wind-charged feathered arrow on pull stages
        if pull > 0:
            ax0 = int(round(mid_x))
            ax1 = min(41, ax0 + 26)
            bw.line(ax0, 30, ax1, 30, pal["trim"], 2.2, radius=0.8)
            # Glowing emerald arrowhead + wind trail
            bw.rect(ax1 - 4, 28, ax1, 32, pal["glow"], 3.4, bevel=True)
            bw.rect(ax1 - 2, 29, ax1 + 1, 31, rgb("#E6FFE8"), 3.8)
            # Pine-green feathered fletching
            bw.rect(max(1, ax0), 27, max(4, ax0 + 5), 33, pal["primary"], 2.6)
            bw.rect(max(1, ax0 + 1), 28, max(3, ax0 + 4), 32, pal["glow"], 2.8)
        return bw

    bow_overrides = [
        {"predicate": {"pulling": 1}, "model": f"{NS}:item/ranger_bow_pulling_0"},
        {"predicate": {"pulling": 1, "pull": 0.65}, "model": f"{NS}:item/ranger_bow_pulling_1"},
        {"predicate": {"pulling": 1, "pull": 0.9}, "model": f"{NS}:item/ranger_bow_pulling_2"},
    ]
    c0 = make_bow(0)
    built["ranger_bow"] = (c0, save_weapon("ranger_bow", c0, "bow", scale=0.40, y_off=-3.6, overrides=bow_overrides))
    for st in (0, 1, 2):
        save_weapon(f"ranger_bow_pulling_{st}", make_bow(st + 1), "bow", scale=0.40, y_off=-3.6)

    # -------------------------------------------------------------------------
    # 7. ROGUE DAGGER ("Shadowfang") — 36x52 Wicked Curved Damascus Assassin Blade
    # -------------------------------------------------------------------------
    pal = PALETTES["rogue"]
    c = HDWeaponCanvas(36, 52)
    # Wrapped dark grip + amethyst ring pommel
    c.rect(16, 37, 19, 46, pal["dark"], 3.0, stripe=pal["accent"])
    c.disc(17.5, 48.5, 3.2, pal["metal"], 3.6, edge_color=pal["accent"])
    c.disc(17.5, 48.5, 1.4, pal["glow"], 4.0, hi_color=rgb("#FFFFFF"))
    # Swept asymmetrical assassin knuckle-guard
    c.rect(10, 34, 25, 37, pal["metal"], 4.0, bevel=True)
    c.line(10, 35, 7, 31, pal["accent"], 3.4, radius=1.4)
    c.line(25, 36, 28, 39, pal["accent"], 3.4, radius=1.4)
    c.disc(17.5, 35.5, 2.0, pal["glow"], 4.4, edge_color=pal["accent"])
    # Curved wicked shadow blade with serrated spine & glowing amethyst edge!
    for y in range(4, 34):
        curve = 3.2 * math.sin((34 - y) * 0.11)
        cx = int(round(16.5 + curve))
        width_b = 5 if y > 14 else max(2, int((y - 3) * 0.45))
        for dx in range(-2, width_b + 1):
            x = cx + dx
            if dx == width_b:
                c.put(x, y, pal["glow"] if y < 28 else pal["gold"], 1.0, force=True)   # Razor glowing edge
            elif dx >= width_b - 2:
                c.put(x, y, pal["metal"], 2.0, force=True)                             # Honed bevel
            elif dx == -2 and (y % 4 in (0, 1)) and y < 26:
                c.put(x, y, pal["accent"], 2.2, force=True)                            # Serrated tooth
            else:
                c.put(x, y, pal["primary"] if ((x + y) % 3) else pal["dark"], 3.2, force=True)
    c.rect(19, 2, 20, 4, pal["glow"], 1.4)
    built["rogue_dagger"] = (c, save_weapon("rogue_dagger", c, "dagger", scale=0.42, y_off=-2.5))

    return built


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview-dir", default=os.path.join("tools", "preview"))
    args = parser.parse_args()
    os.makedirs(args.preview_dir, exist_ok=True)

    all_icons = {}
    for hero in PALETTES:
        generate_armor_textures(hero)
        all_icons[hero] = generate_armor_icons(hero)
    weapons = build_weapons()

    # Save crisp 28-icon armor sheet
    heroes = list(PALETTES.keys())
    cell = 112
    sheet1 = Image.new("RGBA", (cell * 4 + 145, cell * len(heroes) + 44), (16, 18, 26, 255))
    d1 = ImageDraw.Draw(sheet1)
    d1.text((16, 12), "SEVNWORLD 4x HD LEGENDARY ARMOR ICONS (7 HEROES x 4 PIECES)", fill=(240, 224, 186, 255))
    for r, h in enumerate(heroes):
        y = 38 + r * cell
        d1.text((16, y + 42), h.upper(), fill=PALETTES[h]["trim"])
        for c_idx, piece in enumerate(("helmet", "chestplate", "leggings", "boots")):
            ic = all_icons[h][piece].resize((96, 96), Image.Resampling.NEAREST)
            sheet1.alpha_composite(ic, (135 + c_idx * cell, y + 6))
    sheet1.save(os.path.join(args.preview_dir, "armor_icons_preview.png"))

    print(f"Generated 14 4x-HD armor textures (512x256 & 256x128), 28 shaded armor icons, and {len(weapons)} HD 3D weapons:")
    for wid, (_, mod) in weapons.items():
        print(f"  - {wid}: {len(mod['elements'])} sculpted 3D cubes")


if __name__ == "__main__":
    main()
