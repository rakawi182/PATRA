# PATRA — Penanggungan 3D Terrain

Peta medan 3D kompleks Gunung Penanggungan (kotak 24 km, pusat puncak) yang berjalan sebagai **PWA**: bisa dipasang ke layar utama dan dipakai **offline** setelah dibuka sekali saat online.

Aplikasi ini satu berkas HTML mandiri (`index.html`, ±14 MB). Three.js dan semua data terrain ada di dalamnya, jadi tidak bergantung pada CDN atau server lain.

Alamat setelah GitHub Pages aktif: **https://rakawi182.github.io/PATRA/**

## Isi repo

| Berkas | Fungsi |
|---|---|
| `index.html` | Aplikasi (peta 3D, GPS, kompas, modul pendakian, impor GPX) |
| `sw.js` | Service worker: penyimpanan offline |
| `manifest.webmanifest` | Nama, ikon, dan warna aplikasi untuk dipasang |
| `icons/` | Ikon 192, 512, maskable 512, apple-touch 180, favicon |
| `.nojekyll` | Menjaga GitHub Pages menyajikan berkas apa adanya |

## Mengaktifkan GitHub Pages

1. Unggah semua berkas di atas ke cabang `main`, di akar repo (`index.html` harus berada di folder paling atas, bukan di dalam sub-folder).
2. Buka **Settings → Pages**.
3. Pada **Build and deployment**, pilih **Deploy from a branch**, cabang `main`, folder `/ (root)`, lalu **Save**.
4. Tunggu 1–2 menit, lalu buka alamat di atas lewat **HTTPS**. Service worker tidak aktif di `http://`.

Unggah lewat browser GitHub dibatasi 25 MB per berkas, jadi `index.html` (±14 MB) masih muat. Bisa juga lewat `git push`.

## Memasang dan memakai offline

1. Buka alamat di Chrome (Android) atau Safari (iOS) **saat ada internet**, dan tunggu sampai peta termuat penuh.
2. Android: akan muncul tombol **INSTALL**, atau lewat menu ⋮ → **Instal aplikasi / Tambahkan ke layar utama**. iOS: Bagikan → **Tambah ke Layar Utama**.
3. Setelah satu kali dibuka online, aplikasi tersimpan dan bisa dibuka tanpa sinyal.

Kunjungan pertama mengunduh ±14 MB, jadi sebaiknya lewat Wi-Fi.

## Kirim lokasi ke basecamp

Tombol **kirim** (ikon pesawat kertas) ada di tombol-tombol sisi kanan peta dan di layar rekam. Tombol itu bisa ditekan kapan saja.

1. Menekan tombol membuka lembar kirim. PATRA mengambil posisi GPS (cadangan: titik rekam terakhir) dan menyusun pesan: nama dan jumlah rombongan, jam posisi dan umurnya, koordinat, tautan Google Maps, baterai, durasi dan jarak rekaman, plus catatan opsional.
2. **Kirim lewat WhatsApp** membuka chat ke nomor basecamp dengan pesan sudah terisi. Pendaki menekan kirim di WhatsApp. Jika sedang tanpa sinyal, WhatsApp umumnya menahan pesan dan mengirimnya sendiri begitu sinyal ada.
3. **SMS (cadangan)** membuka aplikasi SMS dengan isi yang sama (pakai pulsa dan sinyal seluler, bukan data).
4. **Simpan, kirim nanti** menyimpan lokasi di HP. Saat PATRA terbuka dan sinyal data terdeteksi, muncul banner *"Sinyal terdeteksi · N lokasi menunggu"* dengan getar. Satu ketukan membuka lembar kirim dengan pesan tertunda.
5. **Salin pesan** dan **Posisi baru** melengkapi. Nomor basecamp diisi sekali, dan memakai kolom *Kontak basecamp (HP)* yang sama dengan form check-in.

Batas yang perlu diketahui:
- Browser tidak mengizinkan aplikasi web mengirim WhatsApp atau SMS sendiri, jadi selalu perlu satu ketukan di aplikasi pesan. PATRA hanya mencatat bahwa WhatsApp/SMS **dibuka**, tidak bisa memastikan pesan terkirim.
- PATRA memakai tautan `whatsapp://` (bukan `wa.me`) karena tetap terbuka tanpa internet. Tautan `wa.me` disediakan sebagai cadangan dan perlu internet.
- Pengingat sinyal hanya berjalan saat PATRA terbuka di layar. Saat layar mati atau aplikasi di latar belakang, browser menghentikannya.
- Pengiriman yang sepenuhnya otomatis, tanpa ketukan, hanya mungkin dengan server. Itu tidak ada di PATRA.

