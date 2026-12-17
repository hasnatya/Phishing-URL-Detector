# 🛡️ Phishing URL Detector

Aplikasi web untuk **mendeteksi URL phishing menggunakan Machine Learning (Random Forest)**. Pengguna memasukkan sebuah URL, lalu aplikasi mengekstraksi fitur dari URL tersebut dan memprediksi apakah URL itu **phishing** atau **legitimate**. Aplikasi juga memiliki halaman **Evaluasi Model** yang menampilkan kinerja model secara transparan.

Aplikasi dibangun dengan **Streamlit** dan berjalan secara default di `http://localhost:8501`.

---

## 📑 Daftar Isi

1. [Latar Belakang](#-latar-belakang)
2. [Fitur Aplikasi](#-fitur-aplikasi)
3. [Cara Kerja Sistem](#-cara-kerja-sistem)
4. [Fitur (Feature) yang Digunakan Model](#-fitur-feature-yang-digunakan-model)
5. [Algoritma: Random Forest](#-algoritma-random-forest)
6. [Dataset dan Pembagian Data](#-dataset-dan-pembagian-data)
7. [Skenario Evaluasi](#-skenario-evaluasi)
8. [Hasil Evaluasi](#-hasil-evaluasi)
9. [Cara Membaca Confusion Matrix](#-cara-membaca-confusion-matrix)
10. [Cara Membaca Feature Importance](#-cara-membaca-feature-importance)
11. [Struktur Proyek](#-struktur-proyek)
12. [Instalasi](#-instalasi)
13. [Cara Menjalankan](#-cara-menjalankan)
14. [Cara Menggunakan Aplikasi](#-cara-menggunakan-aplikasi)
15. [Melatih Ulang Model](#-melatih-ulang-model)
16. [Keterbatasan](#-keterbatasan)
17. [Pengembangan Selanjutnya](#-pengembangan-selanjutnya)

---

## Latar Belakang

**Phishing** adalah serangan siber yang menipu korban agar mengunjungi situs palsu yang meniru situs resmi (bank, e-commerce, media sosial, dan sebagainya) untuk mencuri data sensitif seperti kata sandi, nomor kartu, atau OTP.

Pendekatan klasik berupa *blacklist* (daftar URL berbahaya) tidak mampu mengenali URL phishing yang baru dibuat. Proyek ini memakai pendekatan **berbasis pembelajaran mesin**: model belajar pola struktural dari URL (panjang, jumlah angka, penggunaan HTTPS, jumlah subdomain, dan lain-lain) sehingga dapat memprediksi URL yang **belum pernah dilihat sebelumnya**.

---

## Fitur Aplikasi

Aplikasi memiliki dua halaman yang dapat dipilih dari sidebar:

### 1. Deteksi URL
- Input URL yang ingin diperiksa.
- Ekstraksi fitur dari URL secara otomatis.
- Prediksi model: **Phishing** atau **Legitimate**.
- Model yang dipakai pada halaman ini adalah model skenario **Domain baru** (lihat [Skenario Evaluasi](#-skenario-evaluasi)).

### 2. Evaluasi Model
- Menampilkan status **"Model siap digunakan"**.
- Pilihan **Skenario evaluasi**: *Domain baru* dan *Acak berstrata*.
- Empat kartu metrik: **Accuracy, Precision phishing, Recall phishing, F1-score phishing**.
- **Confusion matrix** interaktif.
- **Feature importance** (8 fitur dengan kontribusi global tertinggi).
- **Ringkasan evaluasi** (berapa phishing terdeteksi dan terlewat).
- **Pembagian data** (jumlah data latih dan uji, serta pengecekan tumpang-tindih domain).

---

## Cara Kerja Sistem

Alur kerja secara menyeluruh:

```
URL dari pengguna
      │
      ▼
┌──────────────────────┐
│ 1. Parsing URL       │  memecah URL: skema, domain, subdomain, path, query
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│ 2. Ekstraksi fitur   │  menghitung fitur numerik/biner dari URL
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│ 3. Model Random      │  banyak pohon keputusan memberi "suara"
│    Forest            │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│ 4. Hasil prediksi    │  Phishing / Legitimate
└──────────────────────┘
```

**Langkah demi langkah:**

1. **Input.** Pengguna memasukkan URL pada halaman *Deteksi URL*.
2. **Parsing.** URL dipecah menjadi komponen-komponennya: protokol (`http`/`https`), domain, subdomain, path, dan parameter.
3. **Ekstraksi fitur.** Dari komponen tersebut dihitung fitur-fitur seperti panjang URL, panjang domain, jumlah dan rasio digit, jumlah karakter khusus, ada tidaknya tanda hubung (`-`), jumlah subdomain, serta apakah URL memakai HTTPS.
4. **Prediksi.** Vektor fitur dimasukkan ke model Random Forest yang telah dilatih. Setiap pohon memberi suara, dan kelas dengan suara terbanyak menjadi hasil akhir.
5. **Output.** Aplikasi menampilkan hasil klasifikasi kepada pengguna.

> Penting: model hanya menganalisis **bentuk/struktur URL**. Model tidak membuka halaman web dan tidak memeriksa isi situs. `

---

## Fitur (Feature) yang Digunakan Model

Dari halaman evaluasi, delapan fitur dengan kontribusi global tertinggi adalah sebagai berikut.

| Fitur | Arti |
|---|---|
| `IsHTTPS` | Apakah URL memakai protokol HTTPS (1 = ya, 0 = tidak) |
| `DomainLength` | Panjang nama domain (jumlah karakter) |
| `DegitRatioInURL` | Rasio digit terhadap seluruh karakter URL |
| `NoOfDegitsInURL` | Jumlah karakter digit (angka) dalam URL |
| `NoOfOtherSpecialCharsInURL` | Jumlah karakter khusus lain dalam URL (di luar karakter yang dihitung terpisah) |
| `URLLength` | Panjang total URL |
| `HasHyphen` | Apakah URL mengandung tanda hubung `-` |
| `NoOfSubDomain` | Jumlah subdomain |
| `NoOfLettersInURL` | Jumlah huruf dalam URL |

> Nama fitur seperti `DegitRatioInURL` dan `NoOfDegitsInURL` ditulis apa adanya sesuai nama kolom pada aplikasi (ejaan *Degit* mengikuti sumber data).

**Intuisi mengapa fitur ini berguna:**

- **HTTPS:** pada data ini, status HTTPS menjadi pembeda paling kuat (kontribusi ±37%).
- **Panjang dan jumlah digit:** URL phishing sering panjang, penuh angka acak, atau meniru domain asli dengan tambahan karakter.
- **Tanda hubung dan subdomain:** teknik umum untuk meniru nama merek, misalnya `bank-login-secure.contoh.com`.

---

## Algoritma: Random Forest

**Random Forest** adalah metode *ensemble learning* yang membangun banyak **pohon keputusan (decision tree)**, masing-masing dilatih pada sampel data dan subset fitur yang berbeda. Hasil akhir ditentukan lewat **voting mayoritas**.

Alasan memilih Random Forest:

- Tahan terhadap *overfitting* dibanding satu pohon keputusan.
- Mampu menangani fitur numerik dan biner sekaligus.
- Memberikan **feature importance** sehingga model dapat dijelaskan.
- Cepat saat prediksi, cocok untuk aplikasi interaktif.

---

## Dataset dan Pembagian Data

Pada skenario **Domain baru**, pembagian data adalah:

| Bagian | Jumlah URL |
|---|---|
| Data latih | **296.176** |
| Data uji | **47.074** |
| **Total** | **343.250** |

Komposisi data uji (dari confusion matrix):

| Kelas | Jumlah di data uji |
|---|---|
| Phishing | 20.104 |
| Legitimate | 26.970 |

Dan **jumlah domain yang muncul di kedua kelompok (latih dan uji) = 0**. Artinya tidak ada kebocoran data (*data leakage*) antar domain.

`[ISI: nama dan sumber dataset, link unduhan, cara pelabelan, proses pembersihan data (duplikat, nilai kosong), dan kolom yang dipakai]`

---

## Skenario Evaluasi

Halaman Evaluasi Model menyediakan dua skenario yang menjawab pertanyaan berbeda.

### 1. Domain baru (model yang dipakai pada halaman Deteksi)

Data dibagi **berdasarkan domain**: domain yang ada di data uji **tidak pernah muncul** di data latih (terkonfirmasi: *domain yang muncul di kedua kelompok: 0*).

- **Tujuan:** mengukur kemampuan model mengenali phishing pada **domain yang benar-benar baru**, kondisi yang paling mirip dunia nyata.
- **Sifat:** lebih ketat dan lebih jujur, sehingga angkanya lebih rendah.
- Model inilah yang digunakan di halaman **Deteksi URL** (tertulis di aplikasi: *"Model yang digunakan pada halaman deteksi"*).

### 2. Acak berstrata (model pembanding)

Data dibagi secara **acak dengan rasio 80:20** dan **berstrata** (proporsi phishing dan legitimate dijaga sama di data latih dan uji).

- **Tujuan:** sebagai **pembanding**. Domain yang sama bisa muncul di data latih dan uji.
- **Sifat:** angkanya lebih tinggi karena model dapat "mengenali" domain yang pernah dilihat.
- Tertulis di aplikasi: *"Model pembanding dengan pembagian acak 80:20"*.

> **Mengapa dua skenario?** Skor tinggi pada pembagian acak bisa terlalu optimis. Dengan skenario *Domain baru*, terlihat bahwa performa turun (terutama recall), dan itulah gambaran realistis saat model menghadapi domain asing.

---

## Hasil Evaluasi

### Perbandingan metrik

| Metrik | Domain baru | Acak berstrata |
|---|---|---|
| **Accuracy** | 96,13% | 98,19% |
| **Precision phishing** | 99,68% | 99,72% |
| **Recall phishing** | 91,24% | 96,04% |
| **F1-score phishing** | 95,27% | 97,85% |

### Confusion matrix

**Skenario Domain baru**

| Aktual \ Prediksi | Phishing | Legitimate |
|---|---|---|
| **Phishing** | 18.342 | 1.762 |
| **Legitimate** | 58 | 26.912 |

**Skenario Acak berstrata**

| Aktual \ Prediksi | Phishing | Legitimate |
|---|---|---|
| **Phishing** | 19.308 | 796 |
| **Legitimate** | 54 | 26.916 |

### Ringkasan evaluasi (Domain baru)

> Dari **20.104** URL phishing pada data uji, **18.342** dikenali dan **1.762** terlewat.

### Feature importance

| Peringkat | Domain baru | Kontribusi | Acak berstrata | Kontribusi |
|---|---|---|---|---|
| 1 | IsHTTPS | 37,67% | IsHTTPS | 37,91% |
| 2 | DomainLength | 8,23% | DomainLength | 9,46% |
| 3 | DegitRatioInURL | 8,12% | DegitRatioInURL | 7,68% |
| 4 | NoOfDegitsInURL | 7,70% | NoOfDegitsInURL | 7,49% |
| 5 | NoOfOtherSpecialCharsInURL | 6,03% | NoOfOtherSpecialCharsInURL | 5,73% |
| 6 | URLLength | 5,55% | URLLength | 5,51% |
| 7 | HasHyphen | 5,11% | NoOfSubDomain | 4,92% |
| 8 | NoOfSubDomain | 4,44% | NoOfLettersInURL | 4,43% |

### Interpretasi hasil

- **Precision phishing sangat tinggi (≈99,7%).** Jika model bilang sebuah URL phishing, hampir pasti benar. *False alarm* sangat sedikit (hanya 58 URL legitimate yang salah ditandai pada skenario Domain baru).
- **Recall lebih rendah pada Domain baru (91,24%).** Sekitar 8,76% phishing pada domain baru lolos terdeteksi (1.762 dari 20.104). Ini adalah kelemahan utama dan harga dari menguji pada domain yang belum pernah dilihat.
- **Selisih antar skenario** (accuracy 96,13% vs 98,19%) menunjukkan pembagian acak memberi gambaran yang terlalu optimis.
- **IsHTTPS mendominasi** (±37–38%) di kedua skenario, sehingga model sangat bergantung pada fitur ini. Lihat bagian [Keterbatasan](#-keterbatasan).

---

## Cara Membaca Confusion Matrix

Pada aplikasi, **baris = label asli (aktual)** dan **kolom = prediksi model**.

| Istilah | Arti | Contoh (Domain baru) |
|---|---|---|
| **TP** (True Positive) | Phishing, diprediksi phishing | 18.342 |
| **FN** (False Negative) | Phishing, diprediksi legitimate (**terlewat**) | 1.762 |
| **FP** (False Positive) | Legitimate, diprediksi phishing (**salah alarm**) | 58 |
| **TN** (True Negative) | Legitimate, diprediksi legitimate | 26.912 |

Rumus metrik (kelas positif = phishing):

```
Accuracy  = (TP + TN) / (TP + TN + FP + FN)
Precision = TP / (TP + FP)
Recall    = TP / (TP + FN)
F1-score  = 2 × (Precision × Recall) / (Precision + Recall)
```

Contoh perhitungan skenario **Domain baru**:

```
Accuracy  = (18.342 + 26.912) / 47.074 = 96,13%
Precision = 18.342 / (18.342 + 58)     = 99,68%
Recall    = 18.342 / (18.342 + 1.762)  = 91,24%
F1-score  = 2 × (0,9968 × 0,9124) / (0,9968 + 0,9124) = 95,27%
```

---

## Cara Membaca Feature Importance

*Feature importance* menunjukkan **seberapa besar kontribusi tiap fitur** terhadap keputusan model secara keseluruhan (global). Semua kontribusi dijumlahkan menjadi 100%.

- Makin tinggi persentase, makin sering dan makin efektif fitur tersebut dipakai pohon-pohon untuk memisahkan phishing dari legitimate.
- Ini **bukan** penjelasan untuk satu URL tertentu, melainkan gambaran umum perilaku model.
- Aplikasi hanya menampilkan **delapan fitur teratas**.
- Importance tidak menyatakan arah hubungan (apakah fitur membuat URL lebih mungkin phishing atau legitimate).

---

## Struktur Proyek

```
Phishing-URL-Detector/
├── app.py                  
├── requirements.txt       
├── data/                  
├── models/               
├── notebooks/            
├── assets/                
└── README.md
```

---

## Instalasi

### Prasyarat
- Python 3.9 atau lebih baru
- `pip`
- Git

### Langkah

```bash
# 1. Clone repositori
git clone https://github.com/hasnatya/Phishing-URL-Detector.git
cd Phishing-URL-Detector

# 2. (Disarankan) buat virtual environment
python -m venv venv

# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

# 3. Pasang dependensi
pip install -r requirements.txt
```

Pustaka utama yang umumnya dibutuhkan :

| Pustaka | Fungsi |
|---|---|
| `streamlit` | Antarmuka web |
| `scikit-learn` | Random Forest dan metrik evaluasi |
| `pandas`, `numpy` | Pengolahan data |
| `joblib` | Menyimpan/memuat model |
| `matplotlib` | Melakukan Plotiing model dan data |

---

## Cara Menjalankan

```bash
streamlit run app.py
```

Lalu buka browser ke:

```
http://localhost:8501
```

Jika port 8501 sudah terpakai:

```bash
streamlit run app.py --server.port 8502
```

---

## Cara Menggunakan Aplikasi

### Halaman Deteksi URL
1. Pilih **Deteksi URL** di sidebar.
2. Masukkan URL lengkap (contoh: `https://unesa.ac.id`).
3. Jalankan deteksi.
4. Baca hasil: **Phishing** atau **Legitimate**.

### Halaman Evaluasi Model
1. Pilih **Evaluasi Model** di sidebar.
2. Pada **Skenario evaluasi**, pilih:
   - **Domain baru**: model yang dipakai pada halaman Deteksi.
   - **Acak berstrata**: model pembanding (split acak 80:20).
3. Lihat kartu metrik, confusion matrix, feature importance, ringkasan evaluasi, dan pembagian data.

---

## Melatih Ulang Model

Garis besar proses pelatihan:

1. **Muat dataset** URL berlabel (phishing / legitimate).
2. **Ekstraksi/pemilihan fitur** seperti pada bagian [Fitur](#-fitur-feature-yang-digunakan-model).
3. **Bagi data:**
   - *Domain baru*: pembagian berdasarkan domain (misalnya `GroupShuffleSplit` dari scikit-learn) agar tidak ada domain yang sama di data latih dan uji.
   - *Acak berstrata*: `train_test_split(test_size=0.2, stratify=y)`.
4. **Latih** `RandomForestClassifier` pada data latih.
5. **Evaluasi** pada data uji: accuracy, precision, recall, F1, confusion matrix, feature importance.
6. **Simpan** model ke berkas agar dimuat oleh aplikasi Streamlit.

---

## Keterbatasan

1. **Hanya analisis struktur URL.** Model tidak membuka halaman, tidak membaca isi, dan tidak memeriksa sertifikat atau umur domain.
2. **Ketergantungan tinggi pada `IsHTTPS`** (±37–38%). Pada kenyataannya banyak situs phishing modern sudah memakai HTTPS, sehingga fitur ini bisa kurang membedakan di masa depan, dan performa dapat turun jika pola data berubah.
3. **Recall pada domain baru 91,24%.** Sekitar 1 dari 11 URL phishing pada domain baru bisa lolos.
4. **Bukan pengganti perlindungan keamanan lain.** Gunakan sebagai alat bantu, bersama antivirus, *Safe Browsing*, dan kewaspadaan pengguna.
5. **Performa bergantung pada dataset.** Hasil dapat berbeda pada data dengan distribusi yang berbeda (negara, bahasa, tren phishing terbaru).
6. **URL yang dipendekkan** (misalnya bit.ly) dapat menyembunyikan struktur URL asli. `[ISI: apakah ditangani atau tidak]`

---

## Pengembangan Selanjutnya

- Menambah fitur berbasis konten halaman, WHOIS/umur domain, dan sertifikat SSL.
- Menguji model lain (Gradient Boosting, XGBoost, LightGBM) sebagai pembanding.
- Menyetel ambang batas (*threshold*) untuk menaikkan recall.
- Menampilkan probabilitas dan penjelasan per-URL (mis. SHAP).
- Ekstensi browser dan API untuk integrasi.
- Deploy ke Streamlit Community Cloud.
