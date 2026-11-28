"""True Per-Pixel UV-Textured Z-Buffered 3D Software Renderer for SevnWorld Legendary Heroes.

Samples EVERY SINGLE PIXEL of the real 512x256 / 256x128 HD armor textures and 48x64 HD
weapon textures directly onto the exact 3D cube geometry of HeroArmorModels.java and the
JSON weapon models — giving an honest, studio-quality in-game preview!

Run from sevnworld-heroes-src:
    python -I tools/render_3d_showcase.py --out-dir <path>
"""
import argparse
import json
import math
import os
import numpy as np
from PIL import Image, ImageDraw

RES = os.path.join("src", "main", "resources", "assets", "sevnworld_heroes")
TEX_ARMOR = os.path.join(RES, "textures", "models", "armor")
TEX_ITEM = os.path.join(RES, "textures", "item")
MOD_ITEM = os.path.join(RES, "models", "item")
ANIM_DIR = os.path.join(RES, "player_animations")

HEROES = ["berserker", "druid", "knight", "mage", "paladin", "ranger", "rogue"]
WEAPON_MAP = {
    "berserker": "berserker_axe",
    "druid": "druid_staff",
    "knight": "knight_sword",
    "mage": "mage_staff",
    "paladin": "paladin_hammer",
    "ranger": "ranger_bow",
    "rogue": "rogue_dagger",
}


class ZBufferRenderer:
    """Fast NumPy vectorized Z-buffered affine UV-textured triangle rasterizer."""

    def __init__(self, width: int, height: int, bg=(16, 19, 28, 255)):
        self.w = width
        self.h = height
        self.color = np.zeros((height, width, 4), dtype=np.uint8)
        self.color[:, :] = bg
        self.zbuf = np.full((height, width), -1e9, dtype=np.float32)

    def draw_textured_tri(self, p0, p1, p2, uv0, uv1, uv2, tex_arr: np.ndarray, light: float):
        # Backface cull (2D signed area)
        x0, y0, z0 = p0
        x1, y1, z1 = p1
        x2, y2, z2 = p2
        area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
        if abs(area) < 1e-4:
            return
        minx = max(0, int(math.floor(min(x0, x1, x2))))
        maxx = min(self.w - 1, int(math.ceil(max(x0, x1, x2))))
        miny = max(0, int(math.floor(min(y0, y1, y2))))
        maxy = min(self.h - 1, int(math.ceil(max(y0, y1, y2))))
        if minx > maxx or miny > maxy:
            return

        xs = np.arange(minx, maxx + 1, dtype=np.float32) + 0.5
        ys = np.arange(miny, maxy + 1, dtype=np.float32) + 0.5
        gx, gy = np.meshgrid(xs, ys)

        inv_a = 1.0 / area
        w0 = ((x1 - gx) * (y2 - gy) - (y1 - gy) * (x2 - gx)) * inv_a
        w1 = ((x2 - gx) * (y0 - gy) - (y2 - gy) * (x0 - gx)) * inv_a
        w2 = 1.0 - w0 - w1

        inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not np.any(inside):
            return

        z = w0 * z0 + w1 * z1 + w2 * z2
        sub_z = self.zbuf[miny:maxy + 1, minx:maxx + 1]
        vis = inside & (z > sub_z)
        if not np.any(vis):
            return

        th, tw = tex_arr.shape[0], tex_arr.shape[1]
        u = w0[vis] * uv0[0] + w1[vis] * uv1[0] + w2[vis] * uv2[0]
        v = w0[vis] * uv0[1] + w1[vis] * uv1[1] + w2[vis] * uv2[1]
        tx = np.clip((u * tw).astype(np.int32), 0, tw - 1)
        ty = np.clip((v * th).astype(np.int32), 0, th - 1)
        samp = tex_arr[ty, tx]

        opaque = samp[:, 3] > 30
        if not np.any(opaque):
            return

        vy, vx = np.where(vis)
        vy = vy[opaque] + miny
        vx = vx[opaque] + minx
        z_ok = z[vis][opaque]
        rgb_lit = np.clip(samp[opaque, :3].astype(np.float32) * light, 0, 255).astype(np.uint8)

        self.zbuf[vy, vx] = z_ok
        self.color[vy, vx, :3] = rgb_lit
        self.color[vy, vx, 3] = 255

    def draw_quad(self, pts, uvs, tex_arr, light: float):
        self.draw_textured_tri(pts[0], pts[1], pts[2], uvs[0], uvs[1], uvs[2], tex_arr, light)
        self.draw_textured_tri(pts[0], pts[2], pts[3], uvs[0], uvs[2], uvs[3], tex_arr, light)

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.color, "RGBA")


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
    p = rot_x(v, rx)
    p = rot_y(p, ry)
    p = rot_z(p, rz)
    return (p[0] + pivot[0] + tx, p[1] + pivot[1] + ty, p[2] + pivot[2] + tz)


