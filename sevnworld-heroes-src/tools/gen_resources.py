"""Generates hero definitions, item models, lang and tags for sevnworld_heroes.

Run from sevnworld-heroes-src:  python -I tools/gen_resources.py
Balance lives in HEROES below -> data/sevnworld_heroes/sevnworld_heroes/hero/<id>.json
"""
import json
import os

NS = "sevnworld_heroes"
RES = "src/main/resources"


def w(path, obj):
    path = os.path.join(RES, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


# id, display name, weapon item suffix, weapon display, colour, passive, description,
# placeholder weapon model, Better Combat preset
HEROES = [
    ("knight", "Knight", "sword", "Oathblade", "#B8C4D6",
     {"attribute": "minecraft:generic.armor", "amount": 0.08, "operation": "add_multiplied_total"},
     "Benteng hidup di garis depan. Zirah berat, pedang setia, tak pernah mundur.",
     {"parent": "minecraft:item/netherite_sword"}, "bettercombat:sword"),
    ("mage", "Mage", "staff", "Arcane Staff", "#6A4FC9",
     {"attribute": f"{NS}:magic_damage", "amount": 0.08, "operation": "add_value"},
     "Penjaga ilmu kuno. Menundukkan sihir untuk melindungi kepulauan.",
     {"parent": "minecraft:item/handheld", "textures": {"layer0": "minecraft:item/blaze_rod"}}, "bettercombat:staff"),
    ("rogue", "Rogue", "dagger", "Shadowfang", "#3A3F4A",
     {"attribute": "minecraft:generic.movement_speed", "amount": 0.05, "operation": "add_multiplied_base"},
     "Bayangan di dermaga malam. Cepat, senyap, dan selalu satu langkah di depan.",
     {"parent": "minecraft:item/iron_sword"}, "bettercombat:dagger"),
    ("ranger", "Ranger", "bow", "Windstring", "#4F7A3A",
     {"attribute": f"{NS}:ranged_damage", "amount": 0.08, "operation": "add_value"},
     "Pemburu hutan pulau. Panahnya membaca angin laut.",
     None, None),
    ("paladin", "Paladin", "hammer", "Dawnhammer", "#E8C25A",
     {"attribute": f"{NS}:healing_effectiveness", "amount": 0.05, "operation": "add_value"},
     "Ksatria cahaya. Menyembuhkan sekutu dan menghancurkan kegelapan.",
     {"parent": "minecraft:item/mace"}, "bettercombat:hammer"),
    ("berserker", "Berserker", "axe", "Bloodreaver", "#A8322D",
     {"attribute": "minecraft:generic.attack_damage", "amount": 0.08, "operation": "add_multiplied_total"},
     "Amarah dari utara. Setiap ayunan kapak lebih keras dari yang terakhir.",
     {"parent": "minecraft:item/netherite_axe"}, "bettercombat:double_axe"),
    ("druid", "Druid", "staff", "Rootwood Staff", "#7FB069",
     {"attribute": f"{NS}:regeneration_effectiveness", "amount": 0.05, "operation": "add_value"},
     "Penjaga alam liar. Kekuatannya tumbuh bersama akar dan pasang surut.",
     {"parent": "minecraft:item/handheld", "textures": {"layer0": "minecraft:item/breeze_rod"}}, "bettercombat:staff"),
]

PIECES = [("helmet", "Helm"), ("chestplate", "Chestplate"), ("leggings", "Leggings"), ("boots", "Boots")]


def m(attr, amount, op="add_value"):
    if ":" not in attr:
        attr = f"minecraft:generic.{attr}" if not attr.startswith("@") else f"{NS}:{attr[1:]}"
    return {"attribute": attr, "amount": amount, "operation": op}


MT, MB = "add_multiplied_total", "add_multiplied_base"

# Phase 4 balance. Set bonuses stack (4 pieces = 2 + 3 + 4). Resonance = 4 pieces + own
# signature weapon in main hand + that hero chosen. Cooldowns in ticks (20 = 1 s).
SETS = {
    "knight": ({"2": [m("armor_toughness", 2)], "3": [m("armor", 2)], "4": [m("max_health", 4)]},
               {"modifiers": [m("armor", 0.10, MT)], "cooldown_multiplier": 0.75},
               ("bulwark", 400, "Bulwark", "Menyerap serangan (Absorption II, Resistance) lalu mendorong musuh di sekitar.")),
    "mage": ({"2": [m("@magic_damage", 0.05)], "3": [m("movement_speed", 0.03, MB)], "4": [m("@magic_damage", 0.10)]},
             {"modifiers": [m("@magic_damage", 0.10)], "cooldown_multiplier": 0.7},
             ("arcane_bolt", 80, "Arcane Bolt", "Sinar sihir sejauh 24 blok, 8 damage sihir ke target pertama.")),
    "rogue": ({"2": [m("attack_speed", 0.05, MB)], "3": [m("movement_speed", 0.05, MB)], "4": [m("attack_damage", 0.08, MT)]},
              {"modifiers": [m("attack_speed", 0.10, MB)], "cooldown_multiplier": 0.75},
              ("shadowstep", 240, "Shadowstep", "Melesat ke depan, lalu tak terlihat dan cepat selama 3 detik.")),
    "ranger": ({"2": [m("@ranged_damage", 0.05)], "3": [m("movement_speed", 0.04, MB)], "4": [m("@ranged_damage", 0.10)]},
               {"modifiers": [m("@ranged_damage", 0.10)], "cooldown_multiplier": 0.75},
               ("volley", 200, "Volley", "Melepaskan 5 panah kritis sekaligus dalam bentuk kipas.")),
    "paladin": ({"2": [m("@healing_effectiveness", 0.05)], "3": [m("armor", 2)], "4": [m("max_health", 4)]},
                {"modifiers": [m("@healing_effectiveness", 0.10), m("armor_toughness", 2)], "cooldown_multiplier": 0.75},
                ("consecration", 360, "Consecration", "Memulihkan 3 hati sekutu dalam 6 blok, membakar undead di sekitar.")),
    "berserker": ({"2": [m("attack_damage", 0.05, MT)], "3": [m("attack_speed", 0.05, MB)], "4": [m("attack_damage", 0.08, MT)]},
                  {"modifiers": [m("attack_damage", 0.10, MT)], "cooldown_multiplier": 0.75},
                  ("bloodrage", 500, "Bloodrage", "Korbankan 2 hati untuk Strength, Speed, dan Haste selama 8 detik.")),
    "druid": ({"2": [m("@regeneration_effectiveness", 0.05)], "3": [m("max_health", 4)], "4": [m("@regeneration_effectiveness", 0.10)]},
              {"modifiers": [m("@regeneration_effectiveness", 0.15), m("@healing_effectiveness", 0.05)], "cooldown_multiplier": 0.7},
              ("entangle", 320, "Entangle", "Akar menjerat musuh dalam 7 blok (Slowness IV, Weakness); sekutu mendapat Regeneration II.")),
}

# Phase 5: guaranteed rewards, one per piece of the player's own hero set.
REWARDS = [
    ("first_diamond", 1, {"type": "advancement", "advancement": "minecraft:story/mine_diamond"}, "boots", "Berlian Pertama"),
    ("into_the_nether", 2, {"type": "advancement", "advancement": "minecraft:story/enter_the_nether"}, "helmet", "Menembus Nether"),
    ("ocean_monument", 3, {"type": "kill", "entity": "minecraft:elder_guardian"}, "weapon", "Penguasa Monumen Laut"),
    ("wither_slayer", 4, {"type": "kill", "entity": "minecraft:wither"}, "leggings", "Penakluk Wither"),
    ("free_the_end", 5, {"type": "advancement", "advancement": "minecraft:end/kill_dragon"}, "chestplate", "Pembebas End"),
]

lang = {
    "itemGroup.sevnworld_heroes.legendary": "SevnWorld Legendary",
    "attribute.name.sevnworld_heroes.ranged_damage": "Ranged Damage",
    "attribute.name.sevnworld_heroes.magic_damage": "Magic Damage",
    "attribute.name.sevnworld_heroes.healing_effectiveness": "Healing Effectiveness",
    "attribute.name.sevnworld_heroes.regeneration_effectiveness": "Regeneration Effectiveness",
    "screen.sevnworld_heroes.select.title": "Pilih Legenda-mu",
    "screen.sevnworld_heroes.select.subtitle": "Setiap pelaut membawa jiwa seorang pahlawan",
    "screen.sevnworld_heroes.select.pick": "Pilih salah satu hero di kiri untuk melihat detailnya.",
    "screen.sevnworld_heroes.select.passive": "Bonus pasif permanen:",
    "screen.sevnworld_heroes.select.note": "Pilihan ini permanen. Semua equipment legendary tetap bisa dipakai hero mana pun.",
    "screen.sevnworld_heroes.select.confirm": "Jadikan Legenda-ku",
    "screen.sevnworld_heroes.select.empty": "Data hero belum diterima dari server.",
    "message.sevnworld_heroes.selected": "Kamu kini berjalan sebagai %s.",
    "message.sevnworld_heroes.already_chosen": "Kamu sudah memilih hero. Pilihan ini permanen.",
    "message.sevnworld_heroes.unknown": "Hero tidak dikenal.",
    "message.sevnworld_heroes.current": "Hero-mu: %s",
    "message.sevnworld_heroes.choose_hint": "[Pilih Hero] Klik di sini atau ketik /hero untuk memilih legenda-mu.",
    "message.sevnworld_heroes.admin_set": "Hero %s pemain diatur ke %s.",
    "message.sevnworld_heroes.admin_reset": "Pilihan hero %s pemain di-reset.",
    "tooltip.sevnworld_heroes.set": "Set %s",
    "tooltip.sevnworld_heroes.set_count": "Set %s (%s/4 dipakai)",
    "tooltip.sevnworld_heroes.set_bonus": "Bonus set:",
    "tooltip.sevnworld_heroes.pieces": "(%s) bagian",
    "tooltip.sevnworld_heroes.resonance": "Resonance (4 bagian + senjata + hero sama)",
    "tooltip.sevnworld_heroes.cooldown_reduction": "-%s%% cooldown kemampuan",
    "tooltip.sevnworld_heroes.ability": "Kemampuan: %s [%s]",
    "tooltip.sevnworld_heroes.cooldown": "Cooldown %s detik",
    "screen.sevnworld_heroes.select.ability": "Kemampuan senjata: %s",
    "key.categories.sevnworld_heroes": "SevnWorld Heroes",
    "key.sevnworld_heroes.ability": "Kemampuan Senjata Legendary",
    "message.sevnworld_heroes.ability.no_weapon": "Pegang senjata Legendary untuk memakai kemampuannya.",
    "message.sevnworld_heroes.ability.cooldown": "%s siap dalam %s detik",
    "message.sevnworld_heroes.ability.too_weak": "Terlalu lemah untuk Bloodrage.",
    "message.sevnworld_heroes.resonance_on": "Resonance %s aktif!",
    "message.sevnworld_heroes.reward.got": "Hadiah Legendary: %s (%s)",
    "message.sevnworld_heroes.reward.broadcast": "%s memperoleh %s!",
    "message.sevnworld_heroes.rewards.header": "Hadiah Legendary terjamin:",
    "message.sevnworld_heroes.rewards.no_hero": "Pilih hero dulu (/hero). Hadiah yang sudah tercapai akan diberikan saat itu.",
    "message.sevnworld_heroes.rewards.reset": "Klaim hadiah %s pemain di-reset.",
    "piece.sevnworld_heroes.helmet": "Helm",
    "piece.sevnworld_heroes.chestplate": "Chestplate",
    "piece.sevnworld_heroes.leggings": "Leggings",
    "piece.sevnworld_heroes.boots": "Boots",
    "piece.sevnworld_heroes.weapon": "Senjata khas",
    "tooltip.sevnworld_heroes.tier.legendary": "Legendary",
    "tooltip.sevnworld_heroes.tier.awakened": "Awakened",
    "tooltip.sevnworld_heroes.tier.ascended": "Ascended",
    "tooltip.sevnworld_heroes.tier.transcendent": "Transcendent",
}

# Better Combat custom 3-hit weapon combos tailored per hero class
WEAPON_COMBOS = {
    "knight_sword": {
        "attributes": {
            "attack_range": 3.2,
            "two_handed": False,
            "pose": "bettercombat:pose_one_handed_backwards",
            "category": "sword",
            "attacks": [
                {"hitbox": "HORIZONTAL_PLANE", "damage_multiplier": 1.0, "angle": 125, "upswing": 0.25, "animation": "bettercombat:one_handed_slash_horizontal_right", "swing_sound": {"id": "bettercombat:sword_slash"}},
                {"hitbox": "HORIZONTAL_PLANE", "damage_multiplier": 1.05, "angle": 125, "upswing": 0.25, "animation": "bettercombat:one_handed_slash_horizontal_left", "swing_sound": {"id": "bettercombat:sword_slash"}},
                {"hitbox": "FORWARD_BOX", "damage_multiplier": 1.25, "angle": 90, "upswing": 0.3, "animation": "bettercombat:one_handed_stab", "swing_sound": {"id": "bettercombat:sword_slash", "pitch": 0.85}},
            ],
        }
    },
    "berserker_axe": {
        "attributes": {
            "attack_range": 3.4,
            "two_handed": True,
            "pose": "bettercombat:pose_two_handed_heavy",
            "category": "double_axe",
            "attacks": [
                {"hitbox": "HORIZONTAL_PLANE", "damage_multiplier": 1.0, "angle": 155, "upswing": 0.3, "animation": "bettercombat:two_handed_slash_horizontal_right", "swing_sound": {"id": "bettercombat:axe_slash", "pitch": 0.85}},
                {"hitbox": "HORIZONTAL_PLANE", "damage_multiplier": 1.1, "angle": 155, "upswing": 0.3, "animation": "bettercombat:two_handed_slash_horizontal_left", "swing_sound": {"id": "bettercombat:axe_slash", "pitch": 0.9}},
                {"hitbox": "VERTICAL_PLANE", "damage_multiplier": 1.35, "angle": 140, "upswing": 0.35, "animation": "bettercombat:two_handed_slam", "swing_sound": {"id": "bettercombat:double_axe_swing", "pitch": 0.8}},
            ],
        }
    },
    "paladin_hammer": {
        "attributes": {
            "attack_range": 3.3,
            "two_handed": True,
            "pose": "bettercombat:pose_two_handed_heavy",
            "category": "hammer",
            "attacks": [
                {"hitbox": "HORIZONTAL_PLANE", "damage_multiplier": 1.0, "angle": 140, "upswing": 0.32, "animation": "bettercombat:two_handed_slash_horizontal_right", "swing_sound": {"id": "bettercombat:hammer_slam", "pitch": 1.05}},
                {"hitbox": "HORIZONTAL_PLANE", "damage_multiplier": 1.05, "angle": 140, "upswing": 0.32, "animation": "bettercombat:two_handed_slash_horizontal_left", "swing_sound": {"id": "bettercombat:hammer_slam", "pitch": 1.0}},
                {"hitbox": "VERTICAL_PLANE", "damage_multiplier": 1.4, "angle": 130, "upswing": 0.38, "animation": "bettercombat:two_handed_slam", "swing_sound": {"id": "bettercombat:hammer_slam", "pitch": 0.82}},
            ],
        }
    },
    "mage_staff": {
        "attributes": {
            "attack_range": 3.5,
            "two_handed": False,
            "category": "staff",
            "attacks": [
                {"hitbox": "HORIZONTAL_PLANE", "damage_multiplier": 0.95, "angle": 135, "upswing": 0.25, "animation": "bettercombat:one_handed_swipe_horizontal_right", "swing_sound": {"id": "bettercombat:staff_slash"}},
                {"hitbox": "HORIZONTAL_PLANE", "damage_multiplier": 1.0, "angle": 135, "upswing": 0.25, "animation": "bettercombat:one_handed_slash_horizontal_left", "swing_sound": {"id": "bettercombat:staff_slash", "pitch": 1.1}},
                {"hitbox": "FORWARD_BOX", "damage_multiplier": 1.2, "angle": 100, "upswing": 0.28, "animation": "bettercombat:one_handed_stab", "swing_sound": {"id": "bettercombat:staff_slash", "pitch": 1.25}},
            ],
        }
    },
    "druid_staff": {
        "attributes": {
            "attack_range": 3.5,
            "two_handed": True,
            "category": "staff",
            "attacks": [
                {"hitbox": "HORIZONTAL_PLANE", "damage_multiplier": 0.95, "angle": 150, "upswing": 0.25, "animation": "bettercombat:two_handed_slash_horizontal_right", "swing_sound": {"id": "bettercombat:staff_slash", "pitch": 0.95}},
                {"hitbox": "HORIZONTAL_PLANE", "damage_multiplier": 1.05, "angle": 150, "upswing": 0.25, "animation": "bettercombat:two_handed_slash_horizontal_left", "swing_sound": {"id": "bettercombat:staff_slash", "pitch": 1.05}},
                {"hitbox": "VERTICAL_PLANE", "damage_multiplier": 1.2, "angle": 120, "upswing": 0.3, "animation": "bettercombat:two_handed_slam", "swing_sound": {"id": "bettercombat:staff_slash", "pitch": 0.85}},
            ],
        }
    },
    "rogue_dagger": {
        "attributes": {
            "attack_range": 2.6,
            "two_handed": False,
            "category": "dagger",
            "attacks": [
                {"hitbox": "HORIZONTAL_PLANE", "damage_multiplier": 0.95, "angle": 110, "upswing": 0.18, "animation": "bettercombat:one_handed_slash_horizontal_right", "swing_sound": {"id": "bettercombat:dagger_slash"}},
                {"hitbox": "HORIZONTAL_PLANE", "damage_multiplier": 1.0, "angle": 110, "upswing": 0.18, "animation": "bettercombat:one_handed_slash_horizontal_left", "swing_sound": {"id": "bettercombat:dagger_slash", "pitch": 1.15}},
                {"hitbox": "FORWARD_BOX", "damage_multiplier": 1.3, "angle": 85, "upswing": 0.2, "animation": "bettercombat:one_handed_stab", "swing_sound": {"id": "bettercombat:dagger_slash", "pitch": 1.25}},
            ],
        }
    },
}

for hid, name, wsuf, wname, color, passive, desc, wmodel, bc in HEROES:
    sets, resonance, (atype, cd, aname, adesc) = SETS[hid]
    w(f"data/{NS}/{NS}/hero/{hid}.json", {
        "color": color, "passives": [passive], "set_bonuses": sets, "resonance": resonance,
        "ability": {"type": f"{NS}:{atype}", "cooldown": cd, "power": 1.0}})
    lang[f"ability.{NS}.{atype}"] = aname
    lang[f"ability.{NS}.{atype}.desc"] = adesc
    lang[f"hero.{NS}.{hid}"] = name
    lang[f"hero.{NS}.{hid}.desc"] = desc
    for piece, pname in PIECES:
        iid = f"{hid}_{piece}"
        lang[f"item.{NS}.{iid}"] = f"{name} {pname}"
    wid = f"{hid}_{wsuf}"
    lang[f"item.{NS}.{wid}"] = wname
    if wid in WEAPON_COMBOS:
        w(f"data/{NS}/weapon_attributes/{wid}.json", WEAPON_COMBOS[wid])
    elif bc:
        w(f"data/{NS}/weapon_attributes/{wid}.json", {"parent": bc})

for rid, order, trigger, piece, title in REWARDS:
    w(f"data/{NS}/{NS}/reward/{rid}.json", {"order": order, "trigger": trigger, "piece": piece})
    lang[f"reward.{NS}.{rid}"] = title

# Phase 6: Legendary Forge. "tier" is the tier reached; levels are XP levels.
FORGE_TIERS = [
    ("awakened", 1, "minecraft:netherite_ingot", 1, 10),
    ("ascended", 2, "minecraft:nether_star", 1, 20),
    ("transcendent", 3, "minecraft:echo_shard", 8, 30),
]
for name, tier, material, count, levels in FORGE_TIERS:
    w(f"data/{NS}/{NS}/forge_tier/{name}.json", {"tier": tier, "material": material, "count": count, "levels": levels})

w(f"assets/{NS}/blockstates/legendary_forge.json", {"variants": {"": {"model": f"{NS}:block/legendary_forge"}}})
w(f"assets/{NS}/models/block/legendary_forge.json", {
    "parent": "minecraft:block/cube_bottom_top",
    "textures": {"top": "minecraft:block/smithing_table_top", "side": "minecraft:block/gilded_blackstone",
                 "bottom": "minecraft:block/polished_blackstone", "particle": "minecraft:block/gilded_blackstone"}})
w(f"assets/{NS}/models/item/legendary_forge.json", {"parent": f"{NS}:block/legendary_forge"})
w(f"data/{NS}/loot_table/blocks/legendary_forge.json", {
    "type": "minecraft:block",
    "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{NS}:legendary_forge"}],
               "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
w(f"data/{NS}/recipe/legendary_forge.json", {
    "type": "minecraft:crafting_shaped", "category": "misc",
    "pattern": ["GDG", "ISI", "OOO"],
    "key": {"G": {"item": "minecraft:gold_ingot"}, "D": {"item": "minecraft:diamond"},
            "I": {"item": "minecraft:iron_block"}, "S": {"item": "minecraft:smithing_table"},
            "O": {"item": "minecraft:obsidian"}},
    "result": {"id": f"{NS}:legendary_forge", "count": 1}})
w("data/minecraft/tags/block/mineable/pickaxe.json", {"replace": False, "values": [f"{NS}:legendary_forge"]})
w("data/minecraft/tags/block/needs_iron_tool.json", {"replace": False, "values": [f"{NS}:legendary_forge"]})
lang.update({
    f"block.{NS}.legendary_forge": "Legendary Forge",
    f"container.{NS}.legendary_forge": "Legendary Forge",
    f"screen.{NS}.forge.empty": "Taruh equipment Legendary di slot kiri.",
    f"screen.{NS}.forge.cost": "Butuh: %sx %s + %s level",
    f"screen.{NS}.forge.max": "Sudah Transcendent, tier tertinggi.",
    f"screen.{NS}.forge.not_legendary": "Hanya equipment Legendary.",
    f"screen.{NS}.forge.no_recipe": "Upgrade tier ini belum diatur.",
    f"screen.{NS}.forge.need_levels": "Level XP belum cukup.",
    f"screen.{NS}.codex.title": "Legendary Codex",
    f"screen.{NS}.codex.progress": "%s/%s ditemukan",
    f"screen.{NS}.codex.rewards": "Perjalanan",
    f"screen.{NS}.codex.unknown": "??? (belum ditemukan)",
    f"screen.{NS}.codex.resonance": "Resonance:",
    f"screen.{NS}.codex.rewards_note": "Setiap milestone memberi bagian set hero-mu, sekali per pemain. Item legendary bisa diperdagangkan; entri Codex tetap tercatat.",
    f"key.{NS}.codex": "Buka Legendary Codex",
    f"message.{NS}.codex.new": "Entri Codex baru: %s",
})

w(f"assets/{NS}/lang/en_us.json", lang)
print("resources generated:", len(HEROES), "heroes,", len(HEROES) * 5, "items")
