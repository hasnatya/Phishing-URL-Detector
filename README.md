# Phishing URL Detector

Aplikasi Streamlit untuk klasifikasi teks URL menggunakan Random Forest. Dataset PhiUSIIL, model terlatih, daftar akhiran domain, dan hasil evaluasi disertakan. Kelas 0 berarti phishing, kelas 1 berarti legitimate.

## Menjalankan di Windows

Ekstrak ZIP. Buka folder yang berisi app.py di VS Code. Jalankan perintah berikut di terminal PowerShell dengan Python 3.12 terpasang.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Menggunakan aplikasi

Di Deteksi URL, masukkan alamat HTTP/HTTPS dan pilih Periksa URL. Alamat tanpa skema diproses sebagai HTTP. Skor berasal dari predict_proba. Hasil menggambarkan pola teks URL. Aplikasi tidak memeriksa isi situs dan tidak dapat menjamin keamanannya.

Di Evaluasi Model, pilih Domain baru untuk melihat model yang digunakan aplikasi, atau Acak berstrata untuk model pembanding. Precision, recall dan F1 dihitung untuk kelas phishing. Grafik kepentingan fitur mewakili keseluruhan model.

## Mengulang pelatihan

```powershell
.\.venv\Scripts\python.exe train_model.py
```

Pelatihan membaca kolom URL dan label dari dataset asli. Skrip mengeluarkan baris kosong, label tidak valid, URL dengan konflik label, duplikat teks URL dan input yang gagal validasi. Jumlah baris dicatat untuk setiap tahap. Fitur pelatihan dan deteksi dihitung oleh analyze_url yang sama.

Dua Random Forest dilatih dengan 300 pohon, class_weight balanced dan seed 42. Pembanding menggunakan pembagian acak berstrata 80:20. Evaluasi domain baru menggunakan satu fold uji dari StratifiedGroupKFold dengan lima fold. Semua subdomain dari domain terdaftar yang sama berada di satu kelompok. Untuk alamat IP, kunci kelompok adalah IP yang dinormalisasi. Daftar Public Suffix List lokal memakai aturan ICANN termasuk wildcard dan pengecualian, sehingga subdomain platform bersama tetap dikelompokkan di bawah domain induk terdaftar.

Model dari skenario domain baru disimpan di models/random_forest_model.pkl. Kedua evaluasi disimpan di reports/evaluation_metrics.json. Evaluasi mengukur dua pembagian pada dataset PhiUSIIL yang sama. Hasil pada trafik terkini dapat berbeda.

Daftar akhiran domain di assets/public_suffix_list.dat.gz berasal dari Public Suffix List (publicsuffix.org) dan memuat pemberitahuan lisensi MPL 2.0.
