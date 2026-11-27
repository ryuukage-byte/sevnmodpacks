# Mage - Pembaca Arus

YSM model id: `sevn_mage`  (folder `config/yes_steve_model/custom/sevn_mage/`)
Hero id di mod: `sevnworld_heroes:mage`

## Konsep
Penyihir yang membaca arus laut dan bintang. Jubah ungu panjang, bordir perak, rune cyan bercahaya.

**Siluet:** Topi/tudung runcing, kerah tinggi, jubah menjuntai sampai kaki (pakai bone terpisah agar bisa berayun), buku rantai di pinggang.

## Palet
![palette](palette.png)

| Peran | Hex |
|---|---|
| Primary | `#6A4FC9` |
| Dark | `#241A4A` |
| Trim/Metal | `#C9D1E6` |
| Accent | `#5FE1F2` |

## Set equipment (harus terbaca di model)
| Slot | Item id | Desain |
|---|---|---|
| Helmet | `sevnworld_heroes:mage_helmet` | Tudung runcing dengan pinggiran perak, mata rune di dahi |
| Chestplate | `sevnworld_heroes:mage_chestplate` | Jubah atas + selempang rune, bahu kain berlapis |
| Leggings | `sevnworld_heroes:mage_leggings` | Rok jubah panjang terbelah depan |
| Boots | `sevnworld_heroes:mage_boots` | Sepatu kain lancip, gelang perak |
| Senjata | `sevnworld_heroes:mage_staff` | **Arcane Staff**: Tongkat kayu gelap, puncak kristal cyan melayang di dalam cincin perak |

Senjata dipegang lewat `RightHandLocator`; kalau ingin selalu terlihat di punggung saat tidak dipegang,
pasang bone baru di bawah `BackpackLocator`.

## Animasi
Idle melayang ringan (naik-turun 0.5px), partikel/kristal berputar; extra: memutar tongkat, membaca buku.

## Varian tekstur (opsional, seperti dark_knight)
- Tide Arcanist (default)
- Starfall (biru malam + emas)
- Void (hitam + magenta)

## Checklist
- [ ] Semua bone wajib dari README utama masih ada (jangan rename/hapus)
- [ ] Ukuran tekstur ditulis ulang di `texture_width/height` bila diperbesar (mis. 128x128)
- [ ] `arm.json` ikut diubah supaya tangan orang-pertama cocok dengan armor
- [ ] Cek di game: F5, jalan, lari, sneak, renang, naik perahu