def make_solid_tex(rgba):
    arr = np.zeros((2, 2, 4), dtype=np.uint8)
    arr[:, :] = rgba
    return arr


MANNEQUIN_SKIN = make_solid_tex((218, 178, 144, 255))
MANNEQUIN_BODY = make_solid_tex((42, 45, 56, 255))


def emit_mc_box(ren: ZBufferRenderer, proj_fn, box, tex_arr, logical_size, uv, part_fn, mirror=False):
    x0, y0, z0, w, h, d, inf = box
    x0 -= inf; y0 -= inf; z0 -= inf
    x1, y1, z1 = x0 + w + 2 * inf, y0 + h + 2 * inf, z0 + d + 2 * inf
    u, v = uv
    tw, th = logical_size
    bw, bh, bd = w, h, d

    def r_uv(ux, uy, uw, uh):
        u0, v0, u1, v1 = ux / tw, uy / th, (ux + uw) / tw, (uy + uh) / th
        if mirror:
            u0, u1 = u1, u0
        return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]

    faces = [
        ("north", [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], r_uv(u + bd, v + bd, bw, bh), 1.06),
        ("south", [(x1, y0, z1), (x0, y0, z1), (x0, y1, z1), (x1, y1, z1)], r_uv(u + bd + bw + bd, v + bd, bw, bh), 0.90),
        ("west",  [(x0, y0, z1), (x0, y0, z0), (x0, y1, z0), (x0, y1, z1)], r_uv(u, v + bd, bd, bh), 0.80),
        ("east",  [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], r_uv(u + bd + bw, v + bd, bd, bh), 0.92),
        ("up",    [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)], r_uv(u + bd, v, bw, bd), 1.15),
        ("down",  [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], r_uv(u + bd + bw, v, bw, bd), 0.66),
    ]
    for _, pts, uvs, light in faces:
        tpts = []
        for p in pts:
            q = part_fn(p)
            tpts.append(proj_fn((q[0], 12.0 - q[1], -q[2])))
        ren.draw_quad(tpts, uvs, tex_arr, light)


