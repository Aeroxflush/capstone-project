from flask import Flask, abort, flash, redirect, render_template, request, send_file
from bam_model import BAMBSODDiagnosis
from db import (
    add_history,
    get_history,
    init_mysql,
    add_customer,
    for_dashboard,
    get_recent_diagnosis,
    get_causes_distribution,
)
from datetime import datetime
import pandas as pd
from config import DATASET_PATH
from flask_compress import Compress


app = Flask(__name__)
Compress(app)
diagnosis_system = BAMBSODDiagnosis(DATASET_PATH)

app.secret_key = "capstone-bsod-secret-key"

init_mysql()

SYSTEM_ACCURACY, _ = diagnosis_system.validate_system()


@app.route("/")
def index():
    dashboard = for_dashboard()
    accuracy, _ = diagnosis_system.validate_system()
    recent_diagnosis = get_recent_diagnosis(5)
    causes_distribution = get_causes_distribution()
    return render_template(
        "index.html",
        chart_required=True,
        last_update=dashboard.get("last_update"),
        accuracy=round(SYSTEM_ACCURACY, 2),
        total_dataset=len(diagnosis_system.df),
        total_categories=diagnosis_system.df["Kode_Penyebab"].nunique(),
        total_diagnose=dashboard.get("total_diagnose"),
        recent_diagnosis=recent_diagnosis,
        causes_distribution=causes_distribution,
    )


@app.route("/diagnose")
def show_diagnose_page():
    return render_template("diagnose.html")


@app.route("/diagnose", methods=["POST"])
def diagnose():
    stop_code = request.form.get("stop_code", "").strip().upper()

    id_pel = request.form.get("id_pel")
    nama_pel = request.form.get("nama_pel")
    kronologi = request.form.get("kronologi")
    tanggal_datang = datetime.now()

    # tambahkan ke tabel pelanggan
    add_customer(id_pel, nama_pel, tanggal_datang, kronologi)

    # diagnose
    hasil = diagnosis_system.diagnose_from_bsod_code(stop_code)
    hasil["stop_code"] = stop_code

    if hasil["kode_penyebab"] != "NOT_FOUND":
        waktu = datetime.now()
        add_history(id_pel, stop_code, hasil, waktu)

    return render_template("diagnose.html", hasil=hasil)


@app.route("/history")
def history():
    data = get_history()
    return render_template("history.html", data=data, datatables_required=True)


@app.route("/about")
def about():
    return render_template("about.html")


required_cols = [
    "Stop_Code",
    "Gejala_Memory",
    "Gejala_Driver",
    "Gejala_Disk",
    "Gejala_Overheat",
    "Gejala_OS",
    "Gejala_Software",
    "Gejala_Hardware",
    "Kode_Penyebab",
    "Penyebab",
    "Tingkat_Keparahan",
    "Deskripsi",
    "Solusi",
]


@app.route("/dataset")
def dataset():
    df = pd.read_csv(DATASET_PATH, sep=";")
    data = df.to_dict(orient="records")
    columns = df.columns.tolist()
    return render_template(
        "dataset.html", data=data, columns=columns, datatables_required=True
    )


@app.route("/change-dataset")
def changeDataset():
    return render_template("change-dataset.html")


@app.route("/dataset/replace", methods=["POST"])
def replace_dataset():
    file = request.files["dataset"]
    new_df = pd.read_csv(file.stream, sep=";")

    if not all(c in new_df.columns for c in required_cols):
        abort(400, "Format dataset tidak valid")

    new_df.to_csv(DATASET_PATH, sep=";", index=False)

    diagnosis_system.reload()
    flash("Dataset berhasil diganti", "success")
    return redirect("/dataset")


@app.route("/dataset/append", methods=["POST"])
def append_dataset():
    new_df = pd.read_csv(request.files["dataset"].stream, sep=";")
    old_df = pd.read_csv(DATASET_PATH, sep=";")

    combined = pd.concat([old_df, new_df], ignore_index=True)
    combined.to_csv(DATASET_PATH, sep=";", index=False)

    diagnosis_system.reload()
    flash("Dataset berhasil ditambahkan", "success")
    return redirect("/dataset")


@app.route("/dataset/download")
def download_dataset():
    today = datetime.now().strftime("%Y-%m-%d")
    filename = f"dataset_bsod_{today}.csv"

    return send_file(
        DATASET_PATH, mimetype="text/csv", as_attachment=True, download_name=filename
    )


if __name__ == "__main__":
    app.run(debug=True)
