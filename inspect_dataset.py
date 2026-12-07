import pandas as pd

DATASET_PATH = "dataset/PhiUSIIL_Phishing_URL_Dataset.csv"

print("Membaca dataset...")

df = pd.read_csv(DATASET_PATH)

print("\n========== INFORMASI DATASET ==========")

print("Jumlah baris:", df.shape[0])
print("Jumlah kolom:", df.shape[1])

print("\nNama seluruh kolom:")
print(df.columns.tolist())

print("\n========== MISSING VALUES ==========")

print("Total missing values:", df.isnull().sum().sum())

print("\n========== DUPLIKASI DATA ==========")

print("Duplikasi seluruh baris:", df.duplicated().sum())
print("Duplikasi URL:", df["URL"].duplicated().sum())

print("\n========== DISTRIBUSI LABEL ==========")

print(df["label"].value_counts())

print("\nPersentase label:")
print(
    (df["label"].value_counts(normalize=True) * 100).round(2)
)

print("\n========== CONTOH URL ==========")

print("\nLabel 0:")
print(df[df["label"] == 0]["URL"].head())

print("\nLabel 1:")
print(df[df["label"] == 1]["URL"].head())

print("\n========== SELESAI ==========")