def hero_ornaments(hero: str):
    """Exact mirror of the upgraded high-detail HeroArmorModels.java."""
    H, B, R, L = [], [], [], []
    if hero == "berserker":
        H += [
            ((-4.8,-9.2,-5.2,9.6,2.4,10.2,0.15),(64,0),None,False),
            ((-1.6,-11.0,-4.6,3.2,2.2,9.2,0.1),(64,14),None,False),
            ((-0.8,-6.8,-5.5,1.6,3.8,1.2,0.0),(88,14),None,False),
            ((-3.2,-1.4,-1.4,3.6,2.8,2.8,0.0),(96,0),(-4.6,-7.2,-0.4,0.12,0.25,0.32),False),
            ((-2.6,-2.6,-1.2,2.8,3.2,2.4,0.0),(96,7),(-7.1,-8.2,-1.1,0.28,0.18,-0.22),False),
            ((-0.9,-3.4,-0.9,1.8,3.6,1.8,0.0),(108,7),(-8.4,-10.5,-1.9,0.42,0.05,-0.52),False),
            ((-0.4,-1.4,-1.4,3.6,2.8,2.8,0.0),(96,0),(4.6,-7.2,-0.4,0.12,-0.25,-0.32),True),
            ((-0.2,-2.6,-1.2,2.8,3.2,2.4,0.0),(96,7),(7.1,-8.2,-1.1,0.28,-0.18,0.22),True),
            ((-0.9,-3.4,-0.9,1.8,3.6,1.8,0.0),(108,7),(8.4,-10.5,-1.9,0.42,-0.05,0.52),True),
        ]
        B += [
            ((-6.2,-1.0,-3.8,12.4,4.2,7.6,0.28),(64,26),None,False),
            ((-4.2,2.8,-3.3,8.4,5.2,1.2,0.15),(64,40),None,False),
            ((-4.8,8.6,-3.3,9.6,3.0,6.6,0.2),(64,48),None,False),
            ((-3.0,0.0,-0.6,6.0,5.4,1.2,0.0),(86,40),(0.0,11.2,-2.8,-0.12,0.0,0.0),False),
            ((-3.6,0.0,-0.6,7.2,6.2,1.2,0.0),(86,40),(0.0,11.2,2.8,0.16,0.0,0.0),False),
        ]
        R += [((-4.6,-3.6,-3.4,5.8,5.4,6.8,0.22),(102,24),(0,0,0,0,0,0.08),False),
              ((-4.9,-4.4,-2.6,4.2,1.8,5.2,0.12),(102,38),(0,0,0,0,0,0.08),False),
              ((-5.8,-3.0,-1.6,2.0,1.4,1.4,0.0),(114,48),(0,0,0,0,0,0.08),False),
              ((-5.6,-1.0,0.6,1.8,1.2,1.2,0.0),(114,48),(0,0,0,0,0,0.08),False)]
        L += [((-1.2,-3.6,-3.4,5.8,5.4,6.8,0.22),(102,24),(0,0,0,0,0,-0.08),True),
              ((0.7,-4.4,-2.6,4.2,1.8,5.2,0.12),(102,38),(0,0,0,0,0,-0.08),True),
              ((3.8,-3.0,-1.6,2.0,1.4,1.4,0.0),(114,48),(0,0,0,0,0,-0.08),True),
              ((3.8,-1.0,0.6,1.8,1.2,1.2,0.0),(114,48),(0,0,0,0,0,-0.08),True)]
    elif hero == "druid":
        H += [
            ((-5.0,-9.2,-5.0,10.0,2.8,10.0,0.16),(64,0),None,False),
            ((-4.6,-8.2,4.4,9.2,5.4,1.8,0.0),(64,14),None,False),
            ((-0.8,-5.6,-0.8,1.6,5.8,1.6,0.0),(96,0),(-3.6,-8.4,-0.4,0.14,0.08,-0.42),False),
            ((-3.6,-3.8,-0.7,3.0,1.3,1.3,0.0),(96,9),(-3.6,-8.4,-0.4,0.14,0.08,-0.42),False),
            ((-0.6,-4.4,-0.6,1.2,4.6,1.2,0.0),(96,0),(-5.8,-12.6,-1.1,-0.15,0.0,0.18),False),
            ((-2.2,-2.0,-2.2,4.4,3.4,4.4,0.0),(106,0),(-6.4,-14.8,-0.9,0,0,0),False),
            ((-1.4,-3.2,-1.4,2.8,2.0,2.8,0.0),(106,10),(-6.4,-14.8,-0.9,0,0,0),False),
            ((-0.8,-5.6,-0.8,1.6,5.8,1.6,0.0),(96,0),(3.6,-8.4,-0.4,0.14,-0.08,0.42),True),
            ((0.6,-3.8,-0.7,3.0,1.3,1.3,0.0),(96,9),(3.6,-8.4,-0.4,0.14,-0.08,0.42),True),
            ((-0.6,-4.4,-0.6,1.2,4.6,1.2,0.0),(96,0),(5.8,-12.6,-1.1,-0.15,0.0,-0.18),True),
            ((-2.2,-2.0,-2.2,4.4,3.4,4.4,0.0),(106,0),(6.4,-14.8,-0.9,0,0,0),True),
            ((-1.4,-3.2,-1.4,2.8,2.0,2.8,0.0),(106,10),(6.4,-14.8,-0.9,0,0,0),True),
        ]
        B += [
            ((-5.8,-0.6,-3.6,11.6,4.4,7.2,0.22),(64,26),None,False),
            ((-3.8,3.4,-3.2,7.6,5.2,1.2,0.12),(64,40),None,False),
            ((-4.8,9.0,-3.2,9.6,4.8,6.4,0.18),(64,48),None,False),
            ((-4.0,0.0,-0.6,8.0,6.8,1.2,0.0),(86,40),(0.0,11.0,2.9,0.16,0.0,0.0),False),
        ]
        R += [((-4.2,-3.2,-3.2,5.4,5.0,6.4,0.2),(102,24),None,False), ((-4.8,-4.4,-1.8,3.2,2.4,3.6,0.0),(106,10),None,False), ((-3.6,-3.8,1.0,2.4,2.0,2.4,0.0),(106,0),None,False)]
        L += [((-1.2,-3.2,-3.2,5.4,5.0,6.4,0.2),(102,24),None,True), ((1.6,-4.4,-1.8,3.2,2.4,3.6,0.0),(106,10),None,True), ((1.2,-3.8,1.0,2.4,2.0,2.4,0.0),(106,0),None,True)]
    elif hero == "knight":
        H += [
            ((-4.8,-6.4,-5.6,9.6,4.6,2.0,0.12),(64,0),None,False),
            ((-1.6,-11.4,-4.2,3.2,3.0,8.6,0.15),(64,10),None,False),
            ((-1.4,-12.6,-1.8,2.8,2.2,6.4,0.1),(90,0),None,False),
            ((-1.3,-1.0,0.0,2.6,6.4,2.6,0.0),(94,10),(0.0,-10.2,4.2,0.28,0,0),False),
        ]
        B += [
            ((-5.0,-0.8,-3.4,10.0,3.2,6.8,0.22),(64,26),None,False),
            ((-4.2,2.2,-3.5,8.4,6.4,1.4,0.15),(64,38),None,False),
            ((-4.6,9.2,-3.3,9.2,3.4,6.6,0.18),(86,38),None,False),
            ((-4.8,0.0,0.0,9.6,14.8,1.2,0.0),(64,48),(0.0,0.4,3.1,0.14,0,0),False),
            ((-4.2,0.0,-0.6,3.6,4.4,1.2,0.0),(90,48),(0.0,11.4,-2.8,-0.14,0,0),False),
            ((0.6,0.0,-0.6,3.6,4.4,1.2,0.0),(90,48),(0.0,11.4,-2.8,-0.14,0,0),True),
        ]
        R += [((-4.8,-3.6,-3.4,6.0,5.6,6.8,0.24),(102,22),(0,0,0,0,0,0.12),False), ((-5.4,-4.4,-3.0,5.0,2.2,6.0,0.18),(102,36),(0,0,0,0,0,0.12),False)]
        L += [((-1.2,-3.6,-3.4,6.0,5.6,6.8,0.24),(102,22),(0,0,0,0,0,-0.12),True), ((0.4,-4.4,-3.0,5.0,2.2,6.0,0.18),(102,36),(0,0,0,0,0,-0.12),True)]
    elif hero == "mage":
        H += [
            ((-7.8,-8.6,-7.8,15.6,1.4,15.6,0.0),(64,0),None,False),
            ((-4.6,-12.4,-4.6,9.2,4.0,9.2,0.0),(64,18),None,False),
            ((-3.0,-4.4,-3.0,6.0,4.6,6.0,0.0),(100,18),(0.2,-12.0,0.5,-0.22,0,0.10),False),
            ((-1.6,-4.2,-1.6,3.2,4.4,3.2,0.0),(108,0),(0.8,-15.8,1.8,-0.52,0,0.24),False),
        ]
        B += [
            ((-5.4,-2.4,-3.0,10.8,4.4,6.6,0.2),(64,34),None,False),
            ((-4.2,8.8,-3.2,8.4,5.8,6.4,0.16),(64,46),None,False),
            ((-4.2,0.0,0.0,8.4,8.2,1.2,0.0),(94,46),(0.0,10.4,2.8,0.18,0,0),False),
        ]
        R += [((-4.2,-3.0,-3.1,5.2,4.4,6.2,0.2),(102,30),None,False), ((-3.8,6.2,-3.0,5.2,3.6,6.0,0.18),(102,42),None,False)]
        L += [((-1.0,-3.0,-3.1,5.2,4.4,6.2,0.2),(102,30),None,True), ((-1.4,6.2,-3.0,5.2,3.6,6.0,0.18),(102,42),None,True)]
    elif hero == "paladin":
        H += [
            ((-5.0,-10.8,-5.0,10.0,3.0,10.0,0.16),(64,0),None,False),
            ((-1.3,-13.2,-5.2,2.6,2.8,1.6,0.0),(104,0),None,False),
            ((-5.1,-12.4,-5.1,2.0,2.2,2.0,0.0),(104,6),None,False),
            ((3.1,-12.4,-5.1,2.0,2.2,2.0,0.0),(104,6),None,True),
            ((-5.1,-12.0,3.1,2.0,1.8,2.0,0.0),(104,6),None,False),
            ((3.1,-12.0,3.1,2.0,1.8,2.0,0.0),(104,6),None,True),
            ((-5.3,-7.2,-4.8,1.4,4.6,3.6,0.0),(64,14),None,False),
            ((3.9,-7.2,-4.8,1.4,4.6,3.6,0.0),(64,14),None,True),
        ]
        B += [
            ((-5.4,-0.8,-3.6,10.8,3.6,7.2,0.24),(64,26),None,False),
            ((-4.4,2.6,-3.5,8.8,6.2,1.4,0.16),(64,38),None,False),
            ((-3.6,8.8,-3.4,7.2,6.4,6.8,0.16),(64,48),None,False),
            ((-3.6,0.0,0.0,7.2,8.0,1.2,0.0),(94,48),(0.0,10.2,3.0,0.14,0,0),False),
        ]
        R += [((-5.0,-3.8,-3.6,6.2,6.0,7.2,0.26),(100,22),(0,0,0,0,0,0.10),False), ((-6.2,-5.0,-2.8,3.6,2.8,5.6,0.15),(100,36),(0,0,0,0,0,0.10),False)]
        L += [((-1.2,-3.8,-3.6,6.2,6.0,7.2,0.26),(100,22),(0,0,0,0,0,-0.10),True), ((2.6,-5.0,-2.8,3.6,2.8,5.6,0.15),(100,36),(0,0,0,0,0,-0.10),True)]
    elif hero == "ranger":
        H += [
            ((-5.2,-9.4,-5.8,10.4,3.2,11.4,0.16),(64,0),None,False),
            ((-5.2,-7.0,-4.6,1.4,5.6,9.2,0.0),(64,16),None,False),
            ((3.8,-7.0,-4.6,1.4,5.6,9.2,0.0),(64,16),None,True),
            ((-3.6,-8.4,4.8,7.2,5.8,2.6,0.0),(88,16),None,False),
        ]
        B += [
            ((-5.8,-0.6,-3.6,11.6,3.8,7.2,0.22),(64,28),None,False),
            ((-4.6,9.0,-3.1,9.2,5.2,6.2,0.16),(64,42),None,False),
            ((-2.0,-1.2,2.6,4.0,10.2,3.0,0.0),(102,24),(1.8,1.0,0.2,0.08,0,0.38),False),
            ((-2.2,-1.8,2.4,4.4,1.6,3.4,0.0),(102,38),(1.8,1.0,0.2,0.08,0,0.38),False),
            ((-1.6,-4.8,3.0,0.9,3.6,0.9,0.0),(106,12),(1.8,1.0,0.2,0.08,0,0.38),False),
            ((-0.4,-5.4,3.4,0.9,4.0,0.9,0.0),(111,12),(1.8,1.0,0.2,0.08,0,0.38),False),
            ((0.8,-4.5,3.1,0.9,3.4,0.9,0.0),(116,12),(1.8,1.0,0.2,0.08,0,0.38),False),
            ((-1.0,-4.4,4.2,0.9,3.4,0.9,0.0),(121,12),(1.8,1.0,0.2,0.08,0,0.38),False),
            ((0.4,-5.0,4.3,0.9,3.8,0.9,0.0),(106,12),(1.8,1.0,0.2,0.08,0,0.38),False),
        ]
        R += [((-4.0,-3.0,-3.1,5.0,4.6,6.2,0.18),(102,44),None,False), ((-4.2,-3.5,-2.4,4.0,1.6,4.8,0.0),(64,28),None,False)]
        L += [((-1.0,-3.0,-3.1,5.0,4.6,6.2,0.18),(102,44),None,True), ((0.2,-3.5,-2.4,4.0,1.6,4.8,0.0),(64,28),None,True)]
    elif hero == "rogue":
        H += [
            ((-5.0,-9.4,-5.4,10.0,3.0,10.8,0.16),(64,0),None,False),
            ((-3.0,-8.4,4.6,6.0,5.2,2.8,0.0),(64,15),None,False),
            ((-4.6,-3.4,-5.1,9.2,3.2,2.0,0.0),(86,15),None,False),
        ]
        B += [
            ((-5.4,-1.2,-3.6,10.8,3.4,7.2,0.22),(64,28),None,False),
            ((-4.5,8.8,-3.2,9.0,3.0,6.4,0.18),(64,42),None,False),
            ((-3.6,0.0,0.0,2.6,12.2,1.0,0.0),(94,42),(0.0,1.6,3.1,0.18,0,0),False),
            ((1.0,0.0,0.0,2.6,10.4,1.0,0.0),(104,42),(0.0,1.6,3.1,0.18,0,0),False),
        ]
        R += [((-4.4,-3.0,-3.0,5.4,4.4,6.0,0.18),(102,24),(0,0,0,0,0,0.16),False), ((-5.2,-3.6,-1.8,2.6,1.8,3.6,0.0),(102,35),(0,0,0,0,0,0.16),False)]
        L += [((-1.0,-2.8,-3.0,5.0,4.0,6.0,0.16),(102,24),(0,0,0,0,0,-0.14),True)]
    return H, B, R, L


