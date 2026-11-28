"""Renders true-3D shaded showcase previews of:
  1. All 7 Heroes wearing their actual 3D sculpted armor (HeroArmorModels geometry + real _layer_1/_layer_2 textures) — Front 3/4 & Back 3/4.
  2. Movement & Ability Animation Poses sampled directly from assets/sevnworld_heroes/player_animations/*.json.

Outputs PNGs to the requested --out-dir.
"""
import argparse
import json
import math
import os
import numpy as np
from PIL import Image, ImageDraw

RES = os.path.join("src", "main", "resources", "assets", "sevnworld_heroes")
TEX_ARMOR = os.path.join(RES, "textures", "models", "armor")
ANIM_DIR = os.path.join(RES, "player_animations")

HEROES = ["berserker", "druid", "knight", "mage", "paladin", "ranger", "rogue"]

# Skin base color for silhouette mannequin inside armor
SKIN = (222, 185, 152, 255)
HAIR = (48, 38, 36, 255)
EYE = (32, 36, 48, 255)


def shade(c, f):
    return (max(0, min(255, int(c[0] * f))), max(0, min(255, int(c[1] * f))), max(0, min(255, int(c[2] * f))), c[3])


def rot_x(v, a):
    c, s = math.cos(a), math.sin(a)
    return (v[0], v[1] * c - v[2] * s, v[1] * s + v[2] * c)


def rot_y(v, a):
    c, s = math.cos(a), math.sin(a)
    return (v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c)


def rot_z(v, a):
    c, s = math.cos(a), math.sin(a)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2])


def apply_pose(v, pivot, rx=0.0, ry=0.0, rz=0.0, tx=0.0, ty=0.0, tz=0.0):
    # Minecraft PartPose: rotate around local origin (X, then Y, then Z), then add pivot + offset
    p = rot_x(v, rx)
    p = rot_y(p, ry)
    p = rot_z(p, rz)
    return (p[0] + pivot[0] + tx, p[1] + pivot[1] + ty, p[2] + pivot[2] + tz)


def sample_box_color(tex: Image.Image, u: int, v: int, bw: int, bh: int, bd: int, face: str):
    if tex is None:
        return SKIN
    tw, th = tex.size
    px = tex.load()
    bw, bh, bd = max(1, int(round(bw))), max(1, int(round(bh))), max(1, int(round(bd)))
    rects = {
        "up":    (u + bd, v, bw, bd),
        "down":  (u + bd + bw, v, bw, bd),
        "west":  (u, v + bd, bd, bh),
        "north": (u + bd, v + bd, bw, bh),       # Minecraft front is -Z (north)
        "east":  (u + bd + bw, v + bd, bd, bh),
        "south": (u + bd + bw + bd, v + bd, bw, bh),
    }
    rx, ry, rw, rh = rects[face]
    r_sum = g_sum = b_sum = cnt = 0
    for yy in range(ry, min(th, ry + rh)):
        for xx in range(rx, min(tw, rx + rw)):
            if 0 <= xx < tw and 0 <= yy < th:
                c = px[xx, yy]
                if c[3] > 60:
                    r_sum += c[0]; g_sum += c[1]; b_sum += c[2]; cnt += 1
    if cnt == 0:
        return None
    return (r_sum // cnt, g_sum // cnt, b_sum // cnt, 255)


def make_cube_faces(box, tex, uv, part_transform, solid_col=None):
    """box = (x0, y0, z0, w, h, d, inflate) in Minecraft Y-down model coordinates."""
    x0, y0, z0, w, h, d, inf = box
    x0 -= inf; y0 -= inf; z0 -= inf
    x1 = x0 + w + 2 * inf
    y1 = y0 + h + 2 * inf
    z1 = z0 + d + 2 * inf
    # 8 corners in Y-down Minecraft space; flip Y to Y-up for rendering
    raw_faces = {
        "north": [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)],
        "south": [(x1, y0, z1), (x0, y0, z1), (x0, y1, z1), (x1, y1, z1)],
        "west":  [(x0, y0, z1), (x0, y0, z0), (x0, y1, z0), (x0, y1, z1)],
        "east":  [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)],
        "up":    [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)],
        "down":  [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
    }
    out = []
    for fname, pts in raw_faces.items():
        if solid_col is not None:
            col = solid_col
        else:
            col = sample_box_color(tex, uv[0], uv[1], w, h, d, fname)
            if col is None:
                continue
        tpts = [part_transform(p) for p in pts]
        # Convert Minecraft Y-down (0 at neck, +24 at feet) to Y-up centered around torso (+12)
        tpts_up = [(p[0], 12.0 - p[1], -p[2]) for p in tpts]
        out.append((fname, tpts_up, col))
    return out


