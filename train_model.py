import json
import random
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

import joblib
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from sklearn.metrics import ConfusionMatrixDisplay
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import StratifiedGroupKFold, train_test_split

from feature_extraction import analyze_url, FEATURE_COLUMNS

ROOT = Path(__file__).resolve().parent
SEED = 42


def make_variants(urls):
    """Membuat variasi URL legitimate (subdomain, path, parameter) untuk data latih."""
    rng = random.Random(SEED)
    rows = []
    for url in urls:
        try:
            parsed = urlparse(url if "://" in url else "http://" + url)
            host = parsed.netloc
            if host.startswith("www."):
                host = rng.choice(["www.", "", "portal.", "mail.", "info.", "sistem."]) + host[4:]
            path = rng.choice(["", "/", "/about", "/news/2025/artikel-12", "/?home=1",
                               "/index.php?id=25", "/search?q=info&page=2", "/login"])
            features, _, _ = analyze_url(f"{parsed.scheme}://{host}{path}")
        except ValueError:
            continue
        rows.append(tuple(features[name] for name in FEATURE_COLUMNS))
    return pd.DataFrame(rows, columns=FEATURE_COLUMNS)


def prepare():
    df = pd.read_csv(ROOT / "dataset/PhiUSIIL_Phishing_URL_Dataset.csv", usecols=["URL", "label"])
    counts = {"raw": len(df)}
    df["URL"] = df["URL"].str.strip()
    clean = df[df["URL"].notna() & df["URL"].ne("") & df["label"].isin([0, 1])]
    counts["missing_or_label"] = len(df) - len(clean)
    conflict = clean.groupby("URL")["label"].transform("nunique").gt(1)
    counts["conflicts"] = int(conflict.sum())
    unique = clean[~conflict].drop_duplicates("URL")
    counts["duplicates"] = len(clean) - counts["conflicts"] - len(unique)
    rows, labels, groups, kept = [], [], [], []
    errors = Counter()
    for url, label in unique[["URL", "label"]].itertuples(index=False, name=None):
        try:
            features, _, group = analyze_url(url)
        except ValueError as error:
            errors[str(error)] += 1
            continue
        rows.append(tuple(features[name] for name in FEATURE_COLUMNS))
        labels.append(int(label))
        groups.append(group)
        kept.append(url)
    counts.update(valid=len(rows), invalid=sum(errors.values()), reasons=dict(errors))
    return (pd.DataFrame(rows, columns=FEATURE_COLUMNS), pd.Series(labels),
            pd.Series(groups), pd.Series(kept), counts)


def evaluate(x, y, groups, urls, train, test):
    model = RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=SEED, n_jobs=-1)
    # Variasi hanya dibuat dari data latih, data uji tetap asli
    extra = make_variants(urls.iloc[train][y.iloc[train] == 1])
    x_train = pd.concat([x.iloc[train], extra], ignore_index=True)
    y_train = pd.concat([y.iloc[train], pd.Series([1] * len(extra))], ignore_index=True)
    model.fit(x_train, y_train)
    actual = y.iloc[test]
    pred = model.predict(x.iloc[test])
    precision, recall, f1, _ = precision_recall_fscore_support(actual, pred, average="binary", pos_label=0)
    result = dict(accuracy=accuracy_score(actual, pred), precision=precision, recall=recall, f1=f1,
                  matrix=confusion_matrix(actual, pred, labels=[0, 1]).tolist(),
                  importance=dict(sorted(zip(FEATURE_COLUMNS, model.feature_importances_), key=lambda p: -p[1])),
                  train=len(x_train), test=len(test), overlap=len(set(groups.iloc[train]) & set(groups.iloc[test])))
    return model, result


def export_charts(result):
    folder = ROOT / "reports"
    importance = pd.Series(result["importance"], name="Importance")
    importance.rename_axis("Feature").to_csv(folder / "feature_importance.csv")
    figure = Figure(figsize=(8, 6), layout="constrained")
    axis = figure.subplots()
    importance.head(15).sort_values().plot.barh(ax=axis, color="#3477d4")
    axis.set_title("Feature importance · Domain baru")
    figure.savefig(folder / "feature_importance.png", dpi=130)
    figure = Figure(figsize=(5, 4), layout="constrained")
    ConfusionMatrixDisplay(np.asarray(result["matrix"]), display_labels=["Phishing", "Legitimate"]).plot(
        ax=figure.subplots(), cmap="Blues", values_format="d")
    figure.savefig(folder / "confusion_matrix.png", dpi=130)


def main():
    x, y, groups, urls, cleaning = prepare()
    splits = {"acak": train_test_split(x.index, test_size=0.2, stratify=y, random_state=SEED),
              "domain": next(StratifiedGroupKFold(5, shuffle=True, random_state=SEED).split(x, y, groups))}
    reports = {}
    (ROOT / "models").mkdir(exist_ok=True)
    (ROOT / "reports").mkdir(exist_ok=True)
    for name, (train, test) in splits.items():
        print("Melatih:", name, flush=True)
        model, reports[name] = evaluate(x, y, groups, urls, train, test)
        if name == "domain":
            assert reports[name]["overlap"] == 0
            joblib.dump(model, ROOT / "models/random_forest_model.pkl", compress=3)
        del model
    export_charts(reports["domain"])
    (ROOT / "reports/evaluation_metrics.json").write_text(json.dumps({"cleaning": cleaning, "splits": reports}, indent=2))
    print("Selesai.")


if __name__ == "__main__":
    main()