def render_hero_hd(hero: str, yaw_deg: float, pitch_deg: float, pose: dict | None = None, size=(240, 310)) -> Image.Image:
    outer_arr = np.array(Image.open(os.path.join(TEX_ARMOR, f"{hero}_layer_1.png")).convert("RGBA"))
    inner_arr = np.array(Image.open(os.path.join(TEX_ARMOR, f"{hero}_layer_2.png")).convert("RGBA"))
    pose = pose or {}

    def pget(name):
        d = pose.get(name, {})
        return (d.get("pitch", 0.0), d.get("yaw", 0.0), d.get("roll", 0.0), d.get("x", 0.0), d.get("y", 0.0), d.get("z", 0.0))

    t_rx, t_ry, t_rz, t_tx, t_ty, t_tz = pget("torso")

    def part_fn(pivot, name, child=None):
        rx, ry, rz, tx, ty, tz = pget(name)
        def fn(pt):
            if child:
                cx, cy, cz, crx, cry, crz = child
                pt = apply_pose(pt, (cx, cy, cz), crx, cry, crz)
            pt = apply_pose(pt, pivot, rx, ry, rz, tx, ty, tz)
            if name in ("head", "rightArm", "leftArm"):
                pt = apply_pose((pt[0], pt[1] - 12.0, pt[2]), (0.0, 12.0, 0.0), t_rx, t_ry, t_rz, t_tx, t_ty, t_tz)
            return pt
        return fn

    def torso_fn(child=None):
        def fn(pt):
            if child:
                cx, cy, cz, crx, cry, crz = child
                pt = apply_pose(pt, (cx, cy, cz), crx, cry, crz)
            return apply_pose((pt[0], pt[1] - 12.0, pt[2]), (0.0, 12.0, 0.0), t_rx, t_ry, t_rz, t_tx, t_ty, t_tz)
        return fn

    W, H = size
    ren = ZBufferRenderer(W, H, bg=(18, 21, 32, 255))
    yaw, pitch = math.radians(yaw_deg), math.radians(pitch_deg)
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    sc = H / 48.0

    def proj(p):
        x, y, z = p[0], p[1] - 1.8, p[2]
        rx = x * cy - z * sy
        rz = x * sy + z * cy
        ry = y * cp - rz * sp
        rz2 = y * sp + rz * cp
        return (W * 0.5 + rx * sc, H * 0.56 - ry * sc, rz2)

    # Mannequin base
    emit_mc_box(ren, proj, (-4,-8,-4,8,8,8,0.0), MANNEQUIN_SKIN, (2,2), (0,0), part_fn((0,0,0),"head"))
    emit_mc_box(ren, proj, (-4,0,-2,8,12,4,0.0), MANNEQUIN_BODY, (2,2), (0,0), torso_fn())
    emit_mc_box(ren, proj, (-3,-2,-2,4,12,4,0.0), MANNEQUIN_SKIN, (2,2), (0,0), part_fn((-5,2,0),"rightArm"))
    emit_mc_box(ren, proj, (-1,-2,-2,4,12,4,0.0), MANNEQUIN_SKIN, (2,2), (0,0), part_fn((5,2,0),"leftArm"))
    emit_mc_box(ren, proj, (-2,0,-2,4,12,4,0.0), MANNEQUIN_BODY, (2,2), (0,0), part_fn((-1.9,12,0),"rightLeg"))
    emit_mc_box(ren, proj, (-2,0,-2,4,12,4,0.0), MANNEQUIN_BODY, (2,2), (0,0), part_fn((1.9,12,0),"leftLeg"))

    # Inner Leggings (64x32 logical -> 256x128 HD)
    emit_mc_box(ren, proj, (-2,0,-2,4,12,4,0.45), inner_arr, (64,32), (0,16), part_fn((-1.9,12,0),"rightLeg"))
    emit_mc_box(ren, proj, (-2,0,-2,4,12,4,0.45), inner_arr, (64,32), (0,16), part_fn((1.9,12,0),"leftLeg"), True)

    # Outer Base Armor (128x64 logical -> 512x256 HD)
    emit_mc_box(ren, proj, (-4,-8,-4,8,8,8,0.85), outer_arr, (128,64), (0,0), part_fn((0,0,0),"head"))
    emit_mc_box(ren, proj, (-4,0,-2,8,12,4,0.85), outer_arr, (128,64), (16,16), torso_fn())
    emit_mc_box(ren, proj, (-3,-2,-2,4,12,4,0.85), outer_arr, (128,64), (40,16), part_fn((-5,2,0),"rightArm"))
    emit_mc_box(ren, proj, (-1,-2,-2,4,12,4,0.85), outer_arr, (128,64), (40,16), part_fn((5,2,0),"leftArm"), True)
    # Gauntlets
    emit_mc_box(ren, proj, (-3.5,5.2,-2.5,5.0,3.6,5.0,0.18), outer_arr, (128,64), (34,34), part_fn((-5,2,0),"rightArm"))
    emit_mc_box(ren, proj, (-3.9,5.6,-1.6,1.0,3.2,3.2,0.1), outer_arr, (128,64), (54,34), part_fn((-5,2,0),"rightArm"))
    emit_mc_box(ren, proj, (-1.5,5.2,-2.5,5.0,3.6,5.0,0.18), outer_arr, (128,64), (34,34), part_fn((5,2,0),"leftArm"), True)
    emit_mc_box(ren, proj, (2.9,5.6,-1.6,1.0,3.2,3.2,0.1), outer_arr, (128,64), (54,34), part_fn((5,2,0),"leftArm"), True)
    # Sculpted 4-piece Boots
    for side, piv, mir in (("r", (-1.9,12,0), False), ("l", (1.9,12,0), True)):
        fn = part_fn(piv, "rightLeg" if not mir else "leftLeg")
        emit_mc_box(ren, proj, (-2,0,-2,4,12,4,0.85), outer_arr, (128,64), (0,16), fn, mir)
        emit_mc_box(ren, proj, (-2.5,5.6,-2.6,5.0,2.4,5.2,0.22), outer_arr, (128,64), (0,34), fn, mir)
        emit_mc_box(ren, proj, (-2.1,7.6,-3.1,4.2,2.6,1.2,0.12), outer_arr, (128,64), (0,44), fn, mir)
        emit_mc_box(ren, proj, (-2.3,9.8,-3.7,4.6,2.2,1.8,0.18), outer_arr, (128,64), (16,44), fn, mir)
        emit_mc_box(ren, proj, (-1.4,10.0,2.2,2.8,1.8,1.0,0.0), outer_arr, (128,64), (20,34), fn, mir)

    # Hero-Specific 3D Ornaments
    H_o, B_o, R_o, L_o = hero_ornaments(hero)
    for box, uv, ch, mir in H_o:
        emit_mc_box(ren, proj, box, outer_arr, (128,64), uv, part_fn((0,0,0),"head",ch), mir)
    for box, uv, ch, mir in B_o:
        emit_mc_box(ren, proj, box, outer_arr, (128,64), uv, torso_fn(ch), mir)
    for box, uv, ch, mir in R_o:
        emit_mc_box(ren, proj, box, outer_arr, (128,64), uv, part_fn((-5,2,0),"rightArm",ch), mir)
    for box, uv, ch, mir in L_o:
        emit_mc_box(ren, proj, box, outer_arr, (128,64), uv, part_fn((5,2,0),"leftArm",ch), mir)

    return ren.to_image()