def hero_ornament_boxes(hero: str):
    """Exact mirror of HeroArmorModels.java 3D ornaments."""
    head_ex, body_ex, rarm_ex, larm_ex = [], [], [], []
    # (box, uv, child_pose=(ox,oy,oz,rx,ry,rz))
    if hero == "berserker":
        head_ex += [
            ((-4.6, -9.2, -5.0, 9.2, 2.0, 10.0, 0.15), (64, 0), None),
            ((-1.5, -10.8, -4.5, 3.0, 2.0, 9.0, 0.1), (64, 14), None),
            ((-3.5, -1.5, -1.5, 4.0, 3.0, 3.0, 0.0), (96, 0), (-4.6, -7.2, -0.5, 0.15, 0.25, 0.45)),
            ((-1.2, -4.5, -1.2, 2.4, 4.5, 2.4, 0.0), (96, 8), (-7.4, -8.5, -1.2, 0.35, 0.1, -0.35)),
            ((-0.5, -1.5, -1.5, 4.0, 3.0, 3.0, 0.0), (96, 0), (4.6, -7.2, -0.5, 0.15, -0.25, -0.45)),
            ((-1.2, -4.5, -1.2, 2.4, 4.5, 2.4, 0.0), (96, 8), (7.4, -8.5, -1.2, 0.35, -0.1, 0.35)),
        ]
        body_ex += [
            ((-6.0, -0.6, -3.6, 12.0, 4.0, 7.2, 0.25), (64, 28), None),
            ((-4.6, 9.0, -3.2, 9.2, 3.4, 6.4, 0.2), (64, 42), None),
        ]
        rarm_ex += [((-4.2, -3.2, -3.2, 5.4, 5.2, 6.4, 0.2), (102, 26), None), ((-5.2, -2.5, -0.8, 2.0, 1.6, 1.6, 0.0), (110, 40), None)]
        larm_ex += [((-1.2, -3.2, -3.2, 5.4, 5.2, 6.4, 0.2), (102, 26), None), ((3.2, -2.5, -0.8, 2.0, 1.6, 1.6, 0.0), (110, 40), None)]
    elif hero == "druid":
        head_ex += [
            ((-4.8, -9.0, -4.8, 9.6, 2.4, 9.6, 0.15), (64, 0), None),
            ((-0.8, -6.5, -0.8, 1.6, 6.5, 1.6, 0.0), (96, 0), (-3.6, -8.4, -0.5, 0.15, 0.0, -0.45)),
            ((-3.6, -4.5, -0.7, 3.0, 1.4, 1.4, 0.0), (96, 10), (-3.6, -8.4, -0.5, 0.15, 0.0, -0.45)),
            ((-2.0, -2.0, -2.0, 4.0, 3.2, 4.0, 0.0), (108, 0), (-6.2, -12.6, -1.0, 0.0, 0.0, 0.0)),
            ((-0.8, -6.5, -0.8, 1.6, 6.5, 1.6, 0.0), (96, 0), (3.6, -8.4, -0.5, 0.15, 0.0, 0.45)),
            ((0.6, -4.5, -0.7, 3.0, 1.4, 1.4, 0.0), (96, 10), (3.6, -8.4, -0.5, 0.15, 0.0, 0.45)),
            ((-2.0, -2.0, -2.0, 4.0, 3.2, 4.0, 0.0), (108, 0), (6.2, -12.6, -1.0, 0.0, 0.0, 0.0)),
        ]
        body_ex += [
            ((-5.6, -0.4, -3.4, 11.2, 4.2, 6.8, 0.2), (64, 28), None),
            ((-4.6, 8.8, -3.0, 9.2, 4.4, 6.0, 0.15), (64, 42), None),
        ]
        rarm_ex += [((-4.0, -3.0, -3.0, 5.0, 4.8, 6.0, 0.2), (102, 26), None), ((-4.4, -3.6, -1.6, 2.8, 2.2, 3.2, 0.0), (108, 12), None)]
        larm_ex += [((-1.0, -3.0, -3.0, 5.0, 4.8, 6.0, 0.2), (102, 26), None), ((1.6, -3.6, -1.6, 2.8, 2.2, 3.2, 0.0), (108, 12), None)]
    elif hero == "knight":
        head_ex += [
            ((-4.8, -6.2, -5.4, 9.6, 4.0, 2.0, 0.1), (64, 0), None),
            ((-1.4, -11.4, -3.8, 2.8, 3.0, 8.2, 0.15), (64, 10), None),
            ((-1.2, -10.0, 4.2, 2.4, 5.6, 2.4, 0.0), (92, 0), None),
        ]
        body_ex += [
            ((-4.8, -0.5, -3.3, 9.6, 3.0, 6.6, 0.2), (64, 28), None),
            ((-4.4, 0.5, 3.2, 8.8, 14.5, 1.2, 0.0), (64, 40), (0.0, 0.0, 0.0, 0.12, 0.0, 0.0)),
        ]
        rarm_ex += [((-4.4, -3.4, -3.2, 5.6, 5.4, 6.4, 0.25), (102, 26), (0.0, 0.0, 0.0, 0.0, 0.0, 0.1))]
        larm_ex += [((-1.2, -3.4, -3.2, 5.6, 5.4, 6.4, 0.25), (102, 26), (0.0, 0.0, 0.0, 0.0, 0.0, -0.1))]
    elif hero == "mage":
        head_ex += [
            ((-7.5, -8.6, -7.5, 15.0, 1.4, 15.0, 0.0), (64, 0), None),
            ((-4.2, -12.6, -4.2, 8.4, 4.4, 8.4, 0.0), (64, 18), (0.0, 0.0, 0.0, -0.08, 0.0, 0.04)),
            ((-2.2, -5.4, -2.2, 4.4, 5.6, 4.4, 0.0), (100, 18), (0.4, -12.2, 0.8, -0.35, 0.0, 0.16)),
        ]
        body_ex += [
            ((-5.2, -1.6, -3.2, 10.4, 3.6, 6.6, 0.2), (64, 34), None),
            ((-3.6, 9.2, -3.1, 7.2, 5.4, 6.2, 0.15), (64, 46), None),
        ]
        rarm_ex += [((-3.8, -2.8, -2.9, 4.8, 4.2, 5.8, 0.2), (102, 32), None), ((-3.6, 6.6, -2.8, 4.8, 3.2, 5.6, 0.15), (102, 44), None)]
        larm_ex += [((-1.0, -2.8, -2.9, 4.8, 4.2, 5.8, 0.2), (102, 32), None), ((-1.2, 6.6, -2.8, 4.8, 3.2, 5.6, 0.15), (102, 44), None)]
    elif hero == "paladin":
        head_ex += [
            ((-4.8, -10.8, -4.8, 9.6, 2.8, 9.6, 0.15), (64, 0), None),
            ((-1.2, -12.6, -5.0, 2.4, 2.4, 1.4, 0.0), (104, 0), None),
            ((-5.0, -12.0, -5.0, 1.8, 1.8, 1.8, 0.0), (104, 6), None),
            ((3.2, -12.0, -5.0, 1.8, 1.8, 1.8, 0.0), (104, 6), None),
        ]
        body_ex += [
            ((-5.2, -0.6, -3.5, 10.4, 3.4, 7.0, 0.25), (64, 28), None),
            ((-3.6, 9.0, -3.3, 7.2, 6.0, 6.6, 0.15), (64, 40), None),
        ]
        rarm_ex += [((-4.8, -3.8, -3.4, 6.0, 5.8, 6.8, 0.25), (100, 24), None), ((-5.8, -4.6, -2.0, 2.2, 2.6, 4.0, 0.0), (102, 40), None)]
        larm_ex += [((-1.2, -3.8, -3.4, 6.0, 5.8, 6.8, 0.25), (100, 24), None), ((3.6, -4.6, -2.0, 2.2, 2.6, 4.0, 0.0), (102, 40), None)]
    elif hero == "ranger":
        head_ex += [
            ((-5.0, -9.2, -5.4, 10.0, 3.0, 10.8, 0.15), (64, 0), None),
            ((-3.2, -8.2, 4.6, 6.4, 5.2, 2.4, 0.0), (64, 16), None),
        ]
        body_ex += [
            ((-5.6, -0.4, -3.4, 11.2, 3.6, 6.8, 0.2), (64, 28), None),
            ((-1.8, -1.0, 2.8, 3.6, 9.6, 2.8, 0.0), (102, 26), (1.6, 1.2, 0.2, 0.08, 0.0, 0.36)),
            ((-1.4, -3.6, 3.2, 1.0, 3.0, 1.0, 0.0), (106, 14), (1.6, 1.2, 0.2, 0.08, 0.0, 0.36)),
            ((0.2, -3.2, 3.4, 1.0, 2.8, 1.0, 0.0), (112, 14), (1.6, 1.2, 0.2, 0.08, 0.0, 0.36)),
            ((-0.6, -4.0, 4.0, 1.0, 3.2, 1.0, 0.0), (118, 14), (1.6, 1.2, 0.2, 0.08, 0.0, 0.36)),
        ]
        rarm_ex += [((-3.8, -2.8, -2.9, 4.8, 4.4, 5.8, 0.18), (102, 42), None)]
        larm_ex += [((-1.0, -2.8, -2.9, 4.8, 4.4, 5.8, 0.18), (102, 42), None)]
    elif hero == "rogue":
        head_ex += [
            ((-4.8, -9.2, -5.2, 9.6, 2.8, 10.4, 0.15), (64, 0), None),
            ((-2.6, -8.2, 4.4, 5.2, 4.6, 2.6, 0.0), (64, 15), None),
        ]
        body_ex += [
            ((-5.0, -0.8, -3.5, 10.0, 3.0, 7.0, 0.2), (64, 28), (0.0, 0.0, 0.0, 0.14, 0.0, 0.0)),
            ((-3.2, 1.8, 3.0, 2.4, 10.0, 1.0, 0.0), (64, 42), (0.0, 0.0, 0.0, 0.14, 0.0, 0.0)),
            ((0.8, 1.8, 3.0, 2.4, 8.5, 1.0, 0.0), (74, 42), (0.0, 0.0, 0.0, 0.14, 0.0, 0.0)),
        ]
        rarm_ex += [((-4.0, -2.8, -2.8, 4.8, 4.0, 5.6, 0.15), (102, 28), (0.0, 0.0, 0.0, 0.0, 0.0, 0.14))]
        larm_ex += [((-0.8, -2.6, -2.8, 4.6, 3.6, 5.6, 0.15), (102, 28), (0.0, 0.0, 0.0, 0.0, 0.0, -0.14))]
    return head_ex, body_ex, rarm_ex, larm_ex


