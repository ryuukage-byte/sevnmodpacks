# Paladin - Cahaya Fajar

YSM model id: `sevn_paladin`  (folder `config/yes_steve_model/custom/sevn_paladin/`)
Hero id di mod: `sevnworld_heroes:paladin`

## Konsep
Ksatria suci matahari terbit. Pelat putih-emas, kain biru kerajaan, motif matahari.

**Siluet:** Halo/mahkota sinar kecil di helm, pauldron bersayap, jubah panjang biru, palu besar dua tangan.

## Palet
![palette](palette.png)

| Peran | Hex |
|---|---|
| Primary | `#E8C25A` |
| Dark | `#F4F1E8` |
| Trim/Metal | `#2E5AA8` |
| Accent | `#F29E38` |

## Set equipment (harus terbaca di model)
| Slot | Item id | Desain |
|---|---|---|
| Helmet | `sevnworld_heroes:paladin_helmet` | Helm tertutup dengan sinar matahari di dahi |
| Chestplate | `sevnworld_heroes:paladin_chestplate` | Pelat putih bertepi emas, lambang matahari di dada |
| Leggings | `sevnworld_heroes:paladin_leggings` | Pelat paha + kain biru panjang |
| Boots | `sevnworld_heroes:paladin_boots` | Sabaton emas |
| Senjata | `sevnworld_heroes:paladin_hammer` | **Dawnhammer**: Palu perang besar, kepala emas bermotif matahari, gagang panjang dibalut kain biru |

Senjata dipegang lewat `RightHandLocator`; kalau ingin selalu terlihat di punggung saat tidak dipegang,
pasang bone baru di bawah `BackpackLocator`.

## Animasi
Idle palu bertumpu di bahu; extra: berlutut berdoa, mengangkat palu ke langit.

## Varian tekstur (opsional, seperti dark_knight)
- Dawn (default)
- Dusk (ungu + emas)
- Silverlight (perak + biru es)

## Checklist
- [ ] Semua bone wajib dari README utama masih ada (jangan rename/hapus)
- [ ] Ukuran tekstur ditulis ulang di `texture_width/height` bila diperbesar (mis. 128x128)
- [ ] `arm.json` ikut diubah supaya tangan orang-pertama cocok dengan armor
- [ ] Cek di game: F5, jalan, lari, sneak, renang, naik perahu