def render_weapon_hd(wid: str, yaw_deg: float, pitch_deg: float, size: int = 210) -> Image.Image:
    model = json.load(open(os.path.join(MOD_ITEM, f"{wid}.json"), encoding="utf-8"))
    tex_arr = np.array(Image.open(os.path.join(TEX_ITEM, f"{wid}.png")).convert("RGBA"))
    xs, ys, zs = [], [], []
    for el in model["elements"]:
        xs += [el["from"][0], el["to"][0]]
        ys += [el["from"][1], el["to"][1]]
        zs += [el["from"][2], el["to"][2]]
    cx, cy0, cz = (min(xs)+max(xs))*0.5, (min(ys)+max(ys))*0.5, (min(zs)+max(zs))*0.5
    span = max(max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs), 1.0)
    sc = (size * 0.80) / span
    yaw, pitch = math.radians(yaw_deg), math.radians(pitch_deg)
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)

    def proj(p):
        x, y, z = p[0]-cx, p[1]-cy0, p[2]-cz
        rx = x*cy - z*sy; rz = x*sy + z*cy
        ry = y*cp - rz*sp; rz2 = y*sp + rz*cp
        return (size*0.5 + rx*sc, size*0.5 - ry*sc, rz2)

    ren = ZBufferRenderer(size, size, bg=(18, 21, 32, 255))
    shades = {"south": 1.04, "north": 0.92, "up": 1.15, "down": 0.66, "east": 0.88, "west": 0.80}
    for el in model["elements"]:
        x0, y0, z0 = el["from"]
        x1, y1, z1 = el["to"]
        verts = {
            "south": [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)],
            "north": [(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)],
            "east":  [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)],
            "west":  [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)],
            "up":    [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
            "down":  [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)],
        }
        for fname, pts in verts.items():
            finfo = el["faces"].get(fname)
            if not finfo:
                continue
            u0, v0, u1, v1 = [v / 16.0 for v in finfo["uv"]]
            uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            ren.draw_quad([proj(p) for p in pts], uvs, tex_arr, shades[fname])
    return ren.to_image()


