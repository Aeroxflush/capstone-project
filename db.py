import mysql.connector
from mysql.connector import errorcode
from datetime import datetime
from config import DB_CONFIG
from typing import Dict, Any, List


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

    cursor.execute(
        """
        SELECT
            h.id_hist,          
            h.id_pel,           
            c.nama_pel,         
            c.kronologi,        
            h.stop_code,        
            h.penyebab,         
            h.tingkat_keparahan,
            h.deskripsi,        
            h.confidence,       
            h.waktu             
        FROM history h
        JOIN customers c ON h.id_pel = c.id_pel
        ORDER BY h.id_hist DESC
    """
    )

    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def add_customer(id_pel, nama, tanggal_datang, kronologi):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO customers (id_pel, nama_pel, tanggal_datang, kronologi)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            nama_pel = VALUES(nama_pel)
        """,
        (id_pel, nama, tanggal_datang, kronologi),
    )

    conn.commit()
    cursor.close()
    conn.close()


def for_dashboard():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT
            COUNT(*) AS total_diagnose,
            MAX(waktu) AS last_update
        FROM history
    """
    )
    stats = cursor.fetchone() or {
        "total_diagnose": 0,
        "last_update": None,
    }

    cursor.close()
    conn.close()

    return stats


def get_recent_diagnosis(limit=5):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT waktu, stop_code, penyebab, confidence
        FROM history
        ORDER BY waktu DESC
        LIMIT %s
    """,
        (limit,),
    )

    data = cursor.fetchall()

    cursor.close()
    conn.close()

    return data if data else []


def get_causes_distribution():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT 
            penyebab,
            COUNT(*) AS total
        FROM history
        GROUP BY penyebab
        ORDER BY total DESC
    """
    )

    rows = cursor.fetchall() or []
    cursor.close()
    conn.close()

    total_all = sum(r["total"] for r in rows) or 1

    COLOR_MAP = {
        "Driver Issue": ("warning", "#ffc107"),
        "Disk Failure": ("info", "#0dcaf0"),
        "Hardware Failure": ("danger", "#dc3545"),
        "Overheating": ("secondary", "#6c757d"),
        "RAM Failure": ("primary", "#0d6efd"),
        "System File Corrupt": ("success", "#198754"),
    }

    result = []
    for r in rows:
        name = r["penyebab"]
        count = r["total"]

        color, color_code = COLOR_MAP.get(name, ("dark", "#343a40"))

        result.append(
            {
                "name": name,
                "count": count,
                "percentage": round((count / total_all) * 100, 1),
                "color": color,
                "color_code": color_code,
            }
        )

    return result
