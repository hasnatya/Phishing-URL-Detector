# 🛡️ Phishing URL Detector

Aplikasi web untuk **mendeteksi URL phishing dengan Machine Learning (Random Forest)**. Pengguna memasukkan sebuah URL, aplikasi mengekstraksi **25 fitur** dari teks URL tersebut, lalu model memprediksi apakah URL itu **Phishing** atau **Legitimate** beserta skor probabilitasnya. Aplikasi juga memiliki halaman **Evaluasi Model** yang menampilkan kinerja model secara transparan.

Dibangun dengan **Python, Streamlit, scikit-learn, dan pandas**. Secara default berjalan di `http://localhost:8501`.

> ⚠️ Aplikasi menganalisis **teks URL saja**. Aplikasi **tidak mengunjungi situs tujuan**, tidak membaca isi halaman, dan tidak memeriksa sertifikat atau umur domain.

<p align="center">
  <img src="docs/evaluasi-domain-baru.png" alt="Halaman Evaluasi Model pada skenario Domain baru" width="900">
</p>
<p align="center"><em>Halaman Evaluasi Model (skenario Domain baru, model yang dipakai pada halaman deteksi).</em></p>

---

## 📑 Daftar Isi

1. [Fitur Aplikasi](#-fitur-aplikasi)
2. [Struktur Proyek](#-struktur-proyek)
3. [Instalasi](#-instalasi)
4. [Cara Menjalankan](#-cara-menjalankan)
5. [Cara Kerja Sistem (Alur Lengkap)](#-cara-kerja-sistem-alur-lengkap)
6. [Ekstraksi Fitur: 25 Fitur Dijelaskan](#-ekstraksi-fitur-25-fitur-dijelaskan)
7. [Validasi URL](#-validasi-url)
8. [Pipeline Pelatihan Model](#-pipeline-pelatihan-model)
9. [Skenario Evaluasi](#-skenario-evaluasi)
10. [Hasil Evaluasi](#-hasil-evaluasi)
11. [Cara Membaca Hasil Evaluasi](#-cara-membaca-hasil-evaluasi)
12. [Cara Kerja Halaman Aplikasi](#-cara-kerja-halaman-aplikasi)
13. [Penjelasan Setiap File](#-penjelasan-setiap-file)
14. [Pemecahan Masalah](#-pemecahan-masalah)
15. [Keterbatasan](#-keterbatasan)
16. [Pengembangan Selanjutnya](#-pengembangan-selanjutnya)
---

## Fitur Aplikasi

Dua halaman, dipilih dari sidebar:

### 1. Deteksi URL
- Kolom input URL dan tombol **Periksa URL**.
- Kartu hasil: **"Berpotensi phishing"** atau **"Tidak terindikasi phishing"**, lengkap dengan hostname dan **skor model** (probabilitas Legitimate dan Phishing).
- **Detail analisis URL**: panjang URL, jumlah subdomain, penggunaan HTTPS, ada tidaknya angka, tanda hubung di hostname, dan jumlah kata dalam daftar pemantauan.
- **Lihat semua 25 fitur**: tabel nilai seluruh fitur yang dimasukkan ke model.
- **Visualisasi hasil** (grafik cincin) dan **Tips keamanan**.
- Pesan peringatan yang jelas bila URL tidak valid.

### 2. Evaluasi Model
- Pilihan skenario: **Domain baru** atau **Acak berstrata**.
- Empat kartu metrik: Accuracy, Precision phishing, Recall phishing, F1-score phishing.
- **Confusion matrix**.
- **Feature importance** (8 fitur teratas).
- **Ringkasan evaluasi** dan **Pembagian data** (jumlah latih, uji, dan tumpang-tindih domain).
- **Rincian pembersihan dataset** (berapa baris dibuang dan alasannya).

---

## Struktur Proyek

```
Phishing-URL-Detector/
├── app.py                        # Aplikasi Streamlit (2 halaman)
├── feature_extraction.py         # Validasi URL + ekstraksi 25 fitur (dipakai app & training)
├── train_model.py                # Pembersihan data, pelatihan, evaluasi, ekspor laporan
├── inspect_dataset.py            # Inspeksi cepat dataset (ukuran, missing, duplikat, label)
├── requirements.txt              # [ISI: sesuaikan dengan berkas di repo]
├── docs/                         # Screenshot untuk README
│   ├── evaluasi-domain-baru.png
│   └── evaluasi-acak-berstrata.png
├── assets/
│   ├── dashboard.css             # Gaya tampilan dashboard
│   └── public_suffix_list.dat.gz # Public Suffix List (daftar akhiran domain)
├── dataset/
│   └── PhiUSIIL_Phishing_URL_Dataset.csv   # Dataset (kolom dipakai: URL, label)
├── models/                       # DIBUAT oleh train_model.py
│   └── random_forest_model.pkl
└── reports/                      # DIBUAT oleh train_model.py
    ├── evaluation_metrics.json
    ├── feature_importance.csv
    ├── feature_importance.png
    └── confusion_matrix.png
```

Folder `models/` dan `reports/` muncul setelah `train_model.py` dijalankan.

---

## Instalasi

**Prasyarat**
- Python **3.9+** (kode memakai `str.removesuffix`; disarankan 3.10 atau lebih baru)
- `pip` dan Git

**Langkah**

```bash
# 1. Clone repositori
git clone https://github.com/hasnatya/Phishing-URL-Detector.git
cd Phishing-URL-Detector

# 2. (Disarankan) buat virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# 3. Pasang dependensi
pip install -r requirements.txt
```

**Pustaka yang dipakai** (dari `import` pada kode):

| Pustaka | Fungsi |
|---|---|
| `streamlit` (disarankan ≥ 1.36, karena memakai `vertical_alignment` pada `st.columns`) | Antarmuka web |
| `scikit-learn` | Random Forest, pembagian data, metrik |
| `pandas`, `numpy` | Pengolahan data |
| `joblib` | Simpan/muat model |
| `matplotlib` (disarankan ≥ 3.5, karena memakai `layout="constrained"`) | Grafik laporan PNG |

Jika `requirements.txt` belum ada, pasang manual:

```bash
pip install streamlit scikit-learn pandas numpy joblib matplotlib
```

**Dataset:** letakkan `PhiUSIIL_Phishing_URL_Dataset.csv` di folder `dataset/`. Dataset PhiUSIIL tersedia publik (UCI Machine Learning Repository). Hanya dua kolom yang dipakai: `URL` dan `label`.

---

## Cara Menjalankan

Urutan lengkap:

```bash
# (Opsional) lihat ringkasan dataset
python inspect_dataset.py

# Latih model + buat laporan (wajib dilakukan sekali sebelum menjalankan aplikasi)
python train_model.py

# Jalankan aplikasi
streamlit run app.py
```

Buka `http://localhost:8501`. Jika port terpakai: `streamlit run app.py --server.port 8502`.

> Pelatihan melatih **dua model** (300 pohon masing-masing) pada data berukuran ratusan ribu URL, jadi bisa memakan waktu beberapa menit.

---

## Cara Kerja Sistem (Alur Lengkap)

```
                    ┌──────────────── PELATIHAN (train_model.py) ────────────────┐
 dataset CSV ─► pembersihan ─► ekstraksi 25 fitur ─► bagi data ─► latih RF ─► model.pkl
                                                                      └─► evaluation_metrics.json

                    ┌──────────────── PREDIKSI (app.py) ──────────────────────────┐
 URL pengguna ─► validasi ─► ekstraksi 25 fitur ─► model.pkl ─► skor ─► Phishing / Legitimate
```

**Saat pengguna memeriksa URL:**

1. Pengguna mengetik URL dan menekan **Periksa URL**.
2. `analyze_url()` memvalidasi dan menormalkan URL (menambah `http://` bila tanpa skema).
3. Hostname dipecah memakai **Public Suffix List** untuk mengetahui domain terdaftar, jumlah subdomain, dan panjang TLD.
4. 25 fitur dihitung dari teks URL dan disusun sebagai satu baris `DataFrame` sesuai urutan `FEATURE_COLUMNS`.
5. `model.predict_proba()` menghasilkan probabilitas tiap kelas.
6. Kelas dengan probabilitas tertinggi menjadi hasil. Jika kelas **0 (Phishing)** tertinggi, aplikasi menampilkan **"Berpotensi phishing"**; jika tidak, **"Tidak terindikasi phishing"**.
7. Hasil disimpan di `st.session_state` agar tampilan tidak hilang saat halaman dirender ulang.

**Konvensi label:** `0 = Phishing`, `1 = Legitimate`. Metrik precision, recall, dan F1 dihitung untuk kelas **phishing** (`pos_label=0`).

> **Penting:** fitur yang dihitung saat pelatihan dan saat prediksi berasal dari **fungsi yang sama** (`analyze_url` di `feature_extraction.py`), sehingga tidak ada selisih perhitungan antara keduanya.

---

## Ekstraksi Fitur: 25 Fitur Dijelaskan

Semua fitur dihitung oleh `analyze_url()` dari teks URL (setelah dinormalkan). Ejaan *Degit* dan *Spacial* mengikuti nama kolom pada dataset/kode.

### Panjang dan struktur domain

| Fitur | Cara dihitung |
|---|---|
| `URLLength` | Jumlah karakter seluruh URL (termasuk `http://` bila ditambahkan otomatis) |
| `DomainLength` | Panjang **hostname** huruf kecil (termasuk subdomain dan `www.`, tanpa titik di akhir) |
| `IsDomainIP` | 1 bila hostname berupa alamat IP (IPv4/IPv6), selain itu 0 |
| `TLDLength` | Panjang label paling kanan hostname (mis. `id` = 2). Untuk IP bernilai 0 |
| `NoOfSubDomain` | Jumlah label di kiri **domain terdaftar**. Contoh `www.unesa.ac.id` → domain terdaftar `unesa.ac.id`, subdomain = 1. Untuk IP bernilai 0 |
| `IsHTTPS` | 1 bila skema `https`, selain itu 0 |

### Komposisi karakter

| Fitur | Cara dihitung |
|---|---|
| `NoOfLettersInURL` | Jumlah huruf `a–z`/`A–Z` |
| `NoOfDegitsInURL` | Jumlah digit `0–9` |
| `LetterRatioInURL` | Huruf ÷ panjang URL |
| `DegitRatioInURL` | Digit ÷ panjang URL |
| `NoOfEqualsInURL` | Jumlah tanda `=` |
| `NoOfQMarkInURL` | Jumlah tanda `?` |
| `NoOfAmpersandInURL` | Jumlah tanda `&` |
| `NoOfOtherSpecialCharsInURL` | Jumlah **semua** karakter non-alfanumerik (`[^a-zA-Z0-9]`), termasuk `=`, `?`, `&`, `.`, `/`, `-` |
| `SpacialCharRatioInURL` | Karakter non-alfanumerik ÷ panjang URL |

### Penyamaran dan pola mencurigakan

| Fitur | Cara dihitung |
|---|---|
| `HasObfuscation` | 1 bila ada karakter ter-encode `%XX` (mis. `%41`) |
| `NoOfObfuscatedChar` | Jumlah pola `%XX` |
| `ObfuscationRatio` | Jumlah `%XX` ÷ panjang URL |
| `HasAtSymbol` | 1 bila ada `@` di URL (trik menyembunyikan tujuan asli) |
| `HasHyphen` | 1 bila ada `-` **di hostname** (bukan di path) |
| `HasPort` | 1 bila URL menyebut nomor port eksplisit |
| `HasFragment` | 1 bila ada bagian `#fragment` |
| `SuspiciousWordCount` | Berapa kata dari daftar pantauan yang muncul di URL (tiap kata dihitung sekali) |
| `HasPunycode` | 1 bila hostname mengandung `xn--` (domain internasional, kerap dipakai meniru domain lain) |
| `HasEncodedChar` | 1 bila hasil `unquote(url)` berbeda dari URL asli |

**Daftar kata pantauan (15):** `login`, `verify`, `verification`, `account`, `secure`, `update`, `password`, `signin`, `banking`, `confirm`, `wallet`, `payment`, `free`, `bonus`, `suspended`.

Rasio bernilai 0 bila panjang URL 0 (mencegah pembagian dengan nol).

### Catatan perilaku penting
- URL **tanpa skema** (mis. `unesa.ac.id`) otomatis diberi `http://`. Akibatnya `IsHTTPS = 0` dan `URLLength` bertambah 7. Karena `IsHTTPS` adalah fitur terpenting model, **tuliskan URL lengkap dengan `https://`** bila memang memakainya.
- Hanya skema `http` dan `https` yang diterima.

---

## Validasi URL

URL ditolak (dengan pesan peringatan) bila:

| Kondisi | Pesan |
|---|---|
| Kosong, mengandung spasi/karakter kontrol, atau mengandung backslash `\` | "Masukkan satu URL tanpa spasi." |
| Skema bukan HTTP/HTTPS, atau tanpa hostname | "Gunakan URL web HTTP atau HTTPS dengan hostname lengkap." |
| Port tidak valid (mis. `:0`, `:` kosong, kurung IPv6 salah) | "Hostname atau port tidak valid." |
| Hostname tidak bisa di-encode IDNA | "Nama domain tidak valid." |
| Hostname > 253 karakter, kurang dari 2 label, TLD berupa angka murni, atau label tidak sesuai aturan (huruf/angka/`-`, maks. 63 karakter, tidak diawali/diakhiri `-`) | "Masukkan nama domain lengkap atau alamat IP yang valid." |

Alamat IP yang valid diterima dan ditandai `IsDomainIP = 1`.

**Public Suffix List:** `assets/public_suffix_list.dat.gz` dibaca satu kali (di-*cache*), hanya bagian **ICANN** (sampai penanda `===END ICANN DOMAINS===`). Aturan biasa, wildcard (`*.`), dan pengecualian (`!`) semuanya diperhitungkan. Daftar ini membuat `unesa.ac.id` dikenali sebagai satu domain terdaftar, bukan `ac.id`.

---

## Pipeline Pelatihan Model

`train_model.py` menjalankan tahapan berikut.

### 1. Pembersihan data (`prepare`)

| Tahap | Tindakan |
|---|---|
| 1 | Baca kolom `URL` dan `label`; `strip` spasi |
| 2 | Buang URL kosong atau label selain 0/1 |
| 3 | Buang URL dengan **label bertentangan** (URL sama, label berbeda) |
| 4 | Buang **URL duplikat** |
| 5 | Buang URL yang **gagal validasi** `analyze_url` (alasan dicatat) |
| 6 | Ekstraksi 25 fitur dan catat **domain terdaftar** tiap URL sebagai kunci grup |

Ringkasan jumlah per tahap disimpan di `reports/evaluation_metrics.json` dan tampil di aplikasi pada **Rincian pembersihan dataset**.

### 2. Pembagian data

| Skenario | Metode | Tujuan |
|---|---|---|
| `domain` (**Domain baru**) | `StratifiedGroupKFold(5, shuffle=True, random_state=42)`, **fold pertama** dipakai sebagai data uji (≈ 20%) | Satu domain tidak pernah ada di data latih dan data uji sekaligus |
| `acak` (**Acak berstrata**) | `train_test_split(test_size=0.2, stratify=y, random_state=42)` | Model pembanding |

Untuk skenario domain, ada `assert overlap == 0` yang menjamin **tidak ada domain bersama** antara data latih dan uji.

### 3. Augmentasi data latih (`make_variants`)

Untuk **URL legitimate pada data latih saja**, dibuat satu URL variasi per URL: subdomain `www.` dapat diganti (`www.`, kosong, `portal.`, `mail.`, `info.`, `sistem.`) dan ditambah path acak (mis. `/about`, `/index.php?id=25`, `/search?q=info&page=2`, `/login`). Tujuannya agar model tidak menyimpulkan bahwa URL legitimate selalu berupa domain polos tanpa path.

- Data uji **tidak** disentuh (tetap URL asli).
- Pengacakan memakai seed tetap (42), sehingga hasil dapat direproduksi.
- Karena itu, angka **"URL latih"** pada aplikasi sudah **termasuk data variasi**.

### 4. Pelatihan

```python
RandomForestClassifier(
    n_estimators=300,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1,
)
```

### 5. Evaluasi dan ekspor

Dihitung: accuracy, precision/recall/F1 (kelas phishing), confusion matrix (`labels=[0, 1]`), dan feature importance (diurutkan menurun).

| Keluaran | Isi |
|---|---|
| `models/random_forest_model.pkl` | Model skenario **Domain baru** (kompresi joblib level 3). Inilah model yang dipakai halaman Deteksi |
| `reports/evaluation_metrics.json` | Metrik kedua skenario + ringkasan pembersihan |
| `reports/feature_importance.csv` | Seluruh feature importance |
| `reports/feature_importance.png` | Grafik 15 fitur teratas |
| `reports/confusion_matrix.png` | Gambar confusion matrix |

Model skenario acak hanya dievaluasi lalu dibuang (tidak disimpan).

---

## Skenario Evaluasi

### 1. Domain baru (model yang dipakai aplikasi)
Data uji berisi **domain yang belum pernah dilihat** saat latihan (*domain yang muncul di kedua kelompok: 0*). Ini meniru kondisi nyata: phishing baru biasanya memakai domain baru. Hasilnya lebih ketat dan lebih jujur.

### 2. Acak berstrata (pembanding)
Pembagian acak 80:20 dengan proporsi kelas dijaga. Domain yang sama bisa muncul di data latih dan uji, sehingga hasilnya cenderung **lebih optimis**.

> Selisih antara dua skenario menunjukkan seberapa jauh skor tinggi pada pembagian acak "terlalu manis" dibanding performa pada domain baru.

---

## Hasil Evaluasi

Angka berikut diambil dari halaman Evaluasi Model.

### Tampilan hasil

**Tampilan Hasil Input** (setelah memasukkan input)

![Evaluasi Model - Domain baru](assets/main_page.jpeg)

**Skenario Domain baru** (model yang dipakai aplikasi)

![Evaluasi Model - Domain baru](assets/domain.jpeg)

**Skenario Acak berstrata** (model pembanding)

![Evaluasi Model - Acak berstrata](assets/acak.jpeg)

### Metrik

| Metrik | Domain baru | Acak berstrata |
|---|---|---|
| **Accuracy** | 96,13% | 98,19% |
| **Precision phishing** | 99,68% | 99,72% |
| **Recall phishing** | 91,24% | 96,04% |
| **F1-score phishing** | 95,27% | 97,85% |

### Confusion matrix (baris = aktual, kolom = prediksi)

**Domain baru**

| Aktual \ Prediksi | Phishing | Legitimate |
|---|---|---|
| **Phishing** | 18.342 | 1.762 |
| **Legitimate** | 58 | 26.912 |

**Acak berstrata**

| Aktual \ Prediksi | Phishing | Legitimate |
|---|---|---|
| **Phishing** | 19.308 | 796 |
| **Legitimate** | 54 | 26.916 |

### Pembagian data
Pada skenario Domain baru: **296.176** URL latih (termasuk data variasi) dan **47.074** URL uji. Dari **20.104** URL phishing pada data uji, **18.342** dikenali dan **1.762** terlewat.

### Feature importance (8 teratas)

| # | Domain baru | % | Acak berstrata | % |
|---|---|---|---|---|
| 1 | IsHTTPS | 37,67 | IsHTTPS | 37,91 |
| 2 | DomainLength | 8,23 | DomainLength | 9,46 |
| 3 | DegitRatioInURL | 8,12 | DegitRatioInURL | 7,68 |
| 4 | NoOfDegitsInURL | 7,70 | NoOfDegitsInURL | 7,49 |
| 5 | NoOfOtherSpecialCharsInURL | 6,03 | NoOfOtherSpecialCharsInURL | 5,73 |
| 6 | URLLength | 5,55 | URLLength | 5,51 |
| 7 | HasHyphen | 5,11 | NoOfSubDomain | 4,92 |
| 8 | NoOfSubDomain | 4,44 | NoOfLettersInURL | 4,43 |

### Interpretasi
- **Precision phishing ≈ 99,7%**: bila model menyebut URL phishing, hampir pasti benar (hanya 58 URL legitimate salah ditandai pada Domain baru).
- **Recall pada Domain baru 91,24%**: sekitar 8,76% phishing pada domain baru lolos (1.762 dari 20.104). Ini kelemahan utama.
- **`IsHTTPS` mendominasi** (±37–38%), sehingga model sangat bergantung pada fitur ini.

---

## Cara Membaca Hasil Evaluasi

**Confusion matrix** (kelas positif = phishing):

| Istilah | Arti | Contoh (Domain baru) |
|---|---|---|
| TP | Phishing, diprediksi phishing | 18.342 |
| FN | Phishing, diprediksi legitimate (**terlewat**) | 1.762 |
| FP | Legitimate, diprediksi phishing (**salah alarm**) | 58 |
| TN | Legitimate, diprediksi legitimate | 26.912 |

```
Accuracy  = (TP + TN) / total
Precision = TP / (TP + FP)
Recall    = TP / (TP + FN)
F1-score  = 2 × Precision × Recall / (Precision + Recall)
```

Contoh Domain baru: Accuracy = (18.342 + 26.912) ÷ 47.074 = **96,13%**; Precision = 18.342 ÷ 18.400 = **99,68%**; Recall = 18.342 ÷ 20.104 = **91,24%**.

**Feature importance** menunjukkan kontribusi global tiap fitur (jumlah seluruh fitur = 100%). Ini gambaran umum perilaku model, bukan penjelasan untuk satu URL tertentu, dan tidak menunjukkan arah pengaruh (mendorong ke phishing atau legitimate).

**Skor model** pada halaman Deteksi adalah probabilitas yang dihasilkan Random Forest (rata-rata suara pohon), bukan jaminan kebenaran.

---

## Cara Kerja Halaman Aplikasi

- **Pemuatan model:** `load_model()` memakai `@st.cache_resource` dan menyertakan waktu modifikasi file sebagai kunci cache, sehingga model dimuat ulang otomatis bila `train_model.py` dijalankan lagi.
- **Model belum ada:** aplikasi menampilkan pesan *"Model belum tersedia. Jalankan python train_model.py terlebih dahulu."* lalu berhenti.
- **Form deteksi:** memakai `st.form`; URL hanya diproses saat tombol ditekan.
- **Grafik cincin:** bagian hijau = probabilitas Legitimate, oranye = probabilitas Phishing; angka di tengah = skor kelas yang terpilih.
- **Format angka:** persentase dan ribuan memakai format Indonesia (`96,13%`, `296.176`).
- **Tampilan:** gaya diambil dari `assets/dashboard.css`.

---

## Penjelasan Setiap File

| File | Peran |
|---|---|
| `app.py` | Antarmuka Streamlit: halaman Deteksi URL dan Evaluasi Model |
| `feature_extraction.py` | `FEATURE_COLUMNS`, `SUSPICIOUS_WORDS`, `suffix_rules()`, `domain_parts()`, `normalize_url()`, `analyze_url()` |
| `train_model.py` | `prepare()`, `make_variants()`, `evaluate()`, `export_charts()`, `main()` |
| `inspect_dataset.py` | Menampilkan jumlah baris/kolom, nama kolom, missing value, duplikasi (baris dan URL), distribusi label, dan contoh URL tiap kelas |

---

## Pemecahan Masalah

| Masalah | Solusi |
|---|---|
| "Model belum tersedia" | Jalankan `python train_model.py` |
| `FileNotFoundError` dataset | Pastikan `dataset/PhiUSIIL_Phishing_URL_Dataset.csv` ada |
| `FileNotFoundError` `public_suffix_list.dat.gz` | Pastikan file ada di folder `assets/` |
| `FileNotFoundError` `evaluation_metrics.json` | Jalankan ulang `train_model.py` sampai tampil "Selesai." |
| Peringatan "Masukkan satu URL tanpa spasi." | Hapus spasi di awal/tengah URL dan jangan pakai `\` |
| `TypeError` pada `st.columns(... vertical_alignment ...)` | Perbarui Streamlit: `pip install -U streamlit` |
| Port 8501 terpakai | `streamlit run app.py --server.port 8502` |

---

## Keterbatasan

1. **Hanya analisis teks URL.** Tidak memeriksa isi halaman, sertifikat SSL, umur domain, atau reputasi.
2. **Ketergantungan tinggi pada `IsHTTPS`** (±37–38%). Banyak situs phishing modern sudah memakai HTTPS, sehingga fitur ini dapat kurang membedakan seiring waktu.
3. **Recall Domain baru 91,24%**: sekitar 1 dari 11 URL phishing pada domain baru dapat lolos.
4. **URL tanpa skema** otomatis dianggap `http://` (mengubah `IsHTTPS` dan `URLLength`).
5. **URL pendek** (mis. bit.ly) menyembunyikan tujuan asli; aplikasi tidak mengikuti redirect.
6. **Bergantung pada dataset.** Hasil dapat berbeda pada data dengan distribusi lain (negara, bahasa, tren phishing terbaru).
7. **Bukan pengganti perlindungan lain.** Gunakan bersama antivirus, Safe Browsing, dan kewaspadaan pengguna.

---

## Pengembangan Selanjutnya

- Fitur berbasis konten halaman, WHOIS/umur domain, dan sertifikat SSL.
- Membandingkan model lain (Gradient Boosting, XGBoost, LightGBM).
- Menyetel ambang keputusan untuk menaikkan recall.
- Penjelasan per-URL (mis. SHAP).
- Ekstensi browser dan API.
- Deploy ke Streamlit Community Cloud.