def render_hero_character(hero: str, yaw_deg: float, pitch_deg: float, pose: dict | None = None, size=(220, 290)) -> Image.Image:
    outer = Image.open(os.path.join(TEX_ARMOR, f"{hero}_layer_1.png")).convert("RGBA")
    inner = Image.open(os.path.join(TEX_ARMOR, f"{hero}_layer_2.png")).convert("RGBA")
    pose = pose or {}

    def pget(name):
        d = pose.get(name, {})
        return (d.get("pitch", 0.0), d.get("yaw", 0.0), d.get("roll", 0.0), d.get("x", 0.0), d.get("y", 0.0), d.get("z", 0.0))

    t_rx, t_ry, t_rz, t_tx, t_ty, t_tz = pget("torso")

    def part_fn(pivot, part_name, child=None):
        rx, ry, rz, tx, ty, tz = pget(part_name)
        def fn(pt):
            if child:
                cx, cy, cz, crx, cry, crz = child
                pt = apply_pose(pt, (cx, cy, cz), crx, cry, crz)
            pt = apply_pose(pt, pivot, rx, ry, rz, tx, ty, tz)
            # Apply torso translation/lean subtly to upper body
            if part_name in ("head", "rightArm", "leftArm"):
                pt = apply_pose((pt[0], pt[1] - 12.0, pt[2]), (0.0, 12.0, 0.0), t_rx, t_ry, t_rz, t_tx, t_ty, t_tz)
            return pt
        return fn

    def torso_fn(child=None):
        def fn(pt):
            if child:
                cx, cy, cz, crx, cry, crz = child
                pt = apply_pose(pt, (cx, cy, cz), crx, cry, crz)
            # Rotate around waist (0, 12, 0)
            pt = apply_pose((pt[0], pt[1] - 12.0, pt[2]), (0.0, 12.0, 0.0), t_rx, t_ry, t_rz, t_tx, t_ty, t_tz)
            return pt
        return fn

    faces = []
    # Base player mannequin skin inside armor
    faces += make_cube_faces((-4, -8, -4, 8, 8, 8, 0.0), None, None, part_fn((0, 0, 0), "head"), SKIN)
    faces += make_cube_faces((-4, 0, -2, 8, 12, 4, 0.0), None, None, torso_fn(), (60, 64, 78, 255))
    faces += make_cube_faces((-3, -2, -2, 4, 12, 4, 0.0), None, None, part_fn((-5, 2, 0), "rightArm"), SKIN)
    faces += make_cube_faces((-1, -2, -2, 4, 12, 4, 0.0), None, None, part_fn((5, 2, 0), "leftArm"), SKIN)
    faces += make_cube_faces((-2, 0, -2, 4, 12, 4, 0.0), None, None, part_fn((-1.9, 12, 0), "rightLeg"), (50, 52, 62, 255))
    faces += make_cube_faces((-2, 0, -2, 4, 12, 4, 0.0), None, None, part_fn((1.9, 12, 0), "leftLeg"), (50, 52, 62, 255))

    # Inner leggings layer
    faces += make_cube_faces((-2, 0, -2, 4, 12, 4, 0.45), inner, (0, 16), part_fn((-1.9, 12, 0), "rightLeg"))
    faces += make_cube_faces((-2, 0, -2, 4, 12, 4, 0.45), inner, (0, 16), part_fn((1.9, 12, 0), "leftLeg"))

    # Outer armor base cubes
    faces += make_cube_faces((-4, -8, -4, 8, 8, 8, 0.85), outer, (0, 0), part_fn((0, 0, 0), "head"))
    faces += make_cube_faces((-4, 0, -2, 8, 12, 4, 0.85), outer, (16, 16), torso_fn())
    faces += make_cube_faces((-3, -2, -2, 4, 12, 4, 0.85), outer, (40, 16), part_fn((-5, 2, 0), "rightArm"))
    faces += make_cube_faces((-1, -2, -2, 4, 12, 4, 0.85), outer, (40, 16), part_fn((5, 2, 0), "leftArm"))
    # Boots base + cuffs
    faces += make_cube_faces((-2, 6, -2, 4, 6, 4, 0.9), outer, (0, 22), part_fn((-1.9, 12, 0), "rightLeg"))
    faces += make_cube_faces((-2, 6, -2, 4, 6, 4, 0.9), outer, (0, 22), part_fn((1.9, 12, 0), "leftLeg"))
    faces += make_cube_faces((-2.2, 6.2, -2.4, 4.4, 2.2, 4.8, 0.25), outer, (0, 34), part_fn((-1.9, 12, 0), "rightLeg"))
    faces += make_cube_faces((-2.2, 6.2, -2.4, 4.4, 2.2, 4.8, 0.25), outer, (0, 34), part_fn((1.9, 12, 0), "leftLeg"))
    faces += make_cube_faces((-2.0, 9.8, -3.4, 4.0, 2.2, 1.4, 0.2), outer, (20, 34), part_fn((-1.9, 12, 0), "rightLeg"))
    faces += make_cube_faces((-2.0, 9.8, -3.4, 4.0, 2.2, 1.4, 0.2), outer, (20, 34), part_fn((1.9, 12, 0), "leftLeg"))

    # Hero-specific 3D sculptural ornaments!
    head_ex, body_ex, rarm_ex, larm_ex = hero_ornament_boxes(hero)
    for box, uv, ch in head_ex:
        faces += make_cube_faces(box, outer, uv, part_fn((0, 0, 0), "head", ch))
    for box, uv, ch in body_ex:
        faces += make_cube_faces(box, outer, uv, torso_fn(ch))
    for box, uv, ch in rarm_ex:
        faces += make_cube_faces(box, outer, uv, part_fn((-5, 2, 0), "rightArm", ch))
    for box, uv, ch in larm_ex:
        faces += make_cube_faces(box, outer, uv, part_fn((5, 2, 0), "leftArm", ch))

    # Project and painter-sort
    W, H = size
    img = Image.new("RGBA", (W, H), (20, 22, 32, 255))
    draw = ImageDraw.Draw(img)
    yaw = math.radians(yaw_deg)
    pitch = math.radians(pitch_deg)
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    sc = H / 46.0

    def proj(p):
        x, y, z = p[0], p[1] - 2.0, p[2]
        rx = x * cy - z * sy
        rz = x * sy + z * cy
        ry = y * cp - rz * sp
        rz2 = y * sp + rz * cp
        return (W * 0.5 + rx * sc, H * 0.56 - ry * sc, rz2)

    face_shades = {"north": 1.05, "south": 0.90, "up": 1.18, "down": 0.65, "east": 0.88, "west": 0.80}
    draw_list = []
    for fname, pts, col in faces:
        p2 = [proj(p) for p in pts]
        depth = sum(p[2] for p in p2) * 0.25
        draw_list.append((depth, [(p[0], p[1]) for p in p2], shade(col, face_shades[fname])))
    draw_list.sort(key=lambda it: it[0])
    for _, poly, col in draw_list:
        draw.polygon(poly, fill=col)
    return img