def sample_anim(name: str, tick: int) -> dict:
    d = json.load(open(os.path.join(ANIM_DIR, f"{name}.json"), encoding="utf-8"))
    best = min(d["emote"]["moves"], key=lambda m: abs(m["tick"] - tick))
    return {k: v for k, v in best.items() if isinstance(v, dict)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    # 1. All 7 Heroes HD UV-Textured 3D Armor (Front 3/4 + Back 3/4)
    cw, ch = 200, 270
    s1 = Image.new("RGBA", (cw * 7 + 20, ch * 2 + 78), (12, 14, 22, 255))
    d1 = ImageDraw.Draw(s1)
    d1.text((16, 12), "SEVNWORLD 4x HD SCULPTED 3D ARMOR SETS — TRUE UV-TEXTURED FRONT 3/4 & BACK 3/4", fill=(242, 226, 186, 255))
    for i, h in enumerate(HEROES):
        x = 10 + i * cw
        d1.text((x + 56, 36), h.upper(), fill=(235, 240, 255, 255))
        s1.paste(render_hero_hd(h, 28, 10, size=(cw - 8, ch - 8)), (x + 4, 54))
        s1.paste(render_hero_hd(h, 152, 10, size=(cw - 8, ch - 8)), (x + 4, 54 + ch + 8))
    p1 = os.path.join(args.out_dir, "heroes_3d_armor_preview.png")
    s1.save(p1)

    # 2. All 7 HD 3D Weapons (Front, 3/4 Iso, Edge-On Thickness)
    wcell = 200
    s2 = Image.new("RGBA", (wcell * 3 + 165, wcell * len(HEROES) + 46), (12, 14, 22, 255))
    d2 = ImageDraw.Draw(s2)
    d2.text((16, 12), "SEVNWORLD HD 3D SCULPTED WEAPONS (48x64) — FRONT | 3/4 ISO | EDGE-ON THICKNESS", fill=(242, 226, 186, 255))
    for r, h in enumerate(HEROES):
        wid = WEAPON_MAP[h]
        y = 40 + r * wcell
        m = json.load(open(os.path.join(MOD_ITEM, f"{wid}.json"), encoding="utf-8"))
        d2.text((14, y + 84), f"{wid}\n({len(m['elements'])} cubes)", fill=(228, 234, 248, 255))
        for ci, (yaw, pitch) in enumerate([(0, 0), (38, 16), (80, 10)]):
            s2.paste(render_weapon_hd(wid, yaw, pitch, size=wcell - 10), (160 + ci * wcell, y + 5))
    p2 = os.path.join(args.out_dir, "weapons_3d_preview.png")
    s2.save(p2)

    # 3. 12 Key Movement & Ability Poses on HD UV-Textured 3D Armor!
    poses = [
        ("knight", "move_idle", 12, "IDLE BREATHING"),
        ("knight", "move_walk", 5, "HEROIC WALK"),
        ("berserker", "move_sprint_heavy", 4, "HEAVY SPRINT (Berserker)"),
        ("mage", "move_sprint_arcane", 6, "ARCANE GLIDE (Mage)"),
        ("ranger", "move_sprint_agile", 3, "AGILE SPRINT (Ranger)"),
        ("knight", "move_jump", 5, "JUMP LAUNCH"),
        ("berserker", "move_land", 3, "LANDING IMPACT"),
        ("rogue", "move_crouch_idle", 8, "STEALTH CROUCH (Rogue)"),
        ("berserker", "ability_bloodrage", 7, "SKILL: BLOODRAGE"),
        ("druid", "ability_entangle", 9, "SKILL: ENTANGLE"),
        ("paladin", "ability_consecration", 10, "SKILL: CONSECRATION"),
        ("mage", "ability_arcane_bolt", 6, "SKILL: ARCANE BOLT"),
    ]
    pw, ph = 210, 260
    s3 = Image.new("RGBA", (pw * 4 + 20, ph * 3 + 52), (12, 14, 22, 255))
    d3 = ImageDraw.Draw(s3)
    d3.text((16, 12), "SEVNWORLD 20-FPS ANIMATIONS — HD UV-TEXTURED 3D POSE SHOWCASE", fill=(242, 226, 186, 255))
    for idx, (hero, anim, tick, label) in enumerate(poses):
        r, c_i = divmod(idx, 4)
        x, y = 10 + c_i * pw, 44 + r * ph
        s3.paste(render_hero_hd(hero, 44, 10, pose=sample_anim(anim, tick), size=(pw - 10, ph - 32)), (x + 5, y))
        d3.text((x + 12, y + ph - 26), label, fill=(230, 236, 252, 255))
    p3 = os.path.join(args.out_dir, "animations_pose_preview.png")
    s3.save(p3)
    print("Rendered HD UV-Textured previews:\n ", p1, "\n ", p2, "\n ", p3)


if __name__ == "__main__":
    main()
