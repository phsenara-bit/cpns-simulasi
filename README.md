# Simulasi TOEFL ITP

## Link langsung (GitHub Pages)
**https://phsenara-bit.github.io/cpns-simulasi/**

Halaman depan menawarkan dua paket:

| Paket | Isi | Durasi | File |
|---|---|---|---|
| **Paket 2 (lengkap)** | Listening 50 · Structure 40 · Reading 50 = **140 soal** | 115 menit | `simulasi-full.html` |
| Paket 1 (mini) | Listening 13 · Structure 20 · Reading 13 = 46 soal | ±55 menit | `simulasi-1.html` |

### Cara pakai (Paket 2)
1. Buka link, klik **Mulai simulasi**.
2. Section 1: klik **Putar audio** — audio 36:28 diputar sekali jalan, nggak bisa di-pause atau di-rewind.
   Narator membacakan tiap pertanyaan + pilihan A–D, jeda 12 detik, dan soal yang sedang dibacakan ikut menyala.
3. Section 2 (Structure, 25 menit) dan Section 3 (Reading, 55 menit) punya timer sendiri dan baru terbuka setelah menekan tombol lanjut.
4. **Selesai & lihat skor** → estimasi skor ITP + tanda jawaban benar/salah + pembahasan tiap soal + transkrip listening.

### Struktur Paket 2
- **Listening (50)**: Part A 30 percakapan pendek, Part B 2 percakapan panjang (8 soal), Part C 3 kuliah mini (12 soal).
- **Structure (40)**: 15 sentence completion + 25 written expression (bagian bergaris bawah A–D).
- **Reading (50)**: 5 bacaan akademik × 10 soal (plate tectonics, coral reefs, Great Migration, shipping container, sleep & memory).

### Catatan
- Skor = estimasi (skala 310–677) dari persentase benar per section; konversi resmi ETS pakai tabel, toleransi ±30.
- Target MA/PSTI: 450 · target aman 480–500.
- Audio sintetis (edge-tts, voice US: Christopher/Guy/Jenny). Urutan pilihan jawaban listening diacak deterministik
  supaya kunci nggak menumpuk di satu huruf — audio dan halaman dibangun dari data yang sama (`_src/listening_final.json`).

### Build ulang
```
python3 build_audio_full.py   # _src/listening.json -> listening-full-140.ogg/.m4a + _src/timings.json
python3 build_full.py         # _src/*.json + template -> simulasi-full.html
```
Sumber soal ada di `_src/`: `listening.json`, `structure.json`, `reading.json`, `template_full.html`.

### Paket 1 (mini)
Versi pendek buat pemanasan: `simulasi-1.html` + `listening-full.ogg` (13 soal listening, 8:32).
