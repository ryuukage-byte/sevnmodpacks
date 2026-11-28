"""Generates the Jurnal Pelaut Patchouli book and the quest advancements.

Run from sevnworld-onboarding-src:  python -I tools/gen_journal.py
"""
import json
import os
import shutil


def w(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


Q = "sevnworld:quest/"

# --------------------------------------------------------------------------
# Quests (advancements). Two tabs:
#   "Jalan Pelaut"    (quest/root)      main story, one chain through all five pillars
#   "Catatan Samping" (quest/side_root) side quests, one branch per pillar
#
# Worldgen-proof rule: every location quest has at least one alternative that does not depend
# on one specific structure or biome, and every structure/biome/entity from another mod is
# listed with "required": false inside a tag, so a missing mod or an unusual world (other
# preset, other worldgen mods, superflat) never blocks the main story.
# Quest ids from the first version are kept so existing progress carries over.
# --------------------------------------------------------------------------
ADV = "data/sevnworld/advancement/quest/"
shutil.rmtree(ADV, ignore_errors=True)  # regenerate cleanly; ids below are the full set


def adv(name, parent, icon, title, desc, criteria, frame="task", reward="small", xp=25,
        any_of=False, background=None):
    a = {
        "display": {
            "icon": {"id": icon},
            "title": {"text": title},
            "description": {"text": desc},
            "frame": frame,
            "show_toast": True,
            "announce_to_chat": True,
            "hidden": False,
        },
        "criteria": criteria,
        "rewards": {"experience": xp},
    }
    if any_of:  # complete when ANY criterion is met (default is all of them)
        a["requirements"] = [list(criteria.keys())]
    if parent:
        a["parent"] = Q + parent
    else:
        a["display"]["background"] = background or "minecraft:textures/block/prismarine_bricks.png"
        a["display"]["show_toast"] = False
        a["display"]["announce_to_chat"] = False
    if reward:
        a["rewards"]["function"] = "sevnworld:rewards/" + reward
    w(ADV + name + ".json", a)


def tag(kind, name, values):
    """Tag whose entries from other mods are optional, so a missing mod never breaks loading."""
    vals = [v if v.startswith("#") or v.startswith("minecraft:") else {"id": v, "required": False}
            for v in values]
    # Tag references to other mods' tags must be optional too.
    vals = [{"id": v, "required": False} if isinstance(v, str) and v.startswith("#") and not v.startswith("#minecraft:")
            else v for v in vals]
    w(f"data/sevnworld/tags/{kind}/{name}.json", {"replace": False, "values": vals})


# Location quests only count after MCA Destiny has placed the player
# (sevnworld:onboarding/arrived), not at the world spawn they briefly load into.
ARRIVED = {"condition": "minecraft:entity_properties", "entity": "this", "predicate": {
    "type_specific": {"type": "minecraft:player",
                      "advancements": {"sevnworld:onboarding/arrived": True}}}}


def loc(pred):
    return {"trigger": "minecraft:location", "conditions": {"player": [
        ARRIVED, {"condition": "minecraft:entity_properties", "entity": "this", "predicate": pred}]}}


def has(item_or_tag):
    return {"trigger": "minecraft:inventory_changed", "conditions": {"items": [{"items": item_or_tag}]}}


def done(adv_id):
    """True once another mod's advancement is done (checked on tick, cheap)."""
    return {"trigger": "minecraft:tick", "conditions": {"player": [{
        "condition": "minecraft:entity_properties", "entity": "this",
        "predicate": {"type_specific": {"type": "minecraft:player", "advancements": {adv_id: True}}}}]}}


def killed(entity):
    return {"trigger": "minecraft:player_killed_entity", "conditions": {"entity": [
        {"condition": "minecraft:entity_properties", "entity": "this", "predicate": {"type": entity}}]}}


def by_mod():
    """Completed from Java by the SevnWorld Legendary Heroes mod (QuestHooks)."""
    return {"c": {"trigger": "minecraft:impossible"}}


def one(c):
    return {"c": c}


DIM = lambda d: {"trigger": "minecraft:changed_dimension", "conditions": {"to": d}}
RIDING = {"vehicle": {}}  # any vehicle

# --- Tags used by the quests ----------------------------------------------------------------
# CTOV ships its villages as structure TAGS (#ctov:village_beach), not as structure ids.
tag("worldgen/structure", "beach_villages", ["#ctov:village_beach"])
tag("worldgen/structure", "settlements", ["#minecraft:village", "#ctov:village"])
# Big towns: Luki's Grand Capitals rebuilds the vanilla villages (#minecraft:village); CTOV adds
# large and fortified ones.
tag("worldgen/structure", "towns", ["#minecraft:village", "#ctov:large_village", "#ctov:village_plains_fortified",
                                    "#ctov:village_mesa_fortified", "#ctov:village_swamp_fortified",
                                    "#ctov:village_taiga_fortified"])
# Terralith has a #terralith:skylands tag; the plain "terralith:skylands" biome does not exist.
tag("worldgen/biome", "sky_islands", ["#terralith:skylands", "terralith:skylands_spring", "terralith:skylands_summer",
                                     "terralith:skylands_autumn", "terralith:skylands_winter"])
tag("entity_type", "dragons", ["#bookofdragons:dragons", "#wyrmroost:dragons"])
tag("item", "carts", [f"astikorcartsredux:{wood}_{kind}" for wood in
                      ["oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "bamboo",
                       "crimson", "warped"]
                      for kind in ["supply_cart", "animal_cart", "hand_cart"]])
tag("item", "knives", ["#c:tools/knife", "#farmersdelight:tools/knives"])
tag("item", "meals", ["#farmersdelight:meals"])

# ============================== MAIN STORY: Jalan Pelaut ======================================
adv("root", None, "minecraft:compass", "Jalan Pelaut",
    "Kisah utamamu di Kepulauan SevnWorld. Buka Jurnal Pelaut di tasmu.",
    one({"trigger": "minecraft:tick"}), reward=None, xp=0)

# Bab I: Tiba di pulau
adv("t_kayu", "root", "minecraft:oak_log", "I. Kayu Pertama", "Tebang pohon dan kumpulkan kayu.",
    one(has("#minecraft:logs")))
adv("t_meja", "t_kayu", "minecraft:crafting_table", "I. Meja Kerja", "Buat meja kerja.",
    one(has("minecraft:crafting_table")))

# Bab II: Legenda dipilih
adv("m_hero", "t_meja", "minecraft:nether_star", "II. Jiwa Legenda",
    "Pilih hero legenda-mu (ketik /hero kalau layarnya tertutup).", by_mod(), frame="goal", reward="big", xp=50)

# Bab III: Berlayar
adv("first_paddle", "m_hero", "minecraft:oak_boat", "III. Mendayung Pertama",
    "Naiki perahu atau kendaraan apa pun.",
    {"perahu": loc({"vehicle": {"type": "#sevnworld:boats"}}), "kendaraan": loc(RIDING)}, any_of=True)
adv("beach_village", "first_paddle", "minecraft:bell", "III. Pelabuhan Pertama",
    "Temukan pemukiman mana saja, atau berdagang dengan penduduk.",
    {"pantai": loc({"location": {"structures": "#sevnworld:beach_villages"}}),
     "pemukiman": loc({"location": {"structures": "#sevnworld:settlements"}}),
     "dagang": {"trigger": "minecraft:villager_trade"}}, any_of=True)
adv("own_ship", "beach_village", "smallships:oak_cog", "III. Kapal Sendiri", "Dapatkan kapal dari Small Ships.",
    one(has("#smallships:ships")))
adv("captain", "own_ship", "minecraft:white_banner", "III. Nakhoda", "Kemudikan kapal Small Ships.",
    one(loc({"vehicle": {"type": "#sevnworld:small_ships"}})), frame="goal", reward="big", xp=50)

# Bab IV: Legenda bangkit (mirrors the guaranteed hero rewards)
adv("m_diamond", "captain", "minecraft:diamond", "IV. Berlian Pertama",
    "Temukan berlian. Hadiah: Boots legendary set hero-mu.", one(has("minecraft:diamond")))
adv("m_nether", "m_diamond", "minecraft:obsidian", "IV. Menembus Nether",
    "Masuk ke Nether. Hadiah: Helm legendary.", one(DIM("minecraft:the_nether")))
adv("m_forge", "m_nether", "sevnworld_heroes:legendary_forge", "IV. Legendary Forge",
    "Buat Legendary Forge untuk meng-upgrade equipment.", one(has("sevnworld_heroes:legendary_forge")))
adv("m_guardian", "m_forge", "minecraft:prismarine_crystals", "IV. Penguasa Monumen Laut",
    "Kalahkan Elder Guardian di monumen laut. Hadiah: senjata khas hero-mu.",
    one(killed("minecraft:elder_guardian")), frame="goal", reward="big", xp=75)

# Bab V: Penakluk
adv("m_wither", "m_guardian", "minecraft:wither_skeleton_skull", "V. Penakluk Wither",
    "Kalahkan Wither. Hadiah: Leggings legendary.", one(killed("minecraft:wither")),
    frame="goal", reward="big", xp=100)
adv("m_dragon", "m_wither", "minecraft:dragon_head", "V. Pembebas End",
    "Kalahkan Ender Dragon. Hadiah: Chestplate legendary.", one(killed("minecraft:ender_dragon")),
    frame="challenge", reward="big", xp=150)

# Bab VI: Legenda abadi
adv("m_transcendent", "m_dragon", "minecraft:echo_shard", "VI. Transcendent",
    "Upgrade satu equipment legendary sampai tier Transcendent di Legendary Forge.", by_mod(),
    frame="challenge", reward="big", xp=150)
adv("abyss", "m_transcendent", "minecraft:prismarine_shard", "VI. Legenda Laut Dalam",
    "Turun ke Abyss dengan kapal selam, atau menyelam ke dasar laut dalam (di bawah Y 25). "
    "Akhir kisah utama, awal legenda barumu.",
    {"abyss": DIM("create_abyss:abyss"),
     "dasar_laut": loc({"location": {"biomes": "#minecraft:is_deep_ocean", "position": {"y": {"max": 25}},
                                     "fluid": {"fluids": "#minecraft:water"}}})},
    frame="challenge", reward="big", xp=200, any_of=True)

# ============================== SIDE QUESTS: Catatan Samping ==================================
adv("side_root", None, "minecraft:writable_book", "Catatan Samping",
    "Quest sampingan untuk setiap sisi kehidupan di kepulauan. Kerjakan kapan saja.",
    one({"trigger": "minecraft:tick"}), reward=None, xp=0, background="minecraft:textures/block/oak_planks.png")

# Bertahan hidup
adv("t_alat", "side_root", "minecraft:stone_pickaxe", "Alat Batu", "Buat beliung batu.",
    one(has("minecraft:stone_pickaxe")))
adv("t_makan", "side_root", "minecraft:cooked_cod", "Perut Kenyang", "Makan sesuatu.",
    one({"trigger": "minecraft:consume_item"}))
adv("t_tidur", "t_alat", "minecraft:red_bed", "Malam Pertama", "Tidur di kasur atau kantong tidur.",
    one({"trigger": "minecraft:slept_in_bed"}), frame="goal", reward="big", xp=50)

# Pelayaran
adv("deep_water", "side_root", "minecraft:heart_of_the_sea", "Laut Lepas",
    "Berlayar di laut dalam atau samudra mana pun.",
    {"dalam": loc({"location": {"biomes": "#minecraft:is_deep_ocean"}}),
     "samudra": loc({"location": {"biomes": "#minecraft:is_ocean"}, **RIDING})}, any_of=True)
adv("s_cart", "deep_water", "astikorcartsredux:oak_supply_cart", "Jalur Darat", "Buat kereta tarik AstikorCarts.",
    one(has("#sevnworld:carts")))
adv("s_submarine", "deep_water", "create_submarine:submarine_propeller", "Baling-baling Laut",
    "Buat baling-baling kapal selam (Create Deep Seas).", one(has("create_submarine:submarine_propeller")))
adv("sky_realm", "s_submarine", "minecraft:feather", "Langit Tinggi",
    "Capai kepulauan langit, atau terbang di atas ketinggian 200 dengan kendaraan.",
    {"skylands": loc({"location": {"biomes": "#sevnworld:sky_islands"}}),
     "tinggi": loc({"location": {"position": {"y": {"min": 200}}}, **RIDING})},
    frame="challenge", reward="big", xp=100, any_of=True)

# Legenda Hero
adv("s_ability", "side_root", "minecraft:blaze_powder", "Kekuatan Pertama",
    "Pakai kemampuan senjata legendary (tombol N).", by_mod())
adv("s_awakened", "s_ability", "minecraft:netherite_ingot", "Terbangun",
    "Upgrade equipment legendary ke tier Awakened.", by_mod())
adv("s_resonance", "s_awakened", "minecraft:amethyst_shard", "Resonance",
    "Pakai 4 bagian set, pegang senjata khas, dan jadilah hero yang sama.", by_mod(),
    frame="goal", reward="big", xp=75)

# Desa yang Hidup
adv("s_friend", "side_root", "minecraft:poppy", "Kenalan Baru",
    "Berteman dengan penduduk desa (MCA) atau berdagang dengannya.",
    {"teman": done("mca:friend"), "dagang": {"trigger": "minecraft:villager_trade"}}, any_of=True)
adv("capital", "s_friend", "minecraft:bell", "Kota Besar", "Kunjungi kota besar atau desa berbenteng.",
    {"kota": loc({"location": {"structures": "#sevnworld:towns"}}), "pemimpin": done("mca:merchant")},
    frame="goal", reward="big", xp=50, any_of=True)
adv("s_marriage", "s_friend", "minecraft:golden_apple", "Rumah di Pelabuhan", "Menikah dengan penduduk desa (MCA).",
    one(done("mca:marriage")), frame="goal", reward="big", xp=75)

# Alam Liar & Naga
adv("s_tame", "side_root", "minecraft:bone", "Teman Setia", "Jinakkan hewan apa saja.",
    one({"trigger": "minecraft:tame_animal"}))
adv("s_dragon", "s_tame", "minecraft:dragon_egg", "Penunggang Naga",
    "Tunggangi seekor naga (Book of Dragons atau Wyrmroost).",
    one(loc({"vehicle": {"type": "#sevnworld:dragons"}})), frame="challenge", reward="big", xp=100)

# Dapur & Ladang
adv("s_knife", "side_root", "farmersdelight:flint_knife", "Pisau Dapur", "Buat pisau Farmer's Delight.",
    one(has("#sevnworld:knives")))
adv("s_pot", "s_knife", "farmersdelight:cooking_pot", "Panci Masak", "Buat panci masak.",
    one(has("farmersdelight:cooking_pot")))
adv("s_meal", "s_pot", "farmersdelight:beef_stew", "Hidangan Pelaut", "Makan satu hidangan masakan Farmer's Delight.",
    one({"trigger": "minecraft:consume_item", "conditions": {"item": {"items": "#sevnworld:meals"}}}),
    frame="goal", reward="big", xp=50)

# --------------------------------------------------------------------------
# Patchouli book "Jurnal Pelaut"
# --------------------------------------------------------------------------
w("data/sevnworld/patchouli_books/jurnal/book.json", {
    "name": "Jurnal Pelaut",
    "landing_text": "Jurnal ini mencatat perjalananmu di Kepulauan SevnWorld.$(br2)"
                    "Bab baru akan $(l)terbuka sendiri$() saat kamu menyelesaikan quest di tab "
                    "$(l)Jalan Pelaut$() (kisah utama) dan $(l)Catatan Samping$() "
                    "(tekan $(k:key.advancements)).",
    "use_resource_pack": True,
    "advancements_tab": Q + "root",
    "show_progress": True,
    "show_toasts": True,
    "creative_tab": "minecraft:tools_and_utilities",
    "book_texture": "patchouli:textures/gui/book_brown.png",
    "model": "patchouli:book_brown",
    "i18n": False,
})

B = "assets/sevnworld/patchouli_books/jurnal/en_us/"
shutil.rmtree(B, ignore_errors=True)

CATS = [
    ("dasar", "Pengetahuan Dasar", "Hal yang perlu diketahui setiap pendatang baru.", "minecraft:compass"),
    ("tutorial", "Catatan Tutorial", "Langkah pertama bertahan hidup di pulau.", "minecraft:crafting_table"),
    ("legenda", "Legenda Hero", "Hero, equipment legendary, Forge, dan Codex.", "minecraft:nether_star"),
    ("laut", "Laut & Kapal", "Semua tentang berlayar di antara pulau.", "minecraft:oak_boat"),
    ("pemukiman", "Pulau & Pemukiman", "Desa, pelabuhan, dan penduduknya.", "minecraft:bell"),
    ("alam", "Alam Liar & Naga", "Hewan, musim, dan naga kepulauan.", "minecraft:bone"),
    ("dapur", "Dapur & Ladang", "Bertani mengikuti musim dan memasak.", "farmersdelight:cooking_pot"),
    ("cakrawala", "Langit & Laut Dalam", "Wilayah untuk pelaut berpengalaman.", "minecraft:feather"),
]
for i, (cid, name, desc, icon) in enumerate(CATS):
    w(B + "categories/" + cid + ".json", {"name": name, "description": desc, "icon": icon, "sortnum": i})


def T(text, title=None):
    p = {"type": "patchouli:text", "text": text}
    if title:
        p["title"] = title
    return p


def S(item, text, title=None):
    p = {"type": "patchouli:spotlight", "item": item, "text": text}
    if title:
        p["title"] = title
    return p


def entry(cat, eid, name, icon, pages, lock=None, sort=0):
    e = {"name": name, "icon": icon, "category": "sevnworld:" + cat, "sortnum": sort, "pages": pages}
    if lock:
        e["advancement"] = Q + lock
    w(B + "entries/" + cat + "/" + eid + ".json", e)


# Pengetahuan Dasar (always open)
entry("dasar", "selamat_datang", "Selamat Datang", "minecraft:filled_map", [
    T("SevnWorld adalah $(l)kepulauan$(). Daratan terpecah menjadi banyak pulau yang dipisahkan laut, "
      "jadi perahu dan kapal adalah alat utama untuk menjelajah.$(br2)"
      "Setiap quest yang kamu selesaikan membuka bab baru di jurnal ini.", "Kepulauan SevnWorld"),
    T("$(l)Kisah utama$() (tab Jalan Pelaut):$(li)I. Tiba di pulau$(li)II. Memilih hero legenda"
      "$(li)III. Berlayar dan menjadi nakhoda$(li)IV-V. Mengumpulkan set legendary dari boss$(li)VI. Transcendent "
      "dan laut terdalam$(br2)$(l)Catatan Samping$() berisi quest bebas untuk setiap sisi kehidupan.", "Tujuan"),
], sort=0)
entry("dasar", "peta", "Peta & Waypoint", "minecraft:map", [
    T("Tekan $(k:key.diorama.open_map) untuk membuka $(l)peta Diorama$(). Wilayah sekitar spawn digambar "
      "otomatis, jadi bentuk pulau di sekitarmu terlihat sejak awal.$(br2)"
      "Tekan $(k:key.diorama.new_waypoint) untuk menandai lokasi dan $(k:key.diorama.waypoints) "
      "untuk daftar waypoint.", "Peta Kepulauan"),
    T("Tips:$(li)Tandai pulau rumahmu sebelum berlayar jauh.$(li)Tandai setiap desa pantai; nanti menjadi "
      "pelabuhan.$(li)Peta bisa di-export menjadi gambar dari menu Diorama."),
], sort=1)
entry("dasar", "kompas", "Kompas Penjelajah", "explorerscompass:explorerscompass", [
    S("explorerscompass:explorerscompass", "Klik kanan untuk memilih $(l)struktur$() (desa pantai, kota besar, "
      "reruntuhan, monumen laut). Jarum menunjuk ke yang terdekat.", "Explorer's Compass"),
    S("naturescompass:naturescompass", "Klik kanan untuk memilih $(l)biome$(). Gunakan untuk mencari pulau "
      "dengan sumber daya tertentu.", "Nature's Compass"),
], sort=2)
entry("dasar", "bertahan", "Bertahan Hidup", "minecraft:bread", [
    T("$(li)Farmer's Delight menambah banyak resep; masak bahan mentah agar lebih mengenyangkan."
      "$(li)Jika mati, barangmu tersimpan di $(l)batu nisan$() di lokasi kematian."
      "$(li)Musim berganti (Serene Seasons); tanaman tertentu hanya tumbuh di musim tertentu.",
      "Dasar Bertahan Hidup"),
], sort=3)

# Catatan Tutorial (each unlocked by its quest)
TUT = [
    ("t_kayu", "Kayu Pertama", "minecraft:oak_log",
     "Kayu adalah bahan untuk hampir semua hal: meja kerja, alat, perahu, bahkan kapal.$(br2)"
     "Kumpulkan lebih banyak dari yang kamu kira perlu; pulau kecil cepat kehabisan pohon."),
    ("t_meja", "Meja Kerja", "minecraft:crafting_table",
     "Dengan meja kerja kamu bisa membuat alat dan perahu.$(br2)Resep perahu: 5 papan kayu berbentuk huruf U. "
     "Simpan satu cadangan di tas."),
    ("t_alat", "Alat Batu", "minecraft:stone_pickaxe",
     "Beliung batu membuka akses ke bijih besi. Besi dibutuhkan untuk banyak resep kapal dan mesin Create."),
    ("t_makan", "Perut Kenyang", "minecraft:cooked_cod",
     "Ikan mudah didapat di kepulauan. Pancing dari pantai atau dari atas perahu."),
    ("t_tidur", "Malam Pertama", "minecraft:red_bed",
     "Tidur melewatkan malam dan menyetel titik respawn. Sebelum berlayar jauh, bawa kantong tidur (Comforts)."),
]
for i, (eid, name, icon, text) in enumerate(TUT):
    entry("tutorial", eid, name, icon, [T(text, name)], lock=eid, sort=i)

# Legenda Hero
entry("legenda", "hero", "Jiwa Legenda", "minecraft:nether_star", [
    T("Setiap pelaut membawa jiwa satu dari $(l)7 hero$(): Knight, Mage, Rogue, Ranger, Paladin, Berserker, "
      "Druid.$(br2)Pilihan ini permanen dan memberi bonus pasif. Ketik $(l)/hero$() untuk melihat hero-mu.",
      "Tujuh Hero"),
    T("Equipment legendary datang dari $(l)perjalanan$(): berlian, Nether, Elder Guardian, Wither, Ender Dragon."
      "$(br2)Kamu selalu menerima bagian set hero-mu sendiri. Lihat $(l)/hero rewards$()."),
], lock="m_hero", sort=0)
entry("legenda", "kemampuan", "Kemampuan & Set", "minecraft:blaze_powder", [
    T("Pegang senjata legendary dan tekan $(k:key.sevnworld_heroes.ability) untuk memakai kemampuannya.$(br2)"
      "Memakai 2, 3, dan 4 bagian set memberi bonus bertingkat. Set lengkap, senjata khas, dan hero yang sama "
      "membangkitkan $(l)Resonance$().", "Kemampuan & Set"),
], lock="m_hero", sort=1)
entry("legenda", "forge", "Legendary Forge", "sevnworld_heroes:legendary_forge", [
    T("Forge meng-upgrade equipment: Legendary, Awakened, Ascended, Transcendent.$(br2)"
      "Bahan: Netherite Ingot, Nether Star, lalu 8 Echo Shard, ditambah level XP.", "Legendary Forge"),
], lock="m_forge", sort=2)
entry("legenda", "codex", "Codex", "minecraft:book", [
    T("Tekan $(k:key.sevnworld_heroes.codex) untuk membuka $(l)Legendary Codex$(): semua hero, item yang sudah "
      "kamu temukan, dan perjalanan hadiahmu.", "Legendary Codex"),
], lock="m_hero", sort=3)

# Laut & Kapal
entry("laut", "perahu", "Perahu", "minecraft:oak_boat", [
    T("Perahu adalah kendaraan Tier 1: cepat dan murah, tetapi tidak bisa membawa banyak barang.$(br2)"
      "Seberangi selat pada siang hari agar daratan mudah terlihat.", "Tier 1: Perahu"),
], lock="first_paddle", sort=0)
entry("laut", "laut_dalam", "Laut Lepas", "minecraft:heart_of_the_sea", [
    T("Laut dalam lebih gelap dan berbahaya. Di bawahnya ada reruntuhan dan $(l)monumen laut$() tempat Elder "
      "Guardian tinggal.$(br2)Kelak, kapal selam Create: Deep Seas bisa membawamu ke dimensi $(l)Abyss$().",
      "Laut Lepas"),
], lock="deep_water", sort=1)
entry("laut", "small_ships", "Kapal Sendiri", "smallships:oak_cog", [
    S("smallships:oak_cog", "Kapal Small Ships punya layar, inventaris, dan bisa dipasangi meriam.$(br2)"
      "Kembangkan layar untuk melaju.", "Small Ships"),
    T("Jenis kapal:$(li)$(l)Cog$(): kapal dagang serbaguna$(li)$(l)Drakkar$(): cepat"
      "$(li)$(l)Galley$(): bisa didayung$(li)$(l)Brigg$(): kapal perang besar"),
], lock="own_ship", sort=2)
entry("laut", "nakhoda", "Nakhoda", "minecraft:white_banner", [
    T("Kamu kini seorang nakhoda. Tandai posisi kapalmu di peta sebelum meninggalkannya.$(br2)"
      "Dari sini, kisah utama berlanjut ke $(l)berlian, Nether, dan monumen laut$().", "Nakhoda"),
], lock="captain", sort=3)
entry("laut", "kereta", "Jalur Darat", "astikorcartsredux:oak_supply_cart", [
    T("Kereta AstikorCarts ditarik kuda atau hewan lain. Tekan tombol aksi Astikor di dekat hewan untuk "
      "memasangnya.", "Kereta Tarik"),
], lock="s_cart", sort=4)

# Pulau & Pemukiman
entry("pemukiman", "desa_pantai", "Desa Pelabuhan", "minecraft:fishing_rod", [
    T("Desa pantai adalah calon $(l)pelabuhan$(). Penduduknya (MCA) bisa diajak bicara, berdagang, bahkan "
      "menikah.$(br2)Klik kanan penduduk untuk berinteraksi. Mereka mengingat perlakuanmu.", "Desa Pelabuhan"),
], lock="beach_village", sort=0)
entry("pemukiman", "kota_besar", "Kota Besar", "minecraft:bell", [
    T("Kota besar dan desa berbenteng punya pasar dan banyak profesi. Tempat terbaik menjual hasil pelayaran. "
      "Gunakan Explorer's Compass untuk menemukannya.", "Kota Besar"),
], lock="capital", sort=1)

# Alam Liar & Naga
entry("alam", "musim", "Musim", "minecraft:wheat", [
    T("Kepulauan punya $(l)empat musim$() (Serene Seasons). Tanaman tumbuh di musim tertentu; musim dingin "
      "membekukan air dangkal.", "Musim"),
], sort=0)
entry("alam", "naga", "Naga", "minecraft:dragon_egg", [
    T("Dua jenis naga hidup di dunia ini: naga $(l)Book of Dragons$() dan $(l)Wyrmroost$(). Banyak yang bisa "
      "dijinakkan dan ditunggangi; bawa makanan kesukaannya dan bersabarlah.", "Naga"),
], lock="s_tame", sort=1)

# Dapur & Ladang
entry("dapur", "memasak", "Memasak", "farmersdelight:cooking_pot", [
    T("Buat $(l)pisau$() untuk memotong bahan, lalu $(l)panci masak$() di atas api untuk membuat hidangan.$(br2)"
      "Hidangan memberi efek kenyang yang lebih lama. Dengan Hands-On Delight kamu memasak langsung di dunia.",
      "Dapur Pelaut"),
], sort=0)

# Langit & Laut Dalam
entry("cakrawala", "aeronautics", "Merakit Kendaraan", "create:cogwheel", [
    T("Dengan $(l)Create$() dan $(l)Create Aeronautics$() kamu bisa merakit balon udara, kapal udara, dan "
      "kendaraan darat.$(br2)Tahan W saat melihat item Create untuk membuka tutorial Ponder.", "Create Aeronautics"),
], lock="captain", sort=0)
entry("cakrawala", "sky_realm", "Langit Tinggi", "minecraft:feather", [
    T("Kepulauan langit melayang jauh di atas laut. Hanya bisa dicapai dengan kendaraan udara.", "Langit Tinggi"),
], lock="sky_realm", sort=1)
entry("cakrawala", "abyss", "Laut Terdalam", "minecraft:prismarine_shard", [
    T("Abyss adalah dunia laut dalam yang gelap. Periksa kondisi lambung kapal selam sebelum menyelam.",
      "Abyss"),
], lock="abyss", sort=2)

print("journal + quests generated")
