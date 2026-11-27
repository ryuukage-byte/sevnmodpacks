"""Builds 7 YSM starter models (one per Legendary Hero) plus design briefs.

Run from "buat versi yg ini":  python -I sevnworld-ysm-heroes/tools/gen_ysm_starters.py

* Skeleton, arm model and animations come from YSM's built-in Steve (licence CC 0), the same
  base the existing dark_knight model uses, so every bone/locator YSM expects is present.
* Each texture is Steve's texture recoloured into the hero palette (skin kept), only as a
  placeholder to paint over.
* Output models go straight into config/yes_steve_model/custom/sevn_<hero>/ so they show up
  in game; briefs and palettes go into sevnworld-ysm-heroes/<hero>/.
"""
import colorsys
import io
import json
import os
import sys
import zipfile

from PIL import Image, ImageDraw

ROOT = os.getcwd()
YSM_JAR = os.path.join(ROOT, "mods", "ysm-2.6.5-neoforge+mc1.21.1-release.jar")
CUSTOM = os.path.join(ROOT, "config", "yes_steve_model", "custom")
DESIGN = os.path.join(ROOT, "sevnworld-ysm-heroes")
STEVE = "assets/yes_steve_model/builtin/misc/2_steve/"

# palette order: primary, dark, trim/metal, accent
HEROES = {
    "knight": dict(
        name="Knight", title="Penjaga Sumpah",
        palette=["#B8C4D6", "#2B3A55", "#D4AF37", "#7A1F2B"],
        concept="Ksatria pelabuhan yang bersumpah menjaga kepulauan. Pelat baja terang, tabard biru tua, "
                "aksen emas, jubah merah anggur. Postur tegak, bahu lebar.",
        silhouette="Pauldron bulat besar, helm dengan visor celah, jubah pendek sampai lutut, perisai bundar di punggung (opsional).",
        armor={"helmet": "Helm visor bertepi emas, jambul merah kecil di puncak",
               "chestplate": "Pelat dada + tabard biru dengan lambang jangkar emas",
               "leggings": "Cuisse baja, rok rantai pendek",
               "boots": "Sabaton baja, ujung runcing"},
        weapon=("knight_sword", "Oathblade", "Pedang panjang satu tangan, crossguard emas berbentuk jangkar, bilah lurus terang"),
        animation="Idle siaga dengan pedang diturunkan; jalan mantap; extra: hormat pedang ke dada, tancapkan pedang ke tanah.",
        variants=["Steel Oath (default)", "Black Tide (baja gelap + perak)", "Crimson Banner (merah + emas)"]),
    "mage": dict(
        name="Mage", title="Pembaca Arus",
        palette=["#6A4FC9", "#241A4A", "#C9D1E6", "#5FE1F2"],
        concept="Penyihir yang membaca arus laut dan bintang. Jubah ungu panjang, bordir perak, rune cyan bercahaya.",
        silhouette="Topi/tudung runcing, kerah tinggi, jubah menjuntai sampai kaki (pakai bone terpisah agar bisa berayun), buku rantai di pinggang.",
        armor={"helmet": "Tudung runcing dengan pinggiran perak, mata rune di dahi",
               "chestplate": "Jubah atas + selempang rune, bahu kain berlapis",
               "leggings": "Rok jubah panjang terbelah depan",
               "boots": "Sepatu kain lancip, gelang perak"},
        weapon=("mage_staff", "Arcane Staff", "Tongkat kayu gelap, puncak kristal cyan melayang di dalam cincin perak"),
        animation="Idle melayang ringan (naik-turun 0.5px), partikel/kristal berputar; extra: memutar tongkat, membaca buku.",
        variants=["Tide Arcanist (default)", "Starfall (biru malam + emas)", "Void (hitam + magenta)"]),
    "rogue": dict(
        name="Rogue", title="Bayangan Dermaga",
        palette=["#3A3F4A", "#16181D", "#6B4A33", "#2FA39A"],
        concept="Pencuri dermaga yang bergerak di malam hari. Kulit gelap berlapis, syal penutup wajah, aksen teal.",
        silhouette="Tudung + masker setengah wajah, banyak sabuk dan kantong, syal panjang yang berkibar.",
        armor={"helmet": "Tudung + masker kain, mata terlihat",
               "chestplate": "Rompi kulit berlapis, tali silang, pisau lempar di dada",
               "leggings": "Celana ketat + pelindung paha kulit",
               "boots": "Sepatu lembut tanpa suara, tali sampai betis"},
        weapon=("rogue_dagger", "Shadowfang", "Belati melengkung pendek, bilah gelap dengan garis teal"),
        animation="Idle membungkuk siaga, berat badan ke depan; lari lebih rendah; extra: memutar belati di jari.",
        variants=["Night Dock (default)", "Sand Viper (krem + coklat)", "Blood Moon (hitam + merah)"]),
    "ranger": dict(
        name="Ranger", title="Pembaca Angin",
        palette=["#4F7A3A", "#6E4B2A", "#A3B86C", "#EDE6D6"],
        concept="Pemburu hutan pulau. Jubah hijau berkerudung, kulit coklat, bulu burung laut putih.",
        silhouette="Kerudung + jubah bahu, quiver di punggung (bone terpisah di BackpackLocator), sarung tangan panahan.",
        armor={"helmet": "Kerudung hijau dengan bulu putih",
               "chestplate": "Tunik kulit + jubah bahu, tali quiver",
               "leggings": "Celana kain + pelindung lutut kulit",
               "boots": "Sepatu bot kulit tinggi dengan tali"},
        weapon=("ranger_bow", "Windstring", "Busur panjang kayu terang, ujung dihiasi bulu, tali hijau pucat"),
        animation="Idle santai dengan busur di tangan kiri; extra: memeriksa anak panah, memandang jauh dengan tangan di dahi.",
        variants=["Greenwood (default)", "Autumn (oranye + coklat)", "Snowfield (putih + abu)"]),
    "paladin": dict(
        name="Paladin", title="Cahaya Fajar",
        palette=["#E8C25A", "#F4F1E8", "#2E5AA8", "#F29E38"],
        concept="Ksatria suci matahari terbit. Pelat putih-emas, kain biru kerajaan, motif matahari.",
        silhouette="Halo/mahkota sinar kecil di helm, pauldron bersayap, jubah panjang biru, palu besar dua tangan.",
        armor={"helmet": "Helm tertutup dengan sinar matahari di dahi",
               "chestplate": "Pelat putih bertepi emas, lambang matahari di dada",
               "leggings": "Pelat paha + kain biru panjang",
               "boots": "Sabaton emas"},
        weapon=("paladin_hammer", "Dawnhammer", "Palu perang besar, kepala emas bermotif matahari, gagang panjang dibalut kain biru"),
        animation="Idle palu bertumpu di bahu; extra: berlutut berdoa, mengangkat palu ke langit.",
        variants=["Dawn (default)", "Dusk (ungu + emas)", "Silverlight (perak + biru es)"]),
    "berserker": dict(
        name="Berserker", title="Amarah Utara",
        palette=["#A8322D", "#5A3B26", "#6F7378", "#E3D9C3"],
        concept="Pejuang buas dari pulau utara. Bulu tebal, besi kasar, cat perang merah, tulang sebagai hiasan.",
        silhouette="Bahu berbulu besar, helm bertanduk, lengan terbuka berbalut perban, kapak ganda besar.",
        armor={"helmet": "Helm besi bertanduk, setengah wajah terbuka",
               "chestplate": "Mantel bulu bahu + pelat besi kasar, lengan terbuka",
               "leggings": "Celana kulit + rok bulu",
               "boots": "Sepatu berbalut bulu dan tali"},
        weapon=("berserker_axe", "Bloodreaver", "Kapak bermata ganda besar, besi gelap dengan noda merah, gagang dibalut kulit"),
        animation="Idle napas berat (dada naik-turun), bahu membungkuk; extra: memukul dada, mengaum.",
        variants=["Bloodreaver (default)", "Frostborn (biru es + putih)", "Ashen (abu + oranye bara)"]),
    "druid": dict(
        name="Druid", title="Penjaga Akar",
        palette=["#7FB069", "#5B4632", "#2F4F2F", "#E59AB8"],
        concept="Penjaga alam liar pulau. Jubah daun dan kulit kayu, tanaman merambat, bunga merah muda yang mekar.",
        silhouette="Mahkota ranting/tanduk rusa kayu, jubah daun berlapis, tongkat berliku dengan bunga di puncak.",
        armor={"helmet": "Mahkota ranting dengan daun dan bunga kecil",
               "chestplate": "Jubah daun berlapis + pelindung kulit kayu",
               "leggings": "Rok daun panjang, sulur di pinggang",
               "boots": "Kaki berbalut akar dan lumut"},
        weapon=("druid_staff", "Rootwood Staff", "Tongkat kayu berliku, puncak bercabang memegang bunga merah muda bercahaya"),
        animation="Idle tenang dengan daun berayun (bone terpisah); extra: menanam benih, memanggil burung.",
        variants=["Spring (default)", "Autumn (oranye + merah)", "Mire (hijau rawa + ungu)"]),
}


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def is_skin(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    return 0.02 < h < 0.12 and s > 0.25 and 0.3 < l < 0.85


def recolor(src, palette):
    primary, dark, trim, accent = (hex_rgb(c) for c in palette)
    img = src.convert("RGBA")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a == 0 or is_skin(r, g, b):
                continue
            _, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if s > 0.55 and l > 0.45:
                c = accent
            elif l < 0.5:
                c = lerp(dark, primary, l / 0.5)
            else:
                c = lerp(primary, trim, (l - 0.5) / 0.5)
            px[x, y] = (*c, a)
    return img


def palette_png(palette, path):
    img = Image.new("RGBA", (64 * len(palette), 64))
    d = ImageDraw.Draw(img)
    for i, c in enumerate(palette):
        d.rectangle([i * 64, 0, i * 64 + 63, 63], fill=hex_rgb(c))
    img.save(path)


def main():
    z = zipfile.ZipFile(YSM_JAR)
    main_model = json.loads(z.read(STEVE + "models/main.json"))
    arm_model = json.loads(z.read(STEVE + "models/arm.json"))
    anims = {n: z.read(STEVE + f"animations/{n}.animation.json") for n in ("main", "tac")}
    texture = Image.open(io.BytesIO(z.read(STEVE + "textures/tartaric_acid.png")))
    bones = [b["name"] for b in main_model["minecraft:geometry"][0]["bones"]]

    for hid, h in HEROES.items():
        mid = f"sevn_{hid}"
        out = os.path.join(CUSTOM, mid)
        if os.path.exists(os.path.join(out, "ysm.json")) and "--force" not in sys.argv:
            print("skip (already exists, use --force):", out)
        else:
            for sub in ("models", "animations", "textures", "lang"):
                os.makedirs(os.path.join(out, sub), exist_ok=True)
            for model, fname in ((main_model, "main.json"), (arm_model, "arm.json")):
                m = json.loads(json.dumps(model))
                m["minecraft:geometry"][0]["description"]["identifier"] = f"geometry.{mid}"
                with open(os.path.join(out, "models", fname), "w", encoding="utf-8") as f:
                    json.dump(m, f, ensure_ascii=False)
            for n, data in anims.items():
                with open(os.path.join(out, "animations", f"{n}.animation.json"), "wb") as f:
                    f.write(data)
            recolor(texture, h["palette"]).save(os.path.join(out, "textures", "default.png"))
            ysm = {
                "spec": 2,
                "metadata": {
                    "name": f"{h['name']} - {h['title']}",
                    "tips": f"SevnWorld Legendary Hero: {h['name']}. Starter model, siap diedit.",
                    "license": {"type": "CC 0"},
                    "authors": [{"name": "You & Claude", "role": "Model / Texture / Animation",
                                 "comment": "Built on the CC0 YSM Steve skeleton and animations."}],
                },
                "properties": {"height_scale": 1, "width_scale": 1, "free": True},
                "files": {"player": {
                    "model": {"main": "models/main.json", "arm": "models/arm.json"},
                    "animation": {"main": "animations/main.animation.json", "tac": "animations/tac.animation.json"},
                    "texture": ["textures/default.png"],
                }},
            }
            with open(os.path.join(out, "ysm.json"), "w", encoding="utf-8") as f:
                json.dump(ysm, f, ensure_ascii=False, indent=2)
            for lang, tips in (("en_us", f"SevnWorld Legendary Hero: {h['name']}"),
                               ("id_id", f"Hero Legendaris SevnWorld: {h['name']}")):
                with open(os.path.join(out, "lang", f"{lang}.json"), "w", encoding="utf-8") as f:
                    json.dump({"metadata.name": f"{h['name']} - {h['title']}", "metadata.tips": tips},
                              f, ensure_ascii=False, indent=2)
            print("model:", out)

        ddir = os.path.join(DESIGN, hid)
        os.makedirs(ddir, exist_ok=True)
        palette_png(h["palette"], os.path.join(ddir, "palette.png"))
        names = ["Primary", "Dark", "Trim/Metal", "Accent"]
        armor_rows = "\n".join(
            f"| {p.capitalize()} | `sevnworld_heroes:{hid}_{p}` | {d} |" for p, d in h["armor"].items())
        wid, wname, wdesc = h["weapon"]
        brief = f"""# {h['name']} - {h['title']}

YSM model id: `sevn_{hid}`  (folder `config/yes_steve_model/custom/sevn_{hid}/`)
Hero id di mod: `sevnworld_heroes:{hid}`

## Konsep
{h['concept']}

**Siluet:** {h['silhouette']}

## Palet
![palette](palette.png)

| Peran | Hex |
|---|---|
""" + "\n".join(f"| {n} | `{c}` |" for n, c in zip(names, h["palette"])) + f"""

## Set equipment (harus terbaca di model)
| Slot | Item id | Desain |
|---|---|---|
{armor_rows}
| Senjata | `sevnworld_heroes:{wid}` | **{wname}**: {wdesc} |

Senjata dipegang lewat `RightHandLocator`; kalau ingin selalu terlihat di punggung saat tidak dipegang,
pasang bone baru di bawah `BackpackLocator`.

## Animasi
{h['animation']}

## Varian tekstur (opsional, seperti dark_knight)
""" + "\n".join(f"- {v}" for v in h["variants"]) + """

## Checklist
- [ ] Semua bone wajib dari README utama masih ada (jangan rename/hapus)
- [ ] Ukuran tekstur ditulis ulang di `texture_width/height` bila diperbesar (mis. 128x128)
- [ ] `arm.json` ikut diubah supaya tangan orang-pertama cocok dengan armor
- [ ] Cek di game: F5, jalan, lari, sneak, renang, naik perahu
"""
        with open(os.path.join(ddir, "BRIEF.md"), "w", encoding="utf-8") as f:
            f.write(brief)

    readme = """# SevnWorld Legendary Heroes - paket data model YSM

Tujuh starter model YSM sudah dibuat dan langsung terbaca di game:

| Hero | Folder model | Brief |
|---|---|---|
""" + "\n".join(
        f"| {h['name']} | `config/yes_steve_model/custom/sevn_{k}/` | [{k}/BRIEF.md]({k}/BRIEF.md) |"
        for k, h in HEROES.items()) + """

Setiap starter = kerangka Steve bawaan YSM (CC 0) + animasi main/tac + tekstur placeholder yang diwarnai
dengan palet hero. Buka foldernya di YSM editor, lalu bentuk armor & senjata sesuai BRIEF.md.

## Bone wajib (jangan rename/hapus)
YSM menggerakkan model lewat nama bone ini; animasi bawaan dan kompatibilitas mod (TaC, Carry On,
elytra, dll.) bergantung padanya. Tambahkan bone baru sebagai anak dari bone ini.

```
""" + "\n".join(bones) + """
```

Locator penting:
- `RightHandLocator` / `LeftHandLocator`: posisi item di tangan (senjata hero)
- `BackpackLocator`: quiver Ranger, perisai Knight, buku Mage
- `ElytraLocator`, `RifleLocator`, `PistolLocator`, `SheathLocator`, `*WaistLocator`, `*ShoulderLocator`

## Aturan konsistensi antar hero
- Skala tubuh sama (height_scale 1) agar hitbox & armor vanilla tidak aneh.
- Setiap hero punya satu warna aksen yang juga dipakai di item armor di game (lihat palet).
- Simpan varian tekstur di `textures/` dan daftarkan di `ysm.json` -> `files.player.texture`.
- Regenerasi starter: `python -I sevnworld-ysm-heroes/tools/gen_ysm_starters.py` (model yang sudah ada
  tidak ditimpa kecuali pakai `--force`).
"""
    with open(os.path.join(DESIGN, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)
    print("design pack:", DESIGN)


if __name__ == "__main__":
    main()
