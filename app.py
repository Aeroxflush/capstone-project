# app.py
from flask import Flask, render_template, request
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

init_mysql()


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
        accuracy=round(accuracy, 2),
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


@app.route("/dataset")
def dataset():
    df = pd.read_csv(DATASET_PATH, sep=";")
    data = df.to_dict(orient="records")
    columns = df.columns.tolist()
    return render_template(
        "dataset.html", data=data, columns=columns, datatables_required=True
    )


if __name__ == "__main__":
    app.run(debug=True)
