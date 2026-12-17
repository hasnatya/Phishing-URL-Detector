import json
import random
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

import joblib
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    confusion_matrix,
    precision_recall_fscore_support,
)
from sklearn.model_selection import StratifiedGroupKFold, train_test_split
from feature_extraction import FEATURE_COLUMNS, analyze_url


ROOT = Path(__file__).resolve().parent
DATASET_PATH = ROOT / "dataset/PhiUSIIL_Phishing_URL_Dataset.csv"
MODEL_DIR = ROOT / "models"
REPORT_DIR = ROOT / "reports"
MODEL_PATH = MODEL_DIR / "random_forest_model.pkl"

SEED = 42
N_ESTIMATORS = 300
TEST_SIZE = 0.2
N_FOLDS = 5

PHISHING, LEGITIMATE = 0, 1

WWW_REPLACEMENTS = ["www.", "", "portal.", "mail.", "info.", "sistem."]
PATH_VARIANTS = ["", "/", "/about", "/news/2025/artikel-12", "/?home=1",
                 "/index.php?id=25", "/search?q=info&page=2", "/login"]


def to_feature_row(features):
    return tuple(features[name] for name in FEATURE_COLUMNS)


def make_variants(urls):
    rng = random.Random(SEED)
    rows = []
    for url in urls:
        try:
            parsed = urlparse(url if "://" in url else "http://" + url)
            host = parsed.netloc
            if host.startswith("www."):
                host = rng.choice(WWW_REPLACEMENTS) + host[4:]
            path = rng.choice(PATH_VARIANTS)
            features, _, _ = analyze_url(f"{parsed.scheme}://{host}{path}")
        except ValueError:
            continue
        rows.append(to_feature_row(features))
    return pd.DataFrame(rows, columns=FEATURE_COLUMNS)


def prepare():
    df = pd.read_csv(DATASET_PATH, usecols=["URL", "label"])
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
        rows.append(to_feature_row(features))
        labels.append(int(label))
        groups.append(group)
        kept.append(url)

    counts.update(valid=len(rows), invalid=sum(errors.values()), reasons=dict(errors))
    return (
        pd.DataFrame(rows, columns=FEATURE_COLUMNS),
        pd.Series(labels),
        pd.Series(groups),
        pd.Series(kept),
        counts,
    )

def evaluate(x, y, groups, urls, train, test):
   
    model = RandomForestClassifier(
        n_estimators=N_ESTIMATORS, class_weight="balanced",
        random_state=SEED, n_jobs=-1,
    )

    extra = make_variants(urls.iloc[train][y.iloc[train] == LEGITIMATE])
    x_train = pd.concat([x.iloc[train], extra], ignore_index=True)
    y_train = pd.concat(
        [y.iloc[train], pd.Series([LEGITIMATE] * len(extra))], ignore_index=True)
    model.fit(x_train, y_train)

    actual = y.iloc[test]
    pred = model.predict(x.iloc[test])
    precision, recall, f1, _ = precision_recall_fscore_support(
        actual, pred, average="binary", pos_label=PHISHING)
    importance = sorted(zip(FEATURE_COLUMNS, model.feature_importances_),
                        key=lambda pair: -pair[1])

    result = {
        "accuracy": accuracy_score(actual, pred),
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "matrix": confusion_matrix(actual, pred, labels=[PHISHING, LEGITIMATE]).tolist(),
        "importance": dict(importance),
        "train": len(x_train),
        "test": len(test),
        "overlap": len(set(groups.iloc[train]) & set(groups.iloc[test])),
    }
    return model, result



def export_charts(result):
    importance = pd.Series(result["importance"], name="Importance")
    importance.rename_axis("Feature").to_csv(REPORT_DIR / "feature_importance.csv")

    figure = Figure(figsize=(8, 6), layout="constrained")
    axis = figure.subplots()
    importance.head(15).sort_values().plot.barh(ax=axis, color="#3477d4")
    axis.set_title("Feature importance · Domain baru")
    figure.savefig(REPORT_DIR / "feature_importance.png", dpi=130)

    figure = Figure(figsize=(5, 4), layout="constrained")
    ConfusionMatrixDisplay(
        np.asarray(result["matrix"]), display_labels=["Phishing", "Legitimate"],
    ).plot(ax=figure.subplots(), cmap="Blues", values_format="d")
    figure.savefig(REPORT_DIR / "confusion_matrix.png", dpi=130)


def main():
    x, y, groups, urls, cleaning = prepare()

    splits = {
        "acak": train_test_split(x.index, test_size=TEST_SIZE, stratify=y, random_state=SEED),
        "domain": next(StratifiedGroupKFold(
            N_FOLDS, shuffle=True, random_state=SEED).split(x, y, groups)),
    }

    MODEL_DIR.mkdir(exist_ok=True)
    REPORT_DIR.mkdir(exist_ok=True)

    reports = {}
    for name, (train, test) in splits.items():
        print("Melatih:", name, flush=True)
        model, reports[name] = evaluate(x, y, groups, urls, train, test)
        if name == "domain":
            assert reports[name]["overlap"] == 0
            joblib.dump(model, MODEL_PATH, compress=3)
        del model

    export_charts(reports["domain"])
    metrics = {"cleaning": cleaning, "splits": reports}
    (REPORT_DIR / "evaluation_metrics.json").write_text(json.dumps(metrics, indent=2))
    print("Selesai.")


if __name__ == "__main__":
    main()