def sample_anim_frame(anim_name: str, target_tick: int) -> dict:
    with open(os.path.join(ANIM_DIR, f"{anim_name}.json"), encoding="utf-8") as f:
        data = json.load(f)
    moves = data["emote"]["moves"]
    best = min(moves, key=lambda m: abs(m["tick"] - target_tick))
    return {k: v for k, v in best.items() if isinstance(v, dict)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    # 1. All 7 Heroes 3D Armor Showcase (Front 3/4 + Back 3/4)
    cw, ch = 170, 230
    sheet1 = Image.new("RGBA", (cw * 7 + 20, ch * 2 + 80), (14, 16, 24, 255))
    d1 = ImageDraw.Draw(sheet1)
    d1.text((16, 12), "SEVNWORLD 3D SCULPTED ARMOR SETS — TOP: FRONT 3/4 | BOTTOM: BACK 3/4 (CAPES, QUIVER, HORNS, HAT)", fill=(240, 224, 184, 255))
    for i, h in enumerate(HEROES):
        x = 10 + i * cw
        d1.text((x + 42, 36), h.upper(), fill=(230, 235, 250, 255))
        front = render_hero_character(h, 30, 12, size=(cw - 8, ch - 8))
        back = render_hero_character(h, 152, 12, size=(cw - 8, ch - 8))
        sheet1.paste(front, (x + 4, 54))
        sheet1.paste(back, (x + 4, 54 + ch + 8))
    p1 = os.path.join(args.out_dir, "heroes_3d_armor_preview.png")
    sheet1.save(p1)

    # 2. Movement & Ability Animation Pose Showcase (12 real frames from player_animations/*.json)
    poses = [
        ("knight", "move_idle", 10, "IDLE BREATHING\n(move_idle)"),
        ("knight", "move_walk", 5, "HEROIC WALK\n(move_walk)"),
        ("berserker", "move_sprint_heavy", 4, "HEAVY SPRINT\n(Berserker/Paladin)"),
        ("mage", "move_sprint_arcane", 6, "ARCANE GLIDE\n(Mage Hover Sprint)"),
        ("ranger", "move_sprint_agile", 3, "AGILE SPRINT\n(Ranger/Rogue)"),
        ("knight", "move_jump", 4, "JUMP LAUNCH\n(move_jump)"),
        ("berserker", "move_land", 2, "LANDING IMPACT\n(move_land)"),
        ("rogue", "move_crouch_idle", 8, "STEALTH CROUCH\n(move_crouch_idle)"),
        ("berserker", "ability_bloodrage", 5, "SKILL: BLOODRAGE\n(Berserker Roar)"),
        ("druid", "ability_entangle", 6, "SKILL: ENTANGLE\n(Druid Staff Slam)"),
        ("paladin", "ability_consecration", 7, "SKILL: CONSECRATION\n(Paladin Slam)"),
        ("mage", "ability_arcane_bolt", 4, "SKILL: ARCANE BOLT\n(Mage Spell Thrust)"),
    ]
    pw, ph = 200, 240
    cols, rows = 4, 3
    sheet2 = Image.new("RGBA", (pw * cols + 20, ph * rows + 54), (14, 16, 24, 255))
    d2 = ImageDraw.Draw(sheet2)
    d2.text((16, 12), "SEVNWORLD PLAYER ANIMATIONS — SAMPLED DIRECTLY FROM player_animations/*.json", fill=(240, 224, 184, 255))
    for idx, (hero, anim, tick, label) in enumerate(poses):
        r, c = divmod(idx, cols)
        x = 10 + c * pw
        y = 44 + r * ph
        pose = sample_anim_frame(anim, tick)
        ren = render_hero_character(hero, 48, 12, pose=pose, size=(pw - 10, ph - 38))
        sheet2.paste(ren, (x + 5, y))
        d2.text((x + 12, y + ph - 34), label, fill=(225, 232, 248, 255))
    p2 = os.path.join(args.out_dir, "animations_pose_preview.png")
    sheet2.save(p2)
    print("Rendered:\n ", p1, "\n ", p2)


if __name__ == "__main__":
    main()
