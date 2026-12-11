import sqlite3
from pathlib import Path

DATABASE = Path(__file__).resolve().parent / "akademik.db"

def koneksi_database():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def buat_database():
    conn = koneksi_database()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS siswa (
      id_siswa INTEGER PRIMARY KEY AUTOINCREMENT, nis TEXT UNIQUE,
      nama TEXT, kelas TEXT
    );
    CREATE TABLE IF NOT EXISTS guru (
      id_guru INTEGER PRIMARY KEY AUTOINCREMENT, nip TEXT UNIQUE,
      nama_guru TEXT, jenis_kelamin TEXT, no_hp TEXT, alamat TEXT
    );
    CREATE TABLE IF NOT EXISTS ruang_kelas (
      id_ruang INTEGER PRIMARY KEY AUTOINCREMENT, nama_ruang TEXT,
      tingkat TEXT, kapasitas INTEGER, wali_kelas TEXT
    );
    CREATE TABLE IF NOT EXISTS mata_pelajaran (
      id_mapel INTEGER PRIMARY KEY AUTOINCREMENT, nama_mapel TEXT UNIQUE,
      tingkat TEXT
    );
    CREATE TABLE IF NOT EXISTS guru_mapel (
      id INTEGER PRIMARY KEY AUTOINCREMENT, id_guru INTEGER,
      id_mapel INTEGER, UNIQUE(id_guru,id_mapel)
    );
    CREATE TABLE IF NOT EXISTS pembagian_ruang (
      id INTEGER PRIMARY KEY AUTOINCREMENT, id_siswa INTEGER UNIQUE,
      id_ruang INTEGER
    );
    CREATE TABLE IF NOT EXISTS jadwal (
      id_jadwal INTEGER PRIMARY KEY AUTOINCREMENT, hari TEXT, jam TEXT,
      mata_pelajaran TEXT, guru TEXT, kelas TEXT
    );
    CREATE TABLE IF NOT EXISTS nilai (
      id_nilai INTEGER PRIMARY KEY AUTOINCREMENT, id_siswa INTEGER,
      mata_pelajaran TEXT, nilai REAL
    );
    CREATE TABLE IF NOT EXISTS absensi (
      id_absensi INTEGER PRIMARY KEY AUTOINCREMENT, id_siswa INTEGER,
      tanggal TEXT, status TEXT
    );
    CREATE TABLE IF NOT EXISTS absensi_guru (
      id_absensi INTEGER PRIMARY KEY AUTOINCREMENT, id_guru INTEGER,
      tanggal TEXT, status TEXT
    );
    CREATE TABLE IF NOT EXISTS kegiatan (
      id_kegiatan INTEGER PRIMARY KEY AUTOINCREMENT, nama_kegiatan TEXT,
      tanggal TEXT, tempat TEXT, keterangan TEXT
    );
    """)
    conn.commit()
    conn.close()

def isi_data():
    conn = koneksi_database()
    cur = conn.cursor()
    cur.execute("INSERT OR IGNORE INTO siswa(nis,nama,kelas) VALUES(?,?,?)",
                ("12345","Gloria","XI RPL"))
    sid = cur.execute("SELECT id_siswa FROM siswa WHERE nis='12345'").fetchone()["id_siswa"]
    if cur.execute("SELECT COUNT(*) FROM jadwal").fetchone()[0] == 0:
        cur.executemany("INSERT INTO jadwal(hari,jam,mata_pelajaran,guru,kelas) VALUES(?,?,?,?,?)", [
          ("Senin","07.00 - 08.30","Pemrograman Python","Bapak Andi","XI RPL"),
          ("Senin","08.30 - 10.00","Basis Data","Ibu Sinta","XI RPL"),
          ("Senin","10.30 - 12.00","Sistem Informasi","Bapak Rudi","XI RPL"),
          ("Selasa","07.00 - 08.30","Bahasa Indonesia","Ibu Maria","XI RPL"),
          ("Selasa","08.30 - 10.00","Matematika","Bapak Yanto","XI RPL"),
          ("Selasa","10.30 - 12.00","Jaringan Komputer","Bapak Anton","XI RPL")])
    if cur.execute("SELECT COUNT(*) FROM nilai").fetchone()[0] == 0:
        cur.executemany("INSERT INTO nilai(id_siswa,mata_pelajaran,nilai) VALUES(?,?,?)", [
          (sid,"Pemrograman Python",85),(sid,"Basis Data",88),
          (sid,"Sistem Informasi",90),(sid,"Jaringan Komputer",87)])
    if cur.execute("SELECT COUNT(*) FROM absensi").fetchone()[0] == 0:
        cur.executemany("INSERT INTO absensi(id_siswa,tanggal,status) VALUES(?,?,?)", [
          (sid,"2026-10-01","Hadir"),(sid,"2026-10-02","Hadir"),
          (sid,"2026-10-03","Hadir"),(sid,"2026-10-04","Izin"),
          (sid,"2026-10-05","Sakit")])
    if cur.execute("SELECT COUNT(*) FROM kegiatan").fetchone()[0] == 0:
        cur.executemany("INSERT INTO kegiatan(nama_kegiatan,tanggal,tempat,keterangan) VALUES(?,?,?,?)", [
          ("Upacara Bendera","2026-10-05","Lapangan Sekolah","Upacara rutin hari Senin"),
          ("Ujian Tengah Semester","2026-10-10","Ruang Kelas","Ujian Tengah Semester"),
          ("Kegiatan Olahraga","2026-10-15","Lapangan Sekolah","Kegiatan olahraga siswa")])
    if cur.execute("SELECT COUNT(*) FROM guru").fetchone()[0] == 0:
        cur.executemany("INSERT INTO guru(nip,nama_guru,jenis_kelamin,no_hp,alamat) VALUES(?,?,?,?,?)", [
          ("1001","Bapak Andi","Laki-laki","",""),("1002","Ibu Sinta","Perempuan","",""),
          ("1003","Bapak Rudi","Laki-laki","",""),("1004","Ibu Maria","Perempuan","",""),
          ("1005","Bapak Yanto","Laki-laki","",""),("1006","Bapak Anton","Laki-laki","","")])
    if cur.execute("SELECT COUNT(*) FROM ruang_kelas").fetchone()[0] == 0:
        cur.executemany("INSERT INTO ruang_kelas(nama_ruang,tingkat,kapasitas,wali_kelas) VALUES(?,?,?,?)", [
          ("Ruang X RPL","X",30,""),("Ruang XI RPL","XI",30,""),("Ruang XII RPL","XII",30,"")])
    if cur.execute("SELECT COUNT(*) FROM mata_pelajaran").fetchone()[0] == 0:
        cur.executemany("INSERT INTO mata_pelajaran(nama_mapel,tingkat) VALUES(?,?)", [
          ("Pemrograman Python","XI"),("Basis Data","XI"),("Sistem Informasi","XI"),
          ("Bahasa Indonesia","XI"),("Matematika","XI"),("Jaringan Komputer","XI")])
    conn.commit()
    conn.close()

if __name__ == "__main__":
    buat_database()
    isi_data()
    print("Database akademik berhasil dibuat.")
