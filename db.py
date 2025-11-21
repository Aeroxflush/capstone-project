import mysql.connector
from datetime import datetime

DB_NAME = "bsod_app"


def get_root_connection():
    return mysql.connector.connect(
        host="localhost", user="root", password=""  # ganti kalau password root-mu ada
    )


def get_db_connection():
    return mysql.connector.connect(
        host="localhost", user="root", password="", database=DB_NAME
    )


def init_mysql():
    # 1. buat database kalau belum ada
    root_conn = get_root_connection()
    root_cursor = root_conn.cursor()

    root_cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    root_conn.commit()

    root_cursor.close()
    root_conn.close()

    # 2. buat tabel history kalau belum ada
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS history (
            id INT AUTO_INCREMENT PRIMARY KEY,
            stop_code VARCHAR(255),
            penyebab VARCHAR(255),
            tingkat_keparahan VARCHAR(25),
            deskripsi TEXT,
            solusi TEXT,
            confidence FLOAT,
            waktu DATETIME
        )
    """
    )

    conn.commit()
    cursor.close()
    conn.close()


def add_history(stop_code, hasil_diagnosa, waktu):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO history (stop_code, penyebab, tingkat_keparahan, deskripsi, solusi, confidence, waktu)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """,
        (
            stop_code,
            hasil_diagnosa["penyebab"],
            hasil_diagnosa["tingkat_keparahan"],
            hasil_diagnosa["deskripsi"],
            hasil_diagnosa["solusi"],
            hasil_diagnosa["confidence"],
            waktu,
        ),
    )

    conn.commit()
    cursor.close()
    conn.close()


def get_history():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM history ORDER BY id DESC")
    rows = cursor.fetchall()

    cursor.close()
    conn.close()
    return rows
