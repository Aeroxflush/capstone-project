# app.py
from flask import Flask, render_template, request, jsonify
from bam_model import BAMBSODDiagnosis
from db import add_history, get_history, init_mysql
from datetime import datetime

app = Flask(__name__)
diagnosis_system = BAMBSODDiagnosis("bsod_dataset-V3.csv")

init_mysql()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/diagnose")
def show_diagnose_page():
    return render_template("diagnose.html")


@app.route("/diagnose", methods=["POST"])
def diagnose():
    hasil = None

    if request.method == "POST":
        stop_code = request.form.get("stop_code", "").strip().upper()

        # Jalankan diagnosa berdasarkan kode BSOD
        hasil = diagnosis_system.diagnose_from_bsod_code(stop_code)

    if hasil["kode_penyebab"] != "NOT_FOUND":
        waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        add_history(stop_code, hasil, waktu)

    return render_template("result.html", hasil=hasil)


@app.route("/history")
def history():
    data = get_history()
    return render_template("history.html", data=data)


if __name__ == "__main__":
    app.run(debug=True)