## Cache: aman dari bentrok dengan aplikasi lain

Semua aplikasi di `rakawi182.github.io` memakai **satu origin**, sehingga nama cache dan penyimpanannya bisa saling menimpa. Karena itu:

- Semua cache PATRA berawalan **`patra-`** (`patra-v1`, `patra-v2`, ...).
- Saat `activate`, `sw.js` hanya menghapus cache berawalan `patra-` yang bukan versi sekarang. Cache aplikasi lain (`pawitra-`, `cop30-`, dst.) tidak disentuh.
- Pencarian cache dilakukan di cache milik sendiri, bukan `caches.match()` ke seluruh origin.
- Scope service worker adalah `/PATRA/`. Aplikasi lain di folder lain punya service worker sendiri.

Jika menambah aplikasi baru di domain yang sama, pakai prefix lain yang unik, dan jangan sampai prefix yang satu menjadi awalan prefix yang lain (misalnya `patra-` dan `patra-lite-` akan bentrok).

### Penyimpanan data (localStorage dan IndexedDB)
Ini per-origin, bukan per-folder, jadi nama kuncinya dibuat berbeda dari Pawitra:
- Semua pengaturan PATRA di `localStorage` berawalan **`patra_`** (`patra_aa`, `patra_perf`, `patra_det`, `patra_lit`, `patra_gps`, `patra_rbi`, `patra_base`, `patra_v4`, `patra_holo`, `patra_kirim`, `patra_kirim_hp`). Pawitra memakai awalan `pnt3d_`, jadi pengaturan kedua aplikasi tidak saling menimpa walau berada di `rakawi182.github.io`.
- Database rekam jejak bernama **`pendakian-rekam`** dan formulir pendakian memakai kunci `pendakian_form`. Keduanya hanya dipakai PATRA. Jika nanti ada aplikasi lain di origin yang sama dengan nama itu, ganti salah satunya.

## Merilis pembaruan

- **Hanya `index.html` yang berubah:** cukup unggah. Saat aplikasi dibuka, `sw.js` menanyakan ke server apakah berkasnya berubah (permintaan bersyarat ETag, ringan bila tidak berubah). Jika berubah, versi baru diunduh di latar belakang dan dipakai pada **pembukaan berikutnya**.
- **Menambah atau mengganti berkas lain** (ikon, manifest), atau ingin pengguna melihat tulisan *New version ready · RELOAD*: naikkan `VERSION` di `sw.js` (`patra-v1` → `patra-v2`). Cache lama milik PATRA dihapus otomatis.
- Jika tampilan terasa tertinggal setelah update: buka sekali saat online, tutup, lalu buka lagi.

## Menguji dan membersihkan

- Uji di `localhost` atau alamat HTTPS. Di Chrome desktop: DevTools → **Application** → Service Workers / Cache Storage.
- Menghapus **cache** Chrome tidak menghapus penyimpanan offline PATRA. Yang menghapusnya adalah *Hapus data situs* untuk situs tersebut, dan itu juga menghapus rekam jejak yang tersimpan di `pendakian-rekam`. Ekspor dulu sebelum menghapus.

## Sumber data dan atribusi

Sesuai panel "Data sources" di dalam aplikasi:

- Citra: Sentinel-2 L2A, 14 Okt 2026 (jalur timur diisi dari 12 Agu), © Copernicus.
- Tutupan lahan: ESA WorldCover 2021, © ESA, CC BY 4.0.
- Terrain: DEMNAS © Badan Informasi Geospasial (0,27″, EGM2008), diresampel ke 15 m.
- Model geomagnetik: WMMHR2025, NOAA NCEI / British Geological Survey (domain publik).
- Jalur dan POI: © OpenStreetMap contributors.

Lisensi kode repo ini belum ditentukan. Atribusi sumber data di atas tetap berlaku bagi siapa pun yang memakai ulang datanya.
