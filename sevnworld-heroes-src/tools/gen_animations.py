"""Generates 26 smooth PlayerAnimationLib JSON animations for sevnworld_heroes.

Run from sevnworld-heroes-src:
    python -I tools/gen_animations.py

Outputs to:
    src/main/resources/assets/sevnworld_heroes/player_animations/*.json
"""
import json
import math
import os

OUT_DIR = os.path.join("src", "main", "resources", "assets", "sevnworld_heroes", "player_animations")
os.makedirs(OUT_DIR, exist_ok=True)


def rad(deg: float) -> float:
    return round(math.radians(deg), 4)


def build_anim(name: str, desc: str, is_loop: bool, begin_tick: int, end_tick: int,
               stop_tick: int, return_tick: int, frames: list[tuple[int, dict, str]]) -> dict:
    """Converts compact (tick, {part: {chan: val}}, easing) frames into PlayerAnimator JSON."""
    moves = []
    for tick, parts, easing in frames:
        entry = {"tick": tick, "easing": easing, "turn": 0}
        for part, chans in parts.items():
            clean = {}
            for k, v in chans.items():
                if k in ("pitch", "yaw", "roll"):
                    clean[k] = rad(v)
                else:
                    clean[k] = round(float(v), 4)
            entry[part] = clean
        moves.append(entry)
    return {
        "name": name,
        "author": "SevnWorld",
        "description": desc,
        "emote": {
            "isLoop": "true" if is_loop else "false",
            "returnTick": return_tick,
            "beginTick": begin_tick,
            "endTick": end_tick,
            "stopTick": stop_tick,
            "degrees": False,
            "moves": moves,
        },
    }


def bake_loop(name: str, desc: str, period: int, step: int, fn, easing: str = "EASEINOUTSINE") -> dict:
    """Samples a C-infinity periodic function fn(phase in [0, 2*pi)) across ticks 0..period."""
    frames = []
    ticks = list(range(0, period + 1, step))
    if ticks[-1] != period:
        ticks.append(period)
    for t in ticks:
        phase = 2.0 * math.pi * (t / period)
        frames.append((t, fn(phase), easing))
    return build_anim(name, desc, True, 0, period, period, 0, frames)


