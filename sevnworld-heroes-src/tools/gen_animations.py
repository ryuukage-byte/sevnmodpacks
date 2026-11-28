"""Generates 26 ultra-smooth 20-FPS densely baked PlayerAnimationLib JSONs for sevnworld_heroes.

Every single tick (20 FPS) is sampled analytically using smooth periodic harmonics and cubic
ease-in-out envelopes with anticipation, weight transfer, torso counter-twist, and weapon
wrist pitch (rightItem) — eliminating linear/robotic keyframe snapping completely.

Run from sevnworld-heroes-src:
    python -I tools/gen_animations.py
"""
import json
import math
import os

OUT_DIR = os.path.join("src", "main", "resources", "assets", "sevnworld_heroes", "player_animations")
os.makedirs(OUT_DIR, exist_ok=True)


def rad(deg: float) -> float:
    return round(math.radians(deg), 4)


def ease_in_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ease_out_back(t: float) -> float:
    t = max(0.0, min(1.0, t))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def build_anim(name: str, desc: str, is_loop: bool, end_tick: int, frames: list[tuple[int, dict]]) -> dict:
    moves = []
    for tick, parts in frames:
        entry = {"tick": tick, "easing": "LINEAR", "turn": 0}
        for part, chans in parts.items():
            clean = {}
            for k, v in chans.items():
                clean[k] = rad(v) if k in ("pitch", "yaw", "roll") else round(float(v), 4)
            entry[part] = clean
        moves.append(entry)
    return {
        "name": name,
        "author": "SevnWorld",
        "description": desc,
        "emote": {
            "isLoop": "true" if is_loop else "false",
            "returnTick": 0,
            "beginTick": 0,
            "endTick": end_tick,
            "stopTick": end_tick if is_loop else end_tick + 1,
            "degrees": False,
            "moves": moves,
        },
    }


def bake_loop(name: str, desc: str, period: int, fn) -> dict:
    """Bakes EVERY single tick 0..period for seamless C-infinity looping."""
    frames = [(t, fn(2.0 * math.pi * (t / period))) for t in range(0, period + 1)]
    return build_anim(name, desc, True, period, frames)


def bake_oneshot(name: str, desc: str, duration: int, fn) -> dict:
    """Bakes EVERY single tick 0..duration for crisp anticipation + impact + follow-through."""
    frames = [(t, fn(t / max(1, duration))) for t in range(0, duration + 1)]
    return build_anim(name, desc, False, duration, frames)


