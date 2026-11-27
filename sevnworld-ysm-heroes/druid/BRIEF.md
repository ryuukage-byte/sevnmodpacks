# Druid - Penjaga Akar

YSM model id: `sevn_druid`  (folder `config/yes_steve_model/custom/sevn_druid/`)
Hero id di mod: `sevnworld_heroes:druid`

## Konsep
Penjaga alam liar pulau. Jubah daun dan kulit kayu, tanaman merambat, bunga merah muda yang mekar.

**Siluet:** Mahkota ranting/tanduk rusa kayu, jubah daun berlapis, tongkat berliku dengan bunga di puncak.

## Palet
![palette](palette.png)

| Peran | Hex |
|---|---|
| Primary | `#7FB069` |
| Dark | `#5B4632` |
| Trim/Metal | `#2F4F2F` |
| Accent | `#E59AB8` |

## Set equipment (harus terbaca di model)
| Slot | Item id | Desain |
|---|---|---|
| Helmet | `sevnworld_heroes:druid_helmet` | Mahkota ranting dengan daun dan bunga kecil |
| Chestplate | `sevnworld_heroes:druid_chestplate` | Jubah daun berlapis + pelindung kulit kayu |
| Leggings | `sevnworld_heroes:druid_leggings` | Rok daun panjang, sulur di pinggang |
| Boots | `sevnworld_heroes:druid_boots` | Kaki berbalut akar dan lumut |
| Senjata | `sevnworld_heroes:druid_staff` | **Rootwood Staff**: Tongkat kayu berliku, puncak bercabang memegang bunga merah muda bercahaya |

Senjata dipegang lewat `RightHandLocator`; kalau ingin selalu terlihat di punggung saat tidak dipegang,
pasang bone baru di bawah `BackpackLocator`.

## Animasi
Idle tenang dengan daun berayun (bone terpisah); extra: menanam benih, memanggil burung.

## Varian tekstur (opsional, seperti dark_knight)
- Spring (default)
- Autumn (oranye + merah)
- Mire (hijau rawa + ungu)

## Checklist
- [ ] Semua bone wajib dari README utama masih ada (jangan rename/hapus)
- [ ] Ukuran tekstur ditulis ulang di `texture_width/height` bila diperbesar (mis. 128x128)
- [ ] `arm.json` ikut diubah supaya tangan orang-pertama cocok dengan armor
- [ ] Cek di game: F5, jalan, lari, sneak, renang, naik perahu