def save(name: str, obj: dict):
    path = os.path.join(OUT_DIR, f"{name}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)


# =============================================================================
# 1. CORE MOVEMENT ANIMATIONS (12)
# =============================================================================

def gen_movements():
    # Idle breathing — subtle, natural, alive
    save("move_idle", bake_loop(
        "move_idle", "Natural heroic breathing idle", 40, 5,
        lambda p: {
            "torso": {"pitch": 2.0 + 1.4 * math.sin(p), "y": 0.18 * math.sin(p)},
            "head": {"pitch": -1.0 - 0.8 * math.sin(p), "roll": 0.8 * math.sin(p * 0.5)},
            "rightArm": {"pitch": -4.0 + 2.2 * math.sin(p - 0.4), "roll": 5.5 + 1.8 * math.sin(p)},
            "leftArm": {"pitch": -4.0 + 2.2 * math.sin(p - 0.4), "roll": -5.5 - 1.8 * math.sin(p)},
            "rightLeg": {"yaw": 4.0, "roll": 1.8},
            "leftLeg": {"yaw": -4.0, "roll": -1.8},
        },
    ))

    # Heroic walk — natural torso twist, arm counter-swing, smooth bounce
    save("move_walk", bake_loop(
        "move_walk", "Smooth heroic walk cycle", 20, 2,
        lambda p: {
            "torso": {
                "pitch": 6.5 + 1.5 * math.cos(2 * p),
                "yaw": 6.5 * math.sin(p),
                "roll": 1.8 * math.sin(p),
                "y": -0.45 * abs(math.sin(p)),
            },
            "head": {"pitch": -3.5, "yaw": -4.0 * math.sin(p)},
            "rightArm": {"pitch": -28.0 * math.sin(p) - 4.0, "roll": 6.0},
            "leftArm": {"pitch": 28.0 * math.sin(p) - 4.0, "roll": -6.0},
            "rightLeg": {"pitch": 34.0 * math.sin(p), "roll": 1.2},
            "leftLeg": {"pitch": -34.0 * math.sin(p), "roll": -1.2},
        },
    ))

    # Standard dynamic sprint (Knight / Druid / Default)
    save("move_sprint", bake_loop(
        "move_sprint", "Dynamic athletic sprint", 14, 2,
        lambda p: {
            "torso": {
                "pitch": 18.0 + 3.0 * math.cos(2 * p),
                "yaw": 12.0 * math.sin(p),
                "roll": 3.2 * math.sin(p),
                "y": -0.9 * abs(math.sin(p)) + 0.4,
            },
            "head": {"pitch": -11.0, "yaw": -7.0 * math.sin(p)},
            "rightArm": {"pitch": -56.0 * math.sin(p) - 16.0, "roll": 10.0, "yaw": -8.0},
            "leftArm": {"pitch": 56.0 * math.sin(p) - 16.0, "roll": -10.0, "yaw": 8.0},
            "rightLeg": {"pitch": 58.0 * math.sin(p) + 4.0},
            "leftLeg": {"pitch": -58.0 * math.sin(p) + 4.0},
        },
    ))

    # Heavy power sprint (Berserker / Paladin) — deeper forward lean, wide shoulders
    save("move_sprint_heavy", bake_loop(
        "move_sprint_heavy", "Heavy warrior charge sprint", 16, 2,
        lambda p: {
            "torso": {
                "pitch": 24.0 + 3.5 * math.cos(2 * p),
                "yaw": 15.0 * math.sin(p),
                "roll": 4.8 * math.sin(p),
                "y": -1.1 * abs(math.sin(p)) + 0.65,
            },
            "head": {"pitch": -15.0, "yaw": -9.0 * math.sin(p)},
            "rightArm": {"pitch": -46.0 * math.sin(p) - 22.0, "roll": 16.0},
            "leftArm": {"pitch": 46.0 * math.sin(p) - 22.0, "roll": -16.0},
            "rightLeg": {"pitch": 54.0 * math.sin(p) + 6.0, "roll": 3.5},
            "leftLeg": {"pitch": -54.0 * math.sin(p) + 6.0, "roll": -3.5},
        },
    ))

    # Agile low-profile sprint (Ranger / Rogue) — sleek forward lean, swept arms
    save("move_sprint_agile", bake_loop(
        "move_sprint_agile", "Agile scout sprint", 12, 2,
        lambda p: {
            "torso": {
                "pitch": 29.0 + 2.2 * math.cos(2 * p),
                "yaw": 10.0 * math.sin(p),
                "roll": 2.5 * math.sin(p),
                "y": -0.75 * abs(math.sin(p)) + 0.9,
            },
            "head": {"pitch": -20.0, "yaw": -6.0 * math.sin(p)},
            "rightArm": {"pitch": 34.0 - 18.0 * math.sin(p), "roll": 14.0},
            "leftArm": {"pitch": 34.0 + 18.0 * math.sin(p), "roll": -14.0},
            "rightLeg": {"pitch": 64.0 * math.sin(p) + 5.0},
            "leftLeg": {"pitch": -64.0 * math.sin(p) + 5.0},
        },
    ))

    # Arcane glide sprint (Mage) — mystic hovering lean with trailing legs
    save("move_sprint_arcane", bake_loop(
        "move_sprint_arcane", "Arcane levitation glide sprint", 24, 3,
        lambda p: {
            "torso": {
                "pitch": 15.0 + 2.0 * math.sin(p),
                "roll": 2.2 * math.sin(p),
                "y": -1.35 + 0.45 * math.sin(p),
            },
            "head": {"pitch": -9.0 + 1.5 * math.sin(p)},
            "rightArm": {"pitch": -18.0 + 4.0 * math.sin(p), "roll": 16.0 + 3.0 * math.cos(p)},
            "leftArm": {"pitch": -24.0 - 4.0 * math.sin(p), "roll": -18.0 - 3.0 * math.cos(p)},
            "rightLeg": {"pitch": 22.0 + 5.0 * math.sin(p), "roll": 3.0},
            "leftLeg": {"pitch": 30.0 - 5.0 * math.sin(p), "roll": -3.0},
        },
    ))

    # Jump launch
    save("move_jump", build_anim(
        "move_jump", "Athletic jump launch", False, 0, 10, 12, 0,
        [
            (0, {
                "torso": {"pitch": 14.0, "y": 0.9},
                "rightArm": {"pitch": 20.0, "roll": 14.0},
                "leftArm": {"pitch": 20.0, "roll": -14.0},
                "rightLeg": {"pitch": -12.0},
                "leftLeg": {"pitch": 18.0},
            }, "EASEOUTQUAD"),
            (4, {
                "torso": {"pitch": 4.0, "y": -0.7},
                "head": {"pitch": -6.0},
                "rightArm": {"pitch": -42.0, "roll": 22.0},
                "leftArm": {"pitch": -34.0, "roll": -22.0},
                "rightLeg": {"pitch": -36.0},
                "leftLeg": {"pitch": 24.0},
            }, "EASEOUTCUBIC"),
            (10, {
                "torso": {"pitch": 8.0, "y": -0.3},
                "head": {"pitch": -3.0},
                "rightArm": {"pitch": -28.0, "roll": 26.0},
                "leftArm": {"pitch": -28.0, "roll": -26.0},
                "rightLeg": {"pitch": -26.0},
                "leftLeg": {"pitch": 16.0},
            }, "EASEINOUTSINE"),
        ],
    ))

    # Airborne fall loop
    save("move_fall", bake_loop(
        "move_fall", "Airborne descent pose", 16, 4,
        lambda p: {
            "torso": {"pitch": 12.0 + 2.0 * math.sin(p), "y": -0.2},
            "head": {"pitch": 8.0},
            "rightArm": {"pitch": -38.0 + 5.0 * math.sin(p), "roll": 34.0 + 4.0 * math.cos(p)},
            "leftArm": {"pitch": -38.0 - 5.0 * math.sin(p), "roll": -34.0 - 4.0 * math.cos(p)},
            "rightLeg": {"pitch": -24.0 + 4.0 * math.sin(p), "roll": 5.0},
            "leftLeg": {"pitch": 18.0 - 4.0 * math.sin(p), "roll": -5.0},
        },
    ))

    # Mage arcane float fall
    save("move_fall_arcane", bake_loop(
        "move_fall_arcane", "Arcane hovering descent", 20, 4,
        lambda p: {
            "torso": {"pitch": 5.0 + 1.5 * math.sin(p), "y": -0.5 + 0.3 * math.sin(p)},
            "head": {"pitch": 4.0},
            "rightArm": {"pitch": -28.0 + 4.0 * math.sin(p), "roll": 26.0},
            "leftArm": {"pitch": -28.0 - 4.0 * math.sin(p), "roll": -26.0},
            "rightLeg": {"pitch": 10.0 + 4.0 * math.sin(p), "roll": 4.0},
            "leftLeg": {"pitch": 20.0 - 4.0 * math.sin(p), "roll": -4.0},
        },
    ))

    # Crisp landing weight absorption (7 ticks)
    save("move_land", build_anim(
        "move_land", "Weighted ground landing impact", False, 0, 7, 8, 0,
        [
            (0, {
                "torso": {"pitch": 14.0, "y": 0.4},
                "rightArm": {"pitch": -18.0, "roll": 24.0},
                "leftArm": {"pitch": -18.0, "roll": -24.0},
                "rightLeg": {"pitch": -14.0},
                "leftLeg": {"pitch": 10.0},
            }, "EASEOUTQUAD"),
            (2, {
                "torso": {"pitch": 28.0, "y": 2.4},
                "head": {"pitch": -12.0},
                "rightArm": {"pitch": 14.0, "roll": 30.0},
                "leftArm": {"pitch": 14.0, "roll": -30.0},
                "rightLeg": {"pitch": -28.0, "roll": 6.0},
                "leftLeg": {"pitch": 22.0, "roll": -6.0},
            }, "EASEOUTCUBIC"),
            (7, {
                "torso": {"pitch": 4.0, "y": 0.0},
                "head": {"pitch": 0.0},
                "rightArm": {"pitch": -4.0, "roll": 6.0},
                "leftArm": {"pitch": -4.0, "roll": -6.0},
                "rightLeg": {"pitch": 0.0, "roll": 1.0},
                "leftLeg": {"pitch": 0.0, "roll": -1.0},
            }, "EASEINOUTSINE"),
        ],
    ))

    # Stealth crouch idle
    save("move_crouch_idle", bake_loop(
        "move_crouch_idle", "Low stealth crouch idle", 32, 8,
        lambda p: {
            "torso": {"pitch": 26.0 + 1.5 * math.sin(p), "y": 1.5 + 0.2 * math.sin(p)},
            "head": {"pitch": -16.0},
            "rightArm": {"pitch": -26.0 + 2.0 * math.sin(p), "roll": 12.0},
            "leftArm": {"pitch": -22.0 - 2.0 * math.sin(p), "roll": -12.0},
            "rightLeg": {"pitch": -18.0, "roll": 4.0},
            "leftLeg": {"pitch": 16.0, "roll": -4.0},
        },
    ))

    # Stealth crouch walk
    save("move_crouch_walk", bake_loop(
        "move_crouch_walk", "Low stealth crouch walk", 20, 2,
        lambda p: {
            "torso": {
                "pitch": 28.0 + 2.0 * math.cos(2 * p),
                "yaw": 8.0 * math.sin(p),
                "y": 1.7 - 0.35 * abs(math.sin(p)),
            },
            "head": {"pitch": -18.0, "yaw": -5.0 * math.sin(p)},
            "rightArm": {"pitch": -22.0 - 14.0 * math.sin(p), "roll": 12.0},
            "leftArm": {"pitch": -22.0 + 14.0 * math.sin(p), "roll": -12.0},
            "rightLeg": {"pitch": 28.0 * math.sin(p) - 6.0, "roll": 3.0},
            "leftLeg": {"pitch": -28.0 * math.sin(p) - 6.0, "roll": -3.0},
        },
    ))


# =============================================================================
# 2. HERO WEAPON STANCES (7 — upper body only so locomotion legs stay fluid!)
# =============================================================================

def gen_stances():
    # Berserker: heavy Bloodreaver axe held low-aggressive two-handed/braced
    save("stance_berserker", bake_loop(
        "stance_berserker", "Berserker Bloodreaver heavy ready stance", 32, 8,
        lambda p: {
            "rightArm": {"pitch": -34.0 + 2.5 * math.sin(p), "yaw": -24.0, "roll": 14.0},
            "leftArm": {"pitch": -42.0 + 2.0 * math.sin(p), "yaw": 34.0, "roll": -10.0},
            "rightItem": {"pitch": -12.0, "roll": 8.0},
        },
    ))

    # Druid: serene Rootwood Staff upright hold with gentle harmonic sway
    save("stance_druid", bake_loop(
        "stance_druid", "Druid Rootwood Staff serene poise", 36, 9,
        lambda p: {
            "rightArm": {"pitch": -40.0 + 2.0 * math.sin(p), "yaw": -8.0, "roll": 10.0},
            "leftArm": {"pitch": -22.0 - 2.5 * math.sin(p), "yaw": 16.0, "roll": -14.0},
            "rightItem": {"pitch": 26.0},
        },
    ))

    # Knight: disciplined diagonal oathblade guard stance
    save("stance_knight", bake_loop(
        "stance_knight", "Knight Oathblade noble guard stance", 32, 8,
        lambda p: {
            "rightArm": {"pitch": -26.0 + 1.8 * math.sin(p), "yaw": -14.0, "roll": 12.0},
            "leftArm": {"pitch": -32.0 + 1.5 * math.sin(p), "yaw": 26.0, "roll": -8.0},
            "rightItem": {"pitch": -8.0},
        },
    ))

    # Mage: upright arcane staff + hovering left channeling hand
    save("stance_mage", bake_loop(
        "stance_mage", "Mage Arcane Staff channeling stance", 32, 8,
        lambda p: {
            "rightArm": {"pitch": -48.0 + 2.2 * math.sin(p), "yaw": -10.0, "roll": 12.0},
            "leftArm": {"pitch": -52.0 - 3.5 * math.sin(p), "yaw": 18.0, "roll": -22.0},
            "rightItem": {"pitch": 34.0},
        },
    ))

    # Paladin: Dawnhammer resting heroically on right shoulder/high guard
    save("stance_paladin", bake_loop(
        "stance_paladin", "Paladin Dawnhammer crusader stance", 34, 8,
        lambda p: {
            "rightArm": {"pitch": -62.0 + 2.0 * math.sin(p), "yaw": -18.0, "roll": 20.0},
            "leftArm": {"pitch": -26.0 + 1.5 * math.sin(p), "yaw": 28.0, "roll": -10.0},
            "rightItem": {"pitch": -28.0, "roll": -10.0},
        },
    ))

    # Ranger: nimble low-ready Windstring carry
    save("stance_ranger", bake_loop(
        "stance_ranger", "Ranger Windstring hunter ready stance", 30, 6,
        lambda p: {
            "rightArm": {"pitch": -22.0 + 2.0 * math.sin(p), "yaw": -10.0, "roll": 14.0},
            "leftArm": {"pitch": -28.0 - 2.0 * math.sin(p), "yaw": 22.0, "roll": -12.0},
            "rightItem": {"pitch": -10.0, "roll": 14.0},
        },
    ))

    # Rogue: sleek assassin reverse-ready Shadowfang posture
    save("stance_rogue", bake_loop(
        "stance_rogue", "Rogue Shadowfang assassin stance", 28, 7,
        lambda p: {
            "rightArm": {"pitch": 18.0 + 2.5 * math.sin(p), "yaw": 14.0, "roll": 18.0},
            "leftArm": {"pitch": -36.0 - 2.0 * math.sin(p), "yaw": 24.0, "roll": -14.0},
            "rightItem": {"pitch": -160.0},
        },
    ))


# =============================================================================
# 3. ABILITY CAST ANIMATIONS (7 — dramatic synced one-shots)
# =============================================================================

def gen_abilities():
    # Berserker: Bloodrage — ferocious roar & crimson cleave surge
    save("ability_bloodrage", build_anim(
        "ability_bloodrage", "Berserker Bloodrage fury roar", False, 0, 18, 20, 0,
        [
            (0, {
                "torso": {"pitch": 18.0, "y": 1.2},
                "head": {"pitch": 14.0},
                "rightArm": {"pitch": -25.0, "yaw": -35.0, "roll": 18.0},
                "leftArm": {"pitch": -25.0, "yaw": 35.0, "roll": -18.0},
            }, "EASEINQUAD"),
            (5, {
                "torso": {"pitch": -16.0, "y": -0.4},
                "head": {"pitch": -28.0},
                "rightArm": {"pitch": -135.0, "yaw": 12.0, "roll": 44.0},
                "leftArm": {"pitch": -115.0, "yaw": -12.0, "roll": -44.0},
                "rightLeg": {"pitch": -14.0, "roll": 8.0},
                "leftLeg": {"pitch": 14.0, "roll": -8.0},
            }, "EASEOUTBACK"),
            (13, {
                "torso": {"pitch": -10.0, "y": -0.2},
                "head": {"pitch": -18.0},
                "rightArm": {"pitch": -118.0, "roll": 38.0},
                "leftArm": {"pitch": -100.0, "roll": -38.0},
            }, "EASEINOUTSINE"),
            (18, {
                "torso": {"pitch": 4.0, "y": 0.0},
                "head": {"pitch": 0.0},
                "rightArm": {"pitch": -24.0, "roll": 12.0},
                "leftArm": {"pitch": -24.0, "roll": -12.0},
            }, "EASEINOUTQUAD"),
        ],
    ))

    # Druid: Entangle — staff raised then planted firmly into the earth
    save("ability_entangle", build_anim(
        "ability_entangle", "Druid Entangle staff ground plant", False, 0, 18, 20, 0,
        [
            (0, {
                "torso": {"pitch": -6.0},
                "rightArm": {"pitch": -130.0, "yaw": -10.0, "roll": 12.0},
                "leftArm": {"pitch": -105.0, "yaw": 26.0, "roll": -10.0},
                "rightItem": {"pitch": 40.0},
            }, "EASEOUTQUAD"),
            (6, {
                "torso": {"pitch": 20.0, "y": 1.6},
                "head": {"pitch": 8.0},
                "rightArm": {"pitch": -46.0, "yaw": -18.0, "roll": 8.0},
                "leftArm": {"pitch": -52.0, "yaw": 28.0, "roll": -8.0},
                "rightItem": {"pitch": 36.0},
                "rightLeg": {"pitch": -18.0},
                "leftLeg": {"pitch": 18.0},
            }, "EASEINCUBIC"),
            (13, {
                "torso": {"pitch": 14.0, "y": 1.1},
                "rightArm": {"pitch": -48.0, "yaw": -14.0, "roll": 10.0},
                "leftArm": {"pitch": -66.0, "yaw": -18.0, "roll": -34.0},
            }, "EASEOUTSINE"),
            (18, {
                "torso": {"pitch": 2.0, "y": 0.0},
                "rightArm": {"pitch": -32.0, "roll": 8.0},
                "leftArm": {"pitch": -16.0, "roll": -8.0},
            }, "EASEINOUTSINE"),
        ],
    ))

    # Knight: Bulwark — heroic cross-guard brace then radiant shove burst
    save("ability_bulwark", build_anim(
        "ability_bulwark", "Knight Bulwark oath guard burst", False, 0, 16, 18, 0,
        [
            (0, {
                "torso": {"pitch": 12.0, "yaw": -16.0, "y": 0.9},
                "rightArm": {"pitch": -68.0, "yaw": 34.0, "roll": -22.0},
                "leftArm": {"pitch": -74.0, "yaw": -36.0, "roll": 20.0},
                "rightLeg": {"pitch": -16.0, "roll": 6.0},
                "leftLeg": {"pitch": 16.0, "roll": -6.0},
            }, "EASEINQUAD"),
            (6, {
                "torso": {"pitch": -6.0, "yaw": 10.0, "y": -0.2},
                "head": {"pitch": -6.0},
                "rightArm": {"pitch": -78.0, "yaw": -34.0, "roll": 42.0},
                "leftArm": {"pitch": -78.0, "yaw": 34.0, "roll": -42.0},
                "rightItem": {"pitch": -18.0},
            }, "EASEOUTBACK"),
            (16, {
                "torso": {"pitch": 2.0, "yaw": 0.0, "y": 0.0},
                "rightArm": {"pitch": -24.0, "yaw": -10.0, "roll": 10.0},
                "leftArm": {"pitch": -24.0, "yaw": 14.0, "roll": -10.0},
            }, "EASEINOUTSINE"),
        ],
    ))

    # Mage: Arcane Bolt — mystic pull-back charge then sharp forward staff beam thrust
    save("ability_arcane_bolt", build_anim(
        "ability_arcane_bolt", "Mage Arcane Bolt spell thrust", False, 0, 14, 16, 0,
        [
            (0, {
                "torso": {"pitch": -8.0, "yaw": -24.0},
                "rightArm": {"pitch": -72.0, "yaw": -28.0, "roll": 24.0},
                "leftArm": {"pitch": -58.0, "yaw": 18.0, "roll": -20.0},
            }, "EASEINQUAD"),
            (4, {
                "torso": {"pitch": 12.0, "yaw": 20.0, "y": -0.4},
                "head": {"pitch": -4.0, "yaw": -14.0},
                "rightArm": {"pitch": -94.0, "yaw": 10.0, "roll": 4.0},
                "leftArm": {"pitch": -88.0, "yaw": -8.0, "roll": -10.0},
                "rightItem": {"pitch": 55.0},
            }, "EASEOUTEXPO"),
            (10, {
                "torso": {"pitch": 8.0, "yaw": 12.0},
                "rightArm": {"pitch": -86.0, "yaw": 6.0, "roll": 6.0},
                "leftArm": {"pitch": -78.0, "yaw": -4.0, "roll": -14.0},
            }, "EASEOUTSINE"),
            (14, {
                "torso": {"pitch": 2.0, "yaw": 0.0},
                "rightArm": {"pitch": -44.0, "roll": 10.0},
                "leftArm": {"pitch": -44.0, "roll": -14.0},
            }, "EASEINOUTSINE"),
        ],
    ))

    # Paladin: Consecration — overhead two-handed Dawnhammer ground slam
    save("ability_consecration", build_anim(
        "ability_consecration", "Paladin Consecration hammer slam", False, 0, 20, 22, 0,
        [
            (0, {
                "torso": {"pitch": -18.0, "y": -0.9},
                "head": {"pitch": -16.0},
                "rightArm": {"pitch": -158.0, "yaw": 12.0, "roll": 14.0},
                "leftArm": {"pitch": -154.0, "yaw": -16.0, "roll": -14.0},
                "rightItem": {"pitch": -22.0},
            }, "EASEOUTQUAD"),
            (7, {
                "torso": {"pitch": 34.0, "y": 2.4},
                "head": {"pitch": 12.0},
                "rightArm": {"pitch": -34.0, "yaw": 18.0, "roll": -10.0},
                "leftArm": {"pitch": -38.0, "yaw": -22.0, "roll": 10.0},
                "rightItem": {"pitch": 42.0},
                "rightLeg": {"pitch": -24.0, "roll": 6.0},
                "leftLeg": {"pitch": 26.0, "roll": -6.0},
            }, "EASEINCUBIC"),
            (14, {
                "torso": {"pitch": 26.0, "y": 1.8},
                "rightArm": {"pitch": -42.0, "yaw": 14.0},
                "leftArm": {"pitch": -44.0, "yaw": -16.0},
            }, "EASEOUTSINE"),
            (20, {
                "torso": {"pitch": 2.0, "y": 0.0},
                "head": {"pitch": 0.0},
                "rightArm": {"pitch": -52.0, "roll": 16.0},
                "leftArm": {"pitch": -22.0, "roll": -8.0},
            }, "EASEINOUTSINE"),
        ],
    ))

    # Ranger: Volley — crisp hunter draw & fan-shot snap release
    save("ability_volley", build_anim(
        "ability_volley", "Ranger Volley quick fan shot", False, 0, 14, 16, 0,
        [
            (0, {
                "torso": {"pitch": 8.0, "yaw": -34.0},
                "head": {"yaw": 30.0},
                "rightArm": {"pitch": -88.0, "yaw": 30.0, "roll": 6.0},
                "leftArm": {"pitch": -86.0, "yaw": -46.0, "roll": -14.0},
            }, "EASEOUTQUAD"),
            (5, {
                "torso": {"pitch": 4.0, "yaw": -18.0, "y": -0.3},
                "head": {"yaw": 16.0},
                "rightArm": {"pitch": -92.0, "yaw": 14.0, "roll": 18.0},
                "leftArm": {"pitch": -64.0, "yaw": -68.0, "roll": -34.0},
            }, "EASEOUTBACK"),
            (14, {
                "torso": {"pitch": 2.0, "yaw": 0.0, "y": 0.0},
                "head": {"yaw": 0.0},
                "rightArm": {"pitch": -24.0, "roll": 12.0},
                "leftArm": {"pitch": -24.0, "roll": -12.0},
            }, "EASEINOUTSINE"),
        ],
    ))

    # Rogue: Shadowstep — low aerodynamic shadow lunge
    save("ability_shadowstep", build_anim(
        "ability_shadowstep", "Rogue Shadowstep forward dash", False, 0, 14, 16, 0,
        [
            (0, {
                "torso": {"pitch": 36.0, "y": 2.0},
                "head": {"pitch": -26.0},
                "rightArm": {"pitch": 48.0, "roll": 28.0},
                "leftArm": {"pitch": 48.0, "roll": -28.0},
                "rightLeg": {"pitch": -34.0},
                "leftLeg": {"pitch": 42.0},
            }, "EASEOUTEXPO"),
            (8, {
                "torso": {"pitch": 28.0, "y": 1.2},
                "head": {"pitch": -20.0},
                "rightArm": {"pitch": 36.0, "roll": 22.0},
                "leftArm": {"pitch": 36.0, "roll": -22.0},
                "rightLeg": {"pitch": 38.0},
                "leftLeg": {"pitch": -28.0},
            }, "EASEINOUTSINE"),
            (14, {
                "torso": {"pitch": 4.0, "y": 0.0},
                "head": {"pitch": 0.0},
                "rightArm": {"pitch": 12.0, "roll": 14.0},
                "leftArm": {"pitch": -24.0, "roll": -12.0},
                "rightLeg": {"pitch": 0.0},
                "leftLeg": {"pitch": 0.0},
            }, "EASEINOUTQUAD"),
        ],
    ))


if __name__ == "__main__":
    gen_movements()
    gen_stances()
    gen_abilities()
    files = sorted(f for f in os.listdir(OUT_DIR) if f.endswith(".json"))
    print(f"Generated {len(files)} PlayerAnimator JSONs in {OUT_DIR}:")
    for fn in files:
        print("  -", fn)