def save(name: str, obj: dict):
    with open(os.path.join(OUT_DIR, f"{name}.json"), "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)


# =============================================================================
# 1. DENSE 20-FPS BIOMECHANICAL MOVEMENT ANIMATIONS (12)
# =============================================================================

def gen_movements():
    # Heroic breathing idle with organic double-harmonic micro-sway
    save("move_idle", bake_loop(
        "move_idle", "Organic heroic breathing idle (20 FPS)", 48,
        lambda p: {
            "torso": {
                "pitch": 2.2 + 1.6 * math.sin(p),
                "yaw": 1.6 * math.sin(p * 0.5),
                "roll": 0.9 * math.cos(p),
                "y": 0.22 * math.sin(p - 0.3),
            },
            "head": {"pitch": -1.2 - 0.9 * math.sin(p - 0.5), "yaw": -1.4 * math.sin(p * 0.5), "roll": 1.1 * math.sin(p)},
            "rightArm": {"pitch": -5.0 + 2.8 * math.sin(p - 0.45), "yaw": -4.0, "roll": 6.5 + 2.0 * math.sin(p)},
            "leftArm": {"pitch": -5.0 + 2.8 * math.sin(p - 0.45), "yaw": 4.0, "roll": -6.5 - 2.0 * math.sin(p)},
            "rightLeg": {"pitch": -2.0, "yaw": 5.5, "roll": 2.2},
            "leftLeg": {"pitch": 2.5, "yaw": -5.5, "roll": -2.2},
        },
    ))

    # Fluid heroic walk — realistic hip drop, shoulder counter-twist, knee/stride follow-through
    save("move_walk", bake_loop(
        "move_walk", "Fluid heroic walk cycle (20 FPS)", 20,
        lambda p: {
            "torso": {
                "pitch": 6.8 + 1.8 * math.cos(2 * p),
                "yaw": 8.2 * math.sin(p),
                "roll": 2.4 * math.sin(p),
                "y": -0.52 * abs(math.sin(p)) + 0.18,
            },
            "head": {"pitch": -4.0 - 0.9 * math.cos(2 * p), "yaw": -5.2 * math.sin(p), "roll": -1.2 * math.sin(p)},
            "rightArm": {"pitch": -32.0 * math.sin(p - 0.15) - 5.0, "yaw": -5.0 * math.cos(p), "roll": 7.0 + 1.5 * math.sin(p)},
            "leftArm": {"pitch": 32.0 * math.sin(p - 0.15) - 5.0, "yaw": 5.0 * math.cos(p), "roll": -7.0 - 1.5 * math.sin(p)},
            "rightLeg": {"pitch": 36.0 * math.sin(p) + 4.0 * math.sin(2 * p), "roll": 1.4},
            "leftLeg": {"pitch": -36.0 * math.sin(p) - 4.0 * math.sin(2 * p), "roll": -1.4},
        },
    ))

    # Dynamic athletic sprint (Knight / Druid / Default)
    save("move_sprint", bake_loop(
        "move_sprint", "Dynamic athletic sprint (20 FPS)", 14,
        lambda p: {
            "torso": {
                "pitch": 20.0 + 3.4 * math.cos(2 * p),
                "yaw": 14.0 * math.sin(p),
                "roll": 3.8 * math.sin(p),
                "y": -1.05 * abs(math.sin(p)) + 0.55,
            },
            "head": {"pitch": -13.0 - 1.5 * math.cos(2 * p), "yaw": -8.5 * math.sin(p)},
            "rightArm": {"pitch": -60.0 * math.sin(p - 0.12) - 18.0, "yaw": -10.0, "roll": 11.5},
            "leftArm": {"pitch": 60.0 * math.sin(p - 0.12) - 18.0, "yaw": 10.0, "roll": -11.5},
            "rightLeg": {"pitch": 62.0 * math.sin(p) + 6.0 * math.sin(2 * p) + 4.0},
            "leftLeg": {"pitch": -62.0 * math.sin(p) - 6.0 * math.sin(2 * p) + 4.0},
        },
    ))

    # Heavy warrior sprint (Berserker / Paladin) — predatory weight & wide shoulders
    save("move_sprint_heavy", bake_loop(
        "move_sprint_heavy", "Heavy warrior charge sprint (20 FPS)", 16,
        lambda p: {
            "torso": {
                "pitch": 26.0 + 4.2 * math.cos(2 * p),
                "yaw": 17.0 * math.sin(p),
                "roll": 5.6 * math.sin(p),
                "y": -1.25 * abs(math.sin(p)) + 0.85,
            },
            "head": {"pitch": -17.0, "yaw": -11.0 * math.sin(p)},
            "rightArm": {"pitch": -48.0 * math.sin(p - 0.15) - 24.0, "yaw": -12.0, "roll": 18.5},
            "leftArm": {"pitch": 48.0 * math.sin(p - 0.15) - 24.0, "yaw": 12.0, "roll": -18.5},
            "rightLeg": {"pitch": 56.0 * math.sin(p) + 7.0, "roll": 4.2},
            "leftLeg": {"pitch": -56.0 * math.sin(p) + 7.0, "roll": -4.2},
        },
    ))

    # Agile low-profile scout sprint (Ranger / Rogue) — swept arms, razor lean
    save("move_sprint_agile", bake_loop(
        "move_sprint_agile", "Agile scout sprint (20 FPS)", 12,
        lambda p: {
            "torso": {
                "pitch": 31.0 + 2.5 * math.cos(2 * p),
                "yaw": 11.5 * math.sin(p),
                "roll": 3.0 * math.sin(p),
                "y": -0.85 * abs(math.sin(p)) + 1.05,
            },
            "head": {"pitch": -22.0, "yaw": -7.0 * math.sin(p)},
            "rightArm": {"pitch": 38.0 - 20.0 * math.sin(p), "yaw": 10.0, "roll": 16.0},
            "leftArm": {"pitch": 38.0 + 20.0 * math.sin(p), "yaw": -10.0, "roll": -16.0},
            "rightLeg": {"pitch": 68.0 * math.sin(p) + 6.0},
            "leftLeg": {"pitch": -68.0 * math.sin(p) + 6.0},
        },
    ))

    # Mage Arcane Glide — majestic levitating sprint with billowing robes & floating hands
    save("move_sprint_arcane", bake_loop(
        "move_sprint_arcane", "Mage arcane levitation glide (20 FPS)", 24,
        lambda p: {
            "torso": {
                "pitch": 16.0 + 2.4 * math.sin(p),
                "roll": 3.0 * math.sin(p * 0.5),
                "y": -1.75 + 0.55 * math.sin(p),
            },
            "head": {"pitch": -10.0 + 1.6 * math.sin(p - 0.3)},
            "rightArm": {"pitch": -22.0 + 5.0 * math.sin(p), "yaw": -8.0, "roll": 20.0 + 3.5 * math.cos(p)},
            "leftArm": {"pitch": -28.0 - 5.0 * math.sin(p), "yaw": 12.0, "roll": -22.0 - 3.5 * math.cos(p)},
            "rightLeg": {"pitch": 24.0 + 6.0 * math.sin(p), "roll": 3.5},
            "leftLeg": {"pitch": 34.0 - 6.0 * math.sin(p), "roll": -3.5},
        },
    ))

    # Crisp athletic jump with coil anticipation -> explosive upward drive -> apex poise
    def jump_fn(u):
        if u < 0.2:
            k = ease_in_out(u / 0.2)
            return {
                "torso": {"pitch": lerp(12, 18, k), "y": lerp(0.5, 1.4, k)},
                "head": {"pitch": lerp(-4, -8, k)},
                "rightArm": {"pitch": lerp(10, 26, k), "roll": lerp(12, 18, k)},
                "leftArm": {"pitch": lerp(10, 26, k), "roll": lerp(-12, -18, k)},
                "rightLeg": {"pitch": lerp(-10, -22, k)},
                "leftLeg": {"pitch": lerp(12, 22, k)},
            }
        k = ease_out_back(min(1.0, (u - 0.2) / 0.55))
        return {
            "torso": {"pitch": lerp(18, 6, k), "y": lerp(1.4, -0.8, k)},
            "head": {"pitch": lerp(-8, -4, k)},
            "rightArm": {"pitch": lerp(26, -44, k), "roll": lerp(18, 28, k)},
            "leftArm": {"pitch": lerp(26, -36, k), "roll": lerp(-18, -28, k)},
            "rightLeg": {"pitch": lerp(-22, -38, k)},
            "leftLeg": {"pitch": lerp(22, 26, k)},
        }
    save("move_jump", bake_oneshot("move_jump", "Athletic jump launch (20 FPS)", 12, jump_fn))

    # Dynamic airborne fall
    save("move_fall", bake_loop(
        "move_fall", "Airborne descent balance (20 FPS)", 16,
        lambda p: {
            "torso": {"pitch": 13.0 + 2.2 * math.sin(p), "roll": 2.0 * math.cos(p), "y": -0.25},
            "head": {"pitch": 9.0 + 1.5 * math.sin(p)},
            "rightArm": {"pitch": -42.0 + 6.0 * math.sin(p), "roll": 38.0 + 5.0 * math.cos(p)},
            "leftArm": {"pitch": -42.0 - 6.0 * math.sin(p), "roll": -38.0 - 5.0 * math.cos(p)},
            "rightLeg": {"pitch": -26.0 + 5.0 * math.sin(p), "roll": 6.0},
            "leftLeg": {"pitch": 20.0 - 5.0 * math.sin(p), "roll": -6.0},
        },
    ))

    # Mage floating descent
    save("move_fall_arcane", bake_loop(
        "move_fall_arcane", "Mage arcane hovering fall (20 FPS)", 20,
        lambda p: {
            "torso": {"pitch": 4.5 + 1.8 * math.sin(p), "y": -0.8 + 0.4 * math.sin(p)},
            "head": {"pitch": 4.0},
            "rightArm": {"pitch": -32.0 + 5.0 * math.sin(p), "roll": 30.0 + 3.0 * math.cos(p)},
            "leftArm": {"pitch": -32.0 - 5.0 * math.sin(p), "roll": -30.0 - 3.0 * math.cos(p)},
            "rightLeg": {"pitch": 12.0 + 5.0 * math.sin(p), "roll": 4.5},
            "leftLeg": {"pitch": 24.0 - 5.0 * math.sin(p), "roll": -4.5},
        },
    ))

    # Weighted ground landing impact (7 ticks with deep knee absorb & spring recovery)
    def land_fn(u):
        dip = math.sin(min(1.0, u / 0.35) * math.pi * 0.5) if u < 0.35 else (1.0 - ease_in_out((u - 0.35) / 0.65))
        return {
            "torso": {"pitch": 4.0 + 28.0 * dip, "y": 2.9 * dip},
            "head": {"pitch": -14.0 * dip},
            "rightArm": {"pitch": -6.0 + 24.0 * dip, "roll": 7.0 + 28.0 * dip},
            "leftArm": {"pitch": -6.0 + 24.0 * dip, "roll": -7.0 - 28.0 * dip},
            "rightLeg": {"pitch": -30.0 * dip, "roll": 7.0 * dip},
            "leftLeg": {"pitch": 24.0 * dip, "roll": -7.0 * dip},
        }
    save("move_land", bake_oneshot("move_land", "Weighted landing impact (20 FPS)", 8, land_fn))

    # Stealth crouch idle & walk
    save("move_crouch_idle", bake_loop(
        "move_crouch_idle", "Stealth combat crouch idle (20 FPS)", 32,
        lambda p: {
            "torso": {"pitch": 27.0 + 1.6 * math.sin(p), "y": 1.65 + 0.22 * math.sin(p)},
            "head": {"pitch": -17.0 - 0.8 * math.sin(p)},
            "rightArm": {"pitch": -28.0 + 2.5 * math.sin(p), "roll": 13.0},
            "leftArm": {"pitch": -24.0 - 2.5 * math.sin(p), "roll": -13.0},
            "rightLeg": {"pitch": -20.0, "roll": 5.0},
            "leftLeg": {"pitch": 18.0, "roll": -5.0},
        },
    ))

    save("move_crouch_walk", bake_loop(
        "move_crouch_walk", "Stealth combat crouch walk (20 FPS)", 20,
        lambda p: {
            "torso": {"pitch": 29.0 + 2.2 * math.cos(2 * p), "yaw": 9.5 * math.sin(p), "y": 1.85 - 0.42 * abs(math.sin(p))},
            "head": {"pitch": -19.0, "yaw": -6.0 * math.sin(p)},
            "rightArm": {"pitch": -24.0 - 16.0 * math.sin(p), "roll": 13.0},
            "leftArm": {"pitch": -24.0 + 16.0 * math.sin(p), "roll": -13.0},
            "rightLeg": {"pitch": 30.0 * math.sin(p) - 7.0, "roll": 3.5},
            "leftLeg": {"pitch": -30.0 * math.sin(p) - 7.0, "roll": -3.5},
        },
    ))


# =============================================================================
# 2. HERO WEAPON STANCES (7 — dense 20-FPS breathing weapon posture)
# =============================================================================

def gen_stances():
    save("stance_berserker", bake_loop(
        "stance_berserker", "Berserker Bloodreaver heavy carry", 32,
        lambda p: {
            "rightArm": {"pitch": -36.0 + 3.0 * math.sin(p), "yaw": -26.0, "roll": 16.0 + 1.5 * math.cos(p)},
            "leftArm": {"pitch": -44.0 + 2.5 * math.sin(p), "yaw": 36.0, "roll": -12.0},
            "rightItem": {"pitch": -14.0 + 2.0 * math.sin(p), "roll": 10.0},
        },
    ))
    save("stance_druid", bake_loop(
        "stance_druid", "Druid Rootwood Staff serene poise", 36,
        lambda p: {
            "rightArm": {"pitch": -42.0 + 2.4 * math.sin(p), "yaw": -8.0, "roll": 11.0},
            "leftArm": {"pitch": -24.0 - 3.0 * math.sin(p), "yaw": 18.0, "roll": -15.0},
            "rightItem": {"pitch": 28.0 - 2.0 * math.sin(p)},
        },
    ))
    save("stance_knight", bake_loop(
        "stance_knight", "Knight Oathblade noble guard", 32,
        lambda p: {
            "rightArm": {"pitch": -28.0 + 2.2 * math.sin(p), "yaw": -16.0, "roll": 13.0},
            "leftArm": {"pitch": -34.0 + 1.8 * math.sin(p), "yaw": 28.0, "roll": -9.0},
            "rightItem": {"pitch": -10.0 + 1.5 * math.sin(p)},
        },
    ))
    save("stance_mage", bake_loop(
        "stance_mage", "Mage Arcane Staff mystic channel", 32,
        lambda p: {
            "rightArm": {"pitch": -50.0 + 2.5 * math.sin(p), "yaw": -10.0, "roll": 13.0},
            "leftArm": {"pitch": -56.0 - 4.2 * math.sin(p), "yaw": 20.0, "roll": -24.0 + 3.0 * math.cos(p)},
            "rightItem": {"pitch": 36.0},
        },
    ))
    save("stance_paladin", bake_loop(
        "stance_paladin", "Paladin Dawnhammer shoulder rest", 34,
        lambda p: {
            "rightArm": {"pitch": -66.0 + 2.4 * math.sin(p), "yaw": -20.0, "roll": 22.0},
            "leftArm": {"pitch": -28.0 + 1.8 * math.sin(p), "yaw": 30.0, "roll": -10.0},
            "rightItem": {"pitch": -32.0, "roll": -12.0},
        },
    ))
    save("stance_ranger", bake_loop(
        "stance_ranger", "Ranger Windstring hunter ready", 30,
        lambda p: {
            "rightArm": {"pitch": -24.0 + 2.2 * math.sin(p), "yaw": -10.0, "roll": 15.0},
            "leftArm": {"pitch": -30.0 - 2.4 * math.sin(p), "yaw": 24.0, "roll": -13.0},
            "rightItem": {"pitch": -10.0, "roll": 15.0},
        },
    ))
    save("stance_rogue", bake_loop(
        "stance_rogue", "Rogue Shadowfang reverse grip", 28,
        lambda p: {
            "rightArm": {"pitch": 20.0 + 2.8 * math.sin(p), "yaw": 16.0, "roll": 20.0},
            "leftArm": {"pitch": -38.0 - 2.4 * math.sin(p), "yaw": 26.0, "roll": -16.0},
            "rightItem": {"pitch": -162.0},
        },
    ))


# =============================================================================
# 3. DRAMATIC 20-FPS ABILITY CAST ANIMATIONS (7)
# =============================================================================

def gen_abilities():
    # Bloodrage: crouch coil -> skyward primal roar -> settle
    def bloodrage(u):
        if u < 0.25:
            k = ease_in_out(u / 0.25)
            return {
                "torso": {"pitch": 22 * k, "y": 1.6 * k}, "head": {"pitch": 18 * k},
                "rightArm": {"pitch": -30 * k, "yaw": -38 * k, "roll": 20 * k},
                "leftArm": {"pitch": -30 * k, "yaw": 38 * k, "roll": -20 * k},
            }
        if u < 0.65:
            k = ease_out_back(min(1.0, (u - 0.25) / 0.30))
            return {
                "torso": {"pitch": lerp(22, -20, k), "y": lerp(1.6, -0.5, k)},
                "head": {"pitch": lerp(18, -32, k)},
                "rightArm": {"pitch": lerp(-30, -142, k), "yaw": lerp(-38, 16, k), "roll": lerp(20, 48, k)},
                "leftArm": {"pitch": lerp(-30, -122, k), "yaw": lerp(38, -16, k), "roll": lerp(-20, -48, k)},
                "rightLeg": {"pitch": -16 * k, "roll": 9 * k}, "leftLeg": {"pitch": 16 * k, "roll": -9 * k},
            }
        k = ease_in_out((u - 0.65) / 0.35)
        return {
            "torso": {"pitch": lerp(-20, 2, k), "y": lerp(-0.5, 0, k)}, "head": {"pitch": lerp(-32, 0, k)},
            "rightArm": {"pitch": lerp(-142, -24, k), "roll": lerp(48, 12, k)},
            "leftArm": {"pitch": lerp(-122, -24, k), "roll": lerp(-48, -12, k)},
            "rightLeg": {"pitch": lerp(-16, 0, k), "roll": lerp(9, 0, k)},
            "leftLeg": {"pitch": lerp(16, 0, k), "roll": lerp(-9, 0, k)},
        }
    save("ability_bloodrage", bake_oneshot("ability_bloodrage", "Berserker Bloodrage fury roar", 20, bloodrage))

    # Entangle: raise Rootwood Staff high -> forceful earth plant -> blooming release
    def entangle(u):
        if u < 0.30:
            k = ease_in_out(u / 0.30)
            return {
                "torso": {"pitch": -10 * k, "y": -0.5 * k},
                "rightArm": {"pitch": -140 * k, "yaw": -10 * k, "roll": 14 * k},
                "leftArm": {"pitch": -115 * k, "yaw": 28 * k, "roll": -10 * k},
                "rightItem": {"pitch": 42 * k},
            }
        if u < 0.72:
            k = ease_out_back(min(1.0, (u - 0.30) / 0.25))
            return {
                "torso": {"pitch": lerp(-10, 24, k), "y": lerp(-0.5, 1.9, k)},
                "head": {"pitch": 10 * k},
                "rightArm": {"pitch": lerp(-140, -46, k), "yaw": -18 * k, "roll": 8 * k},
                "leftArm": {"pitch": lerp(-115, -68, k), "yaw": lerp(28, -22, k), "roll": -36 * k},
                "rightItem": {"pitch": 38 * k},
                "rightLeg": {"pitch": -20 * k}, "leftLeg": {"pitch": 20 * k},
            }
        k = ease_in_out((u - 0.72) / 0.28)
        return {
            "torso": {"pitch": lerp(24, 2, k), "y": lerp(1.9, 0, k)}, "head": {"pitch": lerp(10, 0, k)},
            "rightArm": {"pitch": lerp(-46, -34, k), "roll": 10}, "leftArm": {"pitch": lerp(-68, -20, k), "roll": lerp(-36, -12, k)},
            "rightLeg": {"pitch": lerp(-20, 0, k)}, "leftLeg": {"pitch": lerp(20, 0, k)},
        }
    save("ability_entangle", bake_oneshot("ability_entangle", "Druid Entangle staff ground plant", 20, entangle))

    # Bulwark: tight oath-guard cross -> radiant burst outward
    def bulwark(u):
        if u < 0.32:
            k = ease_in_out(u / 0.32)
            return {
                "torso": {"pitch": 14 * k, "yaw": -18 * k, "y": 1.1 * k},
                "rightArm": {"pitch": -74 * k, "yaw": 38 * k, "roll": -24 * k},
                "leftArm": {"pitch": -80 * k, "yaw": -40 * k, "roll": 22 * k},
                "rightLeg": {"pitch": -18 * k, "roll": 7 * k}, "leftLeg": {"pitch": 18 * k, "roll": -7 * k},
            }
        if u < 0.70:
            k = ease_out_back(min(1.0, (u - 0.32) / 0.28))
            return {
                "torso": {"pitch": lerp(14, -8, k), "yaw": lerp(-18, 12, k), "y": lerp(1.1, -0.3, k)},
                "head": {"pitch": -8 * k},
                "rightArm": {"pitch": -82 * k, "yaw": lerp(38, -38, k), "roll": lerp(-24, 46, k)},
                "leftArm": {"pitch": -82 * k, "yaw": lerp(-40, 38, k), "roll": lerp(22, -46, k)},
                "rightItem": {"pitch": -20 * k},
            }
        k = ease_in_out((u - 0.70) / 0.30)
        return {
            "torso": {"pitch": lerp(-8, 2, k), "yaw": lerp(12, 0, k), "y": lerp(-0.3, 0, k)},
            "rightArm": {"pitch": lerp(-82, -26, k), "roll": lerp(46, 12, k)},
            "leftArm": {"pitch": lerp(-82, -26, k), "roll": lerp(-46, -12, k)},
        }
    save("ability_bulwark", bake_oneshot("ability_bulwark", "Knight Bulwark oath burst", 18, bulwark))

    # Arcane Bolt: coil back -> snap forward staff beam thrust
    def arcane(u):
        if u < 0.25:
            k = ease_in_out(u / 0.25)
            return {
                "torso": {"pitch": -10 * k, "yaw": -28 * k, "y": -0.6 * k},
                "rightArm": {"pitch": -76 * k, "yaw": -32 * k, "roll": 26 * k},
                "leftArm": {"pitch": -62 * k, "yaw": 22 * k, "roll": -22 * k},
            }
        if u < 0.70:
            k = ease_out_back(min(1.0, (u - 0.25) / 0.25))
            return {
                "torso": {"pitch": lerp(-10, 14, k), "yaw": lerp(-28, 24, k), "y": -0.7},
                "head": {"pitch": -5 * k, "yaw": -18 * k},
                "rightArm": {"pitch": lerp(-76, -98, k), "yaw": lerp(-32, 12, k), "roll": lerp(26, 4, k)},
                "leftArm": {"pitch": lerp(-62, -92, k), "yaw": lerp(22, -10, k), "roll": lerp(-22, -12, k)},
                "rightItem": {"pitch": 62 * k},
            }
        k = ease_in_out((u - 0.70) / 0.30)
        return {
            "torso": {"pitch": lerp(14, 2, k), "yaw": lerp(24, 0, k), "y": lerp(-0.7, 0, k)},
            "head": {"yaw": lerp(-18, 0, k)},
            "rightArm": {"pitch": lerp(-98, -46, k), "roll": lerp(4, 12, k)},
            "leftArm": {"pitch": lerp(-92, -48, k), "roll": lerp(-12, -18, k)},
        }
    save("ability_arcane_bolt", bake_oneshot("ability_arcane_bolt", "Mage Arcane Bolt spell thrust", 16, arcane))

    # Consecration: leap & raise Dawnhammer overhead -> thunderous hammer slam
    def consecration(u):
        if u < 0.32:
            k = ease_in_out(u / 0.32)
            return {
                "torso": {"pitch": -22 * k, "y": -1.3 * k}, "head": {"pitch": -18 * k},
                "rightArm": {"pitch": -164 * k, "yaw": 14 * k, "roll": 16 * k},
                "leftArm": {"pitch": -160 * k, "yaw": -18 * k, "roll": -16 * k},
                "rightItem": {"pitch": -26 * k},
            }
        if u < 0.72:
            k = ease_out_back(min(1.0, (u - 0.32) / 0.24))
            return {
                "torso": {"pitch": lerp(-22, 38, k), "y": lerp(-1.3, 2.8, k)},
                "head": {"pitch": lerp(-18, 14, k)},
                "rightArm": {"pitch": lerp(-164, -32, k), "yaw": 20 * k, "roll": -10 * k},
                "leftArm": {"pitch": lerp(-160, -36, k), "yaw": -24 * k, "roll": 10 * k},
                "rightItem": {"pitch": lerp(-26, 48, k)},
                "rightLeg": {"pitch": -26 * k, "roll": 7 * k}, "leftLeg": {"pitch": 28 * k, "roll": -7 * k},
            }
        k = ease_in_out((u - 0.72) / 0.28)
        return {
            "torso": {"pitch": lerp(38, 2, k), "y": lerp(2.8, 0, k)}, "head": {"pitch": lerp(14, 0, k)},
            "rightArm": {"pitch": lerp(-32, -56, k), "roll": lerp(-10, 18, k)},
            "leftArm": {"pitch": lerp(-36, -24, k), "roll": lerp(10, -10, k)},
            "rightLeg": {"pitch": lerp(-26, 0, k)}, "leftLeg": {"pitch": lerp(28, 0, k)},
        }
    save("ability_consecration", bake_oneshot("ability_consecration", "Paladin Consecration dawn slam", 22, consecration))

    # Volley: sharp hunter side-twist draw -> explosive fan release
    def volley(u):
        if u < 0.35:
            k = ease_in_out(u / 0.35)
            return {
                "torso": {"pitch": 8 * k, "yaw": -38 * k}, "head": {"yaw": 34 * k},
                "rightArm": {"pitch": -92 * k, "yaw": 34 * k, "roll": 6 * k},
                "leftArm": {"pitch": -88 * k, "yaw": -50 * k, "roll": -16 * k},
            }
        if u < 0.72:
            k = ease_out_back(min(1.0, (u - 0.35) / 0.25))
            return {
                "torso": {"pitch": lerp(8, 3, k), "yaw": lerp(-38, -14, k), "y": -0.4 * k},
                "head": {"yaw": lerp(34, 14, k)},
                "rightArm": {"pitch": -94 * k, "yaw": lerp(34, 10, k), "roll": lerp(6, 22, k)},
                "leftArm": {"pitch": lerp(-88, -62, k), "yaw": lerp(-50, -72, k), "roll": lerp(-16, -38, k)},
            }
        k = ease_in_out((u - 0.72) / 0.28)
        return {
            "torso": {"yaw": lerp(-14, 0, k), "y": lerp(-0.4, 0, k)}, "head": {"yaw": lerp(14, 0, k)},
            "rightArm": {"pitch": lerp(-94, -24, k), "roll": lerp(22, 14, k)},
            "leftArm": {"pitch": lerp(-62, -26, k), "roll": lerp(-38, -12, k)},
        }
    save("ability_volley", bake_oneshot("ability_volley", "Ranger Volley fan-shot release", 16, volley))

    # Shadowstep: razor-low aerodynamic shadow dash
    def shadowstep(u):
        k = ease_out_back(min(1.0, u / 0.35)) if u < 0.65 else (1.0 - ease_in_out((u - 0.65) / 0.35))
        return {
            "torso": {"pitch": 40 * k, "y": 2.3 * k}, "head": {"pitch": -28 * k},
            "rightArm": {"pitch": 54 * k, "roll": 30 * k}, "leftArm": {"pitch": 54 * k, "roll": -30 * k},
            "rightLeg": {"pitch": -38 * k}, "leftLeg": {"pitch": 46 * k},
        }
    save("ability_shadowstep", bake_oneshot("ability_shadowstep", "Rogue Shadowstep shadow dash", 16, shadowstep))


if __name__ == "__main__":
    gen_movements()
    gen_stances()
    gen_abilities()
    files = sorted(f for f in os.listdir(OUT_DIR) if f.endswith(".json"))
    print(f"Generated {len(files)} dense 20-FPS PlayerAnimator JSONs in {OUT_DIR}")
