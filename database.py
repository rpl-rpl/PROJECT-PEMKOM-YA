import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kms_data.db")

def koneksi():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = koneksi()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS anak (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            nama          TEXT NOT NULL,
            jenis_kelamin TEXT NOT NULL,
            tanggal_lahir TEXT NOT NULL,
            nama_ortu     TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS pengukuran (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            id_anak      INTEGER NOT NULL,
            umur_bulan   INTEGER NOT NULL,
            berat_badan  REAL NOT NULL,
            tanggal_ukur TEXT NOT NULL,
            FOREIGN KEY (id_anak) REFERENCES anak(id)
        )
    """)
    conn.commit()
    conn.close()

def tambah_anak(nama, jenis_kelamin, tanggal_lahir, nama_ortu=""):
    conn = koneksi()
    conn.execute(
        "INSERT INTO anak (nama, jenis_kelamin, tanggal_lahir, nama_ortu) VALUES (?,?,?,?)",
        (nama, jenis_kelamin, tanggal_lahir, nama_ortu)
    )
    conn.commit()
    conn.close()

def get_semua_anak():
    conn = koneksi()
    rows = conn.execute("SELECT * FROM anak ORDER BY nama").fetchall()
    conn.close()
    return rows

def get_anak(id_anak):
    conn = koneksi()
    row = conn.execute("SELECT * FROM anak WHERE id=?", (id_anak,)).fetchone()
    conn.close()
    return row

def hapus_anak(id_anak):
    conn = koneksi()
    conn.execute("DELETE FROM pengukuran WHERE id_anak=?", (id_anak,))
    conn.execute("DELETE FROM anak WHERE id=?", (id_anak,))
    conn.commit()
    conn.close()

def tambah_pengukuran(id_anak, umur_bulan, berat_badan, tanggal_ukur):
    conn = koneksi()
    conn.execute(
        "INSERT INTO pengukuran (id_anak, umur_bulan, berat_badan, tanggal_ukur) VALUES (?,?,?,?)",
        (id_anak, umur_bulan, berat_badan, tanggal_ukur)
    )
    conn.commit()
    conn.close()

def get_pengukuran(id_anak):
    conn = koneksi()
    rows = conn.execute(
        "SELECT * FROM pengukuran WHERE id_anak=? ORDER BY umur_bulan ASC",
        (id_anak,)
    ).fetchall()
    conn.close()
    return rows

def hapus_pengukuran(id_ukur):
    conn = koneksi()
    conn.execute("DELETE FROM pengukuran WHERE id=?", (id_ukur,))
    conn.commit()
    conn.close()

def hitung_umur_bulan(tgl_lahir):
    try:
        lahir = datetime.strptime(tgl_lahir, "%Y-%m-%d")
        hari_ini = datetime.now()
        bulan = (hari_ini.year - lahir.year) * 12 + (hari_ini.month - lahir.month)
        return max(0, min(bulan, 60))
    except:
        return 0