import mysql.connector
from mysql.connector import errorcode
from datetime import datetime
from config import DB_CONFIG


def get_root_connection():
    return mysql.connector.connect(
        host=DB_CONFIG["HOST"], user=DB_CONFIG["USER"], password=DB_CONFIG["PW"]
    )


def get_db_connection():
    return mysql.connector.connect(
        host=DB_CONFIG["HOST"],
        user=DB_CONFIG["USER"],
        password=DB_CONFIG["PW"],
        database=DB_CONFIG["DB_NAME"],
    )


def init_mysql():
    # 1. buat database kalau belum ada
    root_conn = get_root_connection()
    root_cursor = root_conn.cursor()

    root_cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG["DB_NAME"]}")
    root_conn.commit()

    root_cursor.close()
    root_conn.close()

    # 2. buat tabel history kalau belum ada
    conn = get_db_connection()
    cursor = conn.cursor()

    create_history = """
        CREATE TABLE IF NOT EXISTS history (
            id_hist INT AUTO_INCREMENT PRIMARY KEY,
            id_pel VARCHAR(50) NOT NULL,
            stop_code VARCHAR(255),
            penyebab VARCHAR(255),
            tingkat_keparahan VARCHAR(25),
            deskripsi TEXT,
            solusi TEXT,
            confidence FLOAT,
            waktu DATETIME
        )
    """
    cursor.execute(create_history)

    # 3. buat tabel pelanggan kalau belum ada
    create_customers = """
        CREATE TABLE IF NOT EXISTS customers (
            id_pel VARCHAR(50) PRIMARY KEY,
            nama_pel VARCHAR(255),
            tanggal_datang DATETIME,
            kronologi TEXT
        )
    """
    cursor.execute(create_customers)

    # foreign key
    create_index_safe(cursor, "CREATE INDEX idx_history_idpel ON history (id_pel)")
    create_index_safe(cursor, "CREATE INDEX idx_history_created ON history (waktu)")

    conn.commit()
    cursor.close()
    conn.close()


def create_index_safe(cursor, sql):
    try:
        cursor.execute(sql)
    except Exception as e:
        if "Duplicate key name" not in str(e):
            raise e


def add_history(id_pel, stop_code, hasil_diagnosa, waktu):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO history (id_pel, stop_code, penyebab, tingkat_keparahan, deskripsi, solusi, confidence, waktu)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s )
    """,
        (
            id_pel,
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

    cursor.execute("SELECT * FROM history ORDER BY id_hist DESC")
    rows = cursor.fetchall()

    cursor.close()
    conn.close()
    return rows


def add_customer(id_pel, nama, tanggal_datang, kronologi):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT IGNORE INTO customers (id_pel, nama_pel, tanggal_datang, kronologi)
        VALUES (%s, %s, %s, %s)
        """,
        (id_pel, nama, tanggal_datang, kronologi),
    )

    conn.commit()
    cursor.close()
    conn.close()
