"""Generates the Jurnal Pelaut Patchouli book and the quest advancements.

Run from sevnworld-onboarding-src:  python -I tools/gen_journal.py
"""
import json
import os


def w(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


Q = "sevnworld:quest/"

# --------------------------------------------------------------------------
# Quests (advancements). Tab "Jalan Pelaut".
# --------------------------------------------------------------------------
ADV = "data/sevnworld/advancement/quest/"


def adv(name, parent, icon, title, desc, criteria, frame="task", reward="small", xp=25):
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
    if parent:
        a["parent"] = Q + parent
    else:
        a["display"]["background"] = "minecraft:textures/block/prismarine_bricks.png"
        a["display"]["show_toast"] = False
        a["display"]["announce_to_chat"] = False
    if reward:
        a["rewards"]["function"] = "sevnworld:rewards/" + reward
    w(ADV + name + ".json", a)


# Location quests only count after MCA Destiny has placed the player
# (sevnworld:onboarding/arrived), not at the world spawn they briefly load into.
ARRIVED = {"condition": "minecraft:entity_properties", "entity": "this", "predicate": {
    "type_specific": {"type": "minecraft:player",
                      "advancements": {"sevnworld:onboarding/arrived": True}}}}


def loc(pred):
    return {"c": {"trigger": "minecraft:location", "conditions": {"player": [
        ARRIVED,
        {"condition": "minecraft:entity_properties", "entity": "this", "predicate": pred}]}}}


def has(item_or_tag):
    return {"c": {"trigger": "minecraft:inventory_changed",
                  "conditions": {"items": [{"items": item_or_tag}]}}}


adv("root", None, "minecraft:compass", "Jalan Pelaut",
    "Perjalananmu di Kepulauan SevnWorld dimulai. Buka Jurnal Pelaut di tasmu.",
    {"c": {"trigger": "minecraft:tick"}}, reward=None, xp=0)

# Tutorial chain
adv("t_kayu", "root", "minecraft:oak_log", "Kayu Pertama", "Tebang pohon dan kumpulkan kayu.", has("#minecraft:logs"))
adv("t_meja", "t_kayu", "minecraft:crafting_table", "Meja Kerja", "Buat meja kerja.", has("minecraft:crafting_table"))
adv("t_alat", "t_meja", "minecraft:stone_pickaxe", "Alat Batu", "Buat beliung batu.", has("minecraft:stone_pickaxe"))
adv("t_makan", "t_meja", "minecraft:cooked_cod", "Perut Kenyang", "Makan sesuatu.",
    {"c": {"trigger": "minecraft:consume_item"}})
adv("t_tidur", "t_alat", "minecraft:red_bed", "Malam Pertama", "Tidur di kasur atau kantong tidur.",
    {"c": {"trigger": "minecraft:slept_in_bed"}}, frame="goal", reward="big", xp=50)

# Sailing chain
adv("first_paddle", "t_meja", "minecraft:oak_boat", "Mendayung Pertama", "Naiki perahu dan tinggalkan pantai.",
    loc({"vehicle": {"type": "#sevnworld:boats"}}))
adv("deep_water", "first_paddle", "minecraft:heart_of_the_sea", "Laut Dalam", "Berlayar di atas laut dalam.",
    loc({"location": {"biomes": "#minecraft:is_deep_ocean"}}))
adv("beach_village", "first_paddle", "minecraft:fishing_rod", "Pelabuhan Pertama",
    "Temukan desa pantai, calon pelabuhan pertamamu.", loc({"location": {"structures": "ctov:village_beach"}}))
adv("capital", "beach_village", "minecraft:bell", "Kota Besar", "Kunjungi kota besar di dataran.",
    loc({"location": {"structures": "minecraft:village_plains"}}), frame="goal", reward="big", xp=50)
adv("own_ship", "first_paddle", "smallships:oak_cog", "Kapal Sendiri", "Dapatkan kapal dari Small Ships.",
    has("#smallships:ships"))
adv("captain", "own_ship", "minecraft:white_banner", "Nakhoda", "Kemudikan kapal Small Ships di laut terbuka.",
    loc({"vehicle": {"type": "#sevnworld:small_ships"}}), frame="goal", reward="big", xp=50)
adv("sky_realm", "captain", "minecraft:feather", "Sky Realm", "Capai kepulauan langit (Skylands).",
    loc({"location": {"biomes": ["terralith:skylands", "terralith:skylands_spring", "terralith:skylands_summer",
                                 "terralith:skylands_autumn", "terralith:skylands_winter"]}}),
    frame="challenge", reward="big", xp=100)
adv("abyss", "captain", "minecraft:prismarine_shard", "Menuju Abyss", "Turun ke dimensi Abyss dengan kapal selam.",
    {"c": {"trigger": "minecraft:changed_dimension", "conditions": {"to": "create_abyss:abyss"}}},
    frame="challenge", reward="big", xp=100)

# --------------------------------------------------------------------------
# Patchouli book "Jurnal Pelaut"
# --------------------------------------------------------------------------
w("data/sevnworld/patchouli_books/jurnal/book.json", {
    "name": "Jurnal Pelaut",
    "landing_text": "Jurnal ini mencatat perjalananmu di Kepulauan SevnWorld.$(br2)"
                    "Bab baru akan $(l)terbuka sendiri$() saat kamu menyelesaikan quest di tab "
                    "$(l)Jalan Pelaut$() (tekan $(k:key.advancements)).",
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

CATS = [
    ("dasar", "Pengetahuan Dasar", "Hal yang perlu diketahui setiap pendatang baru.", "minecraft:compass", None),
    ("tutorial", "Catatan Tutorial", "Langkah pertama bertahan hidup di pulau.", "minecraft:crafting_table", None),
    ("laut", "Laut & Kapal", "Semua tentang berlayar di antara pulau.", "minecraft:oak_boat", "first_paddle"),
    ("pemukiman", "Pulau & Pemukiman", "Desa, pelabuhan, dan penduduknya.", "minecraft:bell", "beach_village"),
    ("cakrawala", "Langit & Laut Dalam", "Wilayah untuk pelaut berpengalaman.", "minecraft:feather", "captain"),
]
for i, (cid, name, desc, icon, _lock) in enumerate(CATS):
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
    T("Tujuan awalmu:$(li)Bertahan hidup di pulau pertama$(li)Membuat perahu dan menyeberang"
      "$(li)Menemukan desa pelabuhan$(li)Memiliki kapal sendiri$(br2)Dari sana, langit dan laut dalam menunggu.",
      "Tujuan"),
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
      "reruntuhan). Jarum menunjuk ke yang terdekat.", "Explorer's Compass"),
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

# Laut & Kapal
entry("laut", "perahu", "Perahu", "minecraft:oak_boat", [
    T("Perahu adalah kendaraan Tier 1: cepat dan murah, tetapi tidak bisa membawa banyak barang.$(br2)"
      "Seberangi selat pada siang hari agar daratan mudah terlihat.", "Tier 1: Perahu"),
], lock="first_paddle", sort=0)
entry("laut", "laut_dalam", "Laut Dalam", "minecraft:heart_of_the_sea", [
    T("Laut dalam lebih gelap dan berbahaya. Di bawahnya ada reruntuhan dan monumen.$(br2)"
      "Kelak, kapal selam Create: Deep Seas bisa membawamu ke dimensi $(l)Abyss$().", "Laut Dalam"),
], lock="deep_water", sort=1)
entry("laut", "small_ships", "Kapal Sendiri", "smallships:oak_cog", [
    S("smallships:oak_cog", "Kapal Small Ships punya layar, inventaris, dan bisa dipasangi meriam.$(br2)"
      "Kembangkan layar untuk melaju.", "Small Ships"),
    T("Jenis kapal:$(li)$(l)Cog$(): kapal dagang serbaguna$(li)$(l)Drakkar$(): cepat"
      "$(li)$(l)Galley$(): bisa didayung$(li)$(l)Brigg$(): kapal perang besar"),
], lock="own_ship", sort=2)
entry("laut", "nakhoda", "Nakhoda", "minecraft:white_banner", [
    T("Kamu kini seorang nakhoda. Kelak, kapal terdaftar akan punya identitas, pemilik, dan kondisi sendiri "
      "(sistem SWTS).$(br2)Untuk sekarang: tandai posisi kapalmu di peta sebelum meninggalkannya.", "Nakhoda"),
], lock="captain", sort=3)

# Pulau & Pemukiman
entry("pemukiman", "desa_pantai", "Desa Pelabuhan", "minecraft:fishing_rod", [
    T("Desa pantai adalah calon $(l)pelabuhan$(). Penduduknya (MCA) bisa diajak bicara, berdagang, bahkan "
      "menikah.$(br2)Klik kanan penduduk untuk berinteraksi. Mereka mengingat perlakuanmu.", "Desa Pelabuhan"),
], lock="beach_village", sort=0)
entry("pemukiman", "kota_besar", "Kota Besar", "minecraft:bell", [
    T("Kota besar di dataran punya pasar dan banyak profesi. Tempat terbaik menjual hasil pelayaran.", "Kota Besar"),
], lock="capital", sort=1)

# Langit & Laut Dalam
entry("cakrawala", "aeronautics", "Merakit Kendaraan", "create:cogwheel", [
    T("Dengan $(l)Create$() dan $(l)Create Aeronautics$() kamu bisa merakit balon udara, kapal udara, dan "
      "kendaraan darat.$(br2)Tahan W saat melihat item Create untuk membuka tutorial Ponder.", "Create Aeronautics"),
], lock="captain", sort=0)
entry("cakrawala", "sky_realm", "Sky Realm", "minecraft:feather", [
    T("Kepulauan langit melayang jauh di atas laut. Hanya bisa dicapai dengan kendaraan udara.", "Sky Realm"),
], lock="sky_realm", sort=1)
entry("cakrawala", "abyss", "Abyss", "minecraft:prismarine_shard", [
    T("Abyss adalah dunia laut dalam yang gelap. Periksa kondisi lambung kapal selam sebelum menyelam.", "Abyss"),
], lock="abyss", sort=2)

print("journal + quests generated")
