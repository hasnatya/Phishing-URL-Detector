
import json
from html import escape
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from feature_extraction import analyze_url, FEATURE_COLUMNS

ROOT = Path(__file__).resolve().parent

st.set_page_config(
    page_title="Phishing URL Detector",
    page_icon="🛡️",
    layout="wide"
)


def html(content):
    st.markdown(content, unsafe_allow_html=True)


def panel(title, body, extra=""):
    html(
        f'<section class="panel {extra}">'
        f'<h3>{title}</h3>{body}'
        '</section>'
    )


def percent(value):
    return f"{value * 100:.2f}%".replace(".", ",")


def number(value):
    return f"{value:,}".replace(",", ".")


@st.cache_resource
def load_model(path, modified):
    return joblib.load(path)


def hero(title, description):
    html(
        f'<header class="hero">'
        f'<div class="hero-copy">'
        f'<span class="badge">● &nbsp; Model siap digunakan</span>'
        f'<h1>{title}</h1>'
        f'<p>{description}</p>'
        f'</div>'
        f'<div class="laptop" aria-hidden="true">'
        f'◎<span class="shield">✓</span>'
        f'</div>'
        f'</header>'
    )


def bar(label, value, color, kind="score-row", scale=1):
    return (
        f'<div class="{kind}">'
        f'<span>{escape(label)}</span>'
        f'<div class="track">'
        f'<i style="width:{100 * value / scale:.3f}%;background:{color}"></i>'
        f'</div>'
        f'<b>{percent(value)}</b>'
        f'</div>'
    )


def detection(model):
    hero(
        "Phishing URL Detector",
        "Periksa karakteristik tautan sebelum kamu membukanya."
    )

    with st.form("check"):
        first, last = st.columns(
            [5, 1.4],
            vertical_alignment="bottom"
        )

        url = first.text_input(
            "Masukkan URL",
            placeholder="https://www.unesa.ac.id"
        )

        submitted = last.form_submit_button(
            "Periksa URL",
            type="primary",
            use_container_width=True
        )

    if submitted:
        st.session_state.pop("result", None)

        try:
            features, host, _ = analyze_url(url)

        except ValueError as error:
            st.warning(str(error))
            return

        data = pd.DataFrame(
            [features],
            columns=FEATURE_COLUMNS
        )

        scores = dict(
            zip(
                model.classes_,
                model.predict_proba(data)[0]
            )
        )

        label = max(scores, key=scores.get)

        st.session_state.result = (
            host,
            features,
            label,
            scores
        )

    if "result" not in st.session_state:
        st.caption(
            "Analisis dilakukan pada teks URL. "
            "Aplikasi tidak mengunjungi situs tujuan."
        )
        return

    host, features, label, scores = st.session_state.result

    risk = label == 0

    title = (
        "Berpotensi phishing"
        if risk
        else "Tidak terindikasi phishing"
    )

    bars = (
        bar("Legitimate", scores[1], "#229260")
        + bar("Phishing", scores[0], "#ce652c")
    )

    html(
        f'<section class="result {"risk" if risk else ""}">'
        f'<div>'
        f'<small>Hasil pemeriksaan</small>'
        f'<h2>{title}</h2>'
        f'<div class="host">{escape(host)}</div>'
        f'<p>Prediksi berdasarkan teks URL. Isi situs belum diperiksa.</p>'
        f'</div>'
        f'<div>'
        f'<strong>Skor model</strong>'
        f'{bars}'
        f'</div>'
        f'</section>'
    )

    with st.expander("Detail analisis URL", expanded=True):
        yes = lambda flag: "Ya" if flag else "Tidak"

        summary = {
            "Panjang URL": f'{features["URLLength"]} karakter',
            "Jumlah subdomain": features["NoOfSubDomain"],
            "Menggunakan HTTPS": yes(features["IsHTTPS"]),
            "Mengandung angka": yes(features["NoOfDegitsInURL"]),
            "Tanda hubung di hostname": yes(features["HasHyphen"]),
            "Kata dalam daftar pemantauan": features["SuspiciousWordCount"]
        }

        html(
            '<div class="grid">'
            + "".join(
                f'<div><small>{k}</small><strong>{v}</strong></div>'
                for k, v in summary.items()
            )
            + '</div>'
        )

    with st.expander("Lihat semua 25 fitur"):
        rows = "".join(
            f"<tr><td>{name}</td><td>{value:.4g}</td></tr>"
            for name, value in features.items()
        )

        html(
            f"<table>"
            f"<thead><tr><th>Fitur model</th><th>Nilai</th></tr></thead>"
            f"<tbody>{rows}</tbody>"
            f"</table>"
        )

    left, right = st.columns(2)

    with left:
        share = scores[1] * 100

        panel(
            "Visualisasi hasil",
            f'<div class="legend">'
            f'<div class="ring" style="background:conic-gradient(#229260 0 {share}%,#ce652c {share}% 100%)">'
            f'<b>{percent(scores[label])}</b>'
            f'</div>'
            f'<div>Skor kelas terpilih<br>'
            f'<strong>{"Phishing" if risk else "Legitimate"}</strong>'
            f'</div>'
            f'</div>'
        )

    with right:
        tip = (
            "Jika tautan meminta kata sandi atau OTP, buka layanan melalui aplikasi resminya."
            if risk
            else "Cocokkan domain yang tertera dengan alamat resmi layanan."
        )

        panel(
            "Tips keamanan",
            f"<ul>"
            f"<li>{tip}</li>"
            f"<li>Jika ragu, konfirmasikan tautan kepada pengirim melalui jalur lain.</li>"
            f"</ul>"
        )


def evaluation():
    hero(
        "Evaluasi Model",
        "Kinerja Random Forest dalam mengenali URL phishing."
    )

    report = json.loads(
        (ROOT / "reports/evaluation_metrics.json").read_text()
    )

    method = st.radio(
        "Skenario evaluasi",
        ["Domain baru", "Acak berstrata"],
        horizontal=True
    )

    grouped = method == "Domain baru"

    data = report["splits"]["domain" if grouped else "acak"]

    st.caption(
        "Model yang digunakan pada halaman deteksi."
        if grouped
        else "Model pembanding dengan pembagian acak 80:20."
    )

    cols = st.columns(4)

    for col, (key, name, color) in zip(cols, [
        ("accuracy", "Accuracy", "#397ada"),
        ("precision", "Precision phishing", "#27986d"),
        ("recall", "Recall phishing", "#d79932"),
        ("f1", "F1-score phishing", "#8462bf")
    ]):
        with col:
            html(
                f'<div class="panel kpi" style="--accent:{color}">'
                f'<small>{name}</small>'
                f'<b>{percent(data[key])}</b>'
                f'</div>'
            )

    left, right = st.columns(2)

    matrix = data["matrix"]

    with left:
        names = ["Phishing", "Legitimate"]
        cells = ""

        for i, row in enumerate(matrix):
            cells += f"<tr><th>{names[i]}</th>"

            for j, value in enumerate(row):
                style = (
                    "background:#306ab4;color:white"
                    if i == j
                    else "background:#e7eff9;color:#183459"
                )

                cells += (
                    f'<td style="{style}">'
                    f'{number(value)}'
                    f'</td>'
                )

            cells += "</tr>"

        panel(
            "Confusion matrix",
            '<table class="cm">'
            '<thead>'
            '<tr>'
            '<th>Aktual ↓<br>Prediksi →</th>'
            '<th>Phishing</th>'
            '<th>Legitimate</th>'
            '</tr>'
            '</thead>'
            f'<tbody>{cells}</tbody>'
            '</table>'
            '<p>Baris menunjukkan label asli, kolom menunjukkan prediksi model.</p>'
        )

    with right:
        ranked = list(data["importance"].items())[:8]

        panel(
            "Feature importance",
            "".join(
                bar(k, v, "#3676cc", "bar-row", ranked[0][1])
                for k, v in ranked
            )
            + '<p>Delapan fitur dengan kontribusi global tertinggi pada model.</p>'
        )

    left, right = st.columns(2)

    with left:
        panel(
            "Ringkasan evaluasi",
            f'<p>Dari {number(sum(matrix[0]))} URL phishing pada data uji, '
            f'<b>{number(matrix[0][0])}</b> dikenali dan '
            f'<b>{number(matrix[0][1])}</b> terlewat.</p>'
        )

    with right:
        panel(
            "Pembagian data",
            f'<p><b>{number(data["train"])}</b> URL latih · '
            f'<b>{number(data["test"])}</b> URL uji.<br>'
            f'Domain yang muncul di kedua kelompok: '
            f'<b>{number(data["overlap"])}</b>.</p>'
        )

    with st.expander("Rincian pembersihan dataset"):
        c = report["cleaning"]

        for key, label in [
            ("raw", "Baris awal"),
            ("missing_or_label", "URL kosong atau label tidak valid"),
            ("conflicts", "Baris dengan label bertentangan"),
            ("duplicates", "Duplikat URL"),
            ("invalid", "Gagal validasi URL"),
            ("valid", "URL yang digunakan")
        ]:
            st.write(
                f'{label} · **{number(c[key])}**'
            )

        for reason, count in c["reasons"].items():
            st.caption(
                f"{reason} ({number(count)} baris)"
            )


html(
    "<style>"
    + (ROOT / "assets/dashboard.css").read_text()
    + "</style>"
)

with st.sidebar:
    html(
        '<div class="brand">'
        '<span class="shield">✓</span>'
        '<strong>Phishing URL<br>Detector</strong>'
        '<small>Deteksi URL dengan Machine Learning</small>'
        '</div>'
    )

    page = st.radio(
        "Navigasi",
        ["Deteksi URL", "Evaluasi Model"],
        label_visibility="collapsed"
    )


model_path = ROOT / "models/random_forest_model.pkl"

if not model_path.exists():
    st.error(
        "Model belum tersedia. Jalankan python train_model.py terlebih dahulu."
    )
    st.stop()

model = load_model(
    model_path,
    model_path.stat().st_mtime_ns
)

if page == "Deteksi URL":
    detection(model)
else:
    evaluation()
