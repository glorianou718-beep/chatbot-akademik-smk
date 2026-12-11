import streamlit as st
from datetime import date
import Database

st.set_page_config(page_title="Sistem Informasi Akademik SMK", page_icon="🎓", layout="wide")
Database.buat_database()
Database.isi_data()

st.markdown("""
<style>
.stApp {background:#f3f7fc;}
section[data-testid="stSidebar"] {background:#12366b;}
section[data-testid="stSidebar"] * {color:white !important;}
h1,h2,h3 {color:#12366b;}
div[data-testid="stMetric"] {background:white;padding:14px;border-radius:12px;border:1px solid #dce6f2;}
.stButton>button {background:#174a8b;color:white;border-radius:8px;}
</style>
""", unsafe_allow_html=True)

def ambil(sql, params=()):
    conn=Database.koneksi_database()
    rows=conn.execute(sql,params).fetchall()
    conn.close()
    return [dict(x) for x in rows]

def simpan(sql, params=()):
    conn=Database.koneksi_database()
    try:
        conn.execute(sql,params)
        conn.commit()
        return True, "Data berhasil disimpan."
    except Exception as e:
        return False, "Data gagal disimpan: " + str(e)
    finally:
        conn.close()

def tampil(data):
    if data:
        st.dataframe(data,use_container_width=True,hide_index=True)
    else:
        st.info("Belum ada data.")

st.sidebar.title("🎓 AKADEMIK SMK")
st.sidebar.caption("Sistem Informasi Akademik")
menu=st.sidebar.radio("MENU UTAMA",[
    "Beranda","Data Siswa","Data Guru","Daftar Hadir Siswa","Daftar Hadir Guru",
    "Ruang Kelas","Mata Pelajaran","Jadwal Pelajaran","Nilai Akademik",
    "Kegiatan Sekolah","Admin"
])
st.title("🎓 Sistem Informasi Akademik SMK")
st.caption("Layanan informasi akademik sekolah")

if menu=="Beranda":
    st.subheader("Selamat Datang")
    st.write("Selamat datang di layanan informasi akademik sekolah.")
    a=ambil("SELECT COUNT(*) n FROM siswa")[0]["n"]
    b=ambil("SELECT COUNT(*) n FROM guru")[0]["n"]
    c=ambil("SELECT COUNT(*) n FROM ruang_kelas")[0]["n"]
    d=ambil("SELECT COUNT(*) n FROM mata_pelajaran")[0]["n"]
    x1,x2,x3,x4=st.columns(4)
    x1.metric("Jumlah Siswa",a); x2.metric("Jumlah Guru",b)
    x3.metric("Ruang Kelas",c); x4.metric("Mata Pelajaran",d)
    st.info("Pilih menu di sebelah kiri untuk melihat informasi.")

elif menu=="Data Siswa":
    st.subheader("👩‍🎓 Data Siswa")
    tampil(ambil("SELECT nis AS NIS,nama AS Nama,kelas AS Kelas FROM siswa ORDER BY nama"))

elif menu=="Data Guru":
    st.subheader("👨‍🏫 Data Guru")
    tampil(ambil("SELECT nip AS NIP,nama_guru AS Nama,jenis_kelamin AS 'Jenis Kelamin',no_hp AS 'No. HP',alamat AS Alamat FROM guru ORDER BY nama_guru"))

elif menu=="Daftar Hadir Siswa":
    st.subheader("📋 Daftar Hadir Siswa")
    tampil(ambil("""SELECT s.nis AS NIS,s.nama AS Nama,s.kelas AS Kelas,a.tanggal AS Tanggal,a.status AS Status
    FROM absensi a JOIN siswa s ON s.id_siswa=a.id_siswa ORDER BY a.tanggal DESC"""))

elif menu=="Daftar Hadir Guru":
    st.subheader("📋 Daftar Hadir Guru")
    tampil(ambil("""SELECT g.nip AS NIP,g.nama_guru AS Nama,a.tanggal AS Tanggal,a.status AS Status
    FROM absensi_guru a JOIN guru g ON g.id_guru=a.id_guru ORDER BY a.tanggal DESC"""))

elif menu=="Ruang Kelas":
    st.subheader("🏫 Ruang Kelas")
    tampil(ambil("SELECT nama_ruang AS 'Nama Ruang',tingkat AS Tingkat,kapasitas AS Kapasitas,wali_kelas AS 'Wali Kelas' FROM ruang_kelas"))
    st.markdown("**Pembagian siswa ke ruang kelas**")
    tampil(ambil("""SELECT s.nis AS NIS,s.nama AS Siswa,s.kelas AS Kelas,r.nama_ruang AS Ruang
    FROM pembagian_ruang p JOIN siswa s ON s.id_siswa=p.id_siswa JOIN ruang_kelas r ON r.id_ruang=p.id_ruang"""))

elif menu=="Mata Pelajaran":
    st.subheader("📚 Mata Pelajaran")
    tampil(ambil("SELECT nama_mapel AS 'Mata Pelajaran',tingkat AS Tingkat FROM mata_pelajaran ORDER BY tingkat,nama_mapel"))
    st.markdown("**Guru pengampu**")
    tampil(ambil("""SELECT g.nama_guru AS Guru,m.nama_mapel AS 'Mata Pelajaran'
    FROM guru_mapel gm JOIN guru g ON g.id_guru=gm.id_guru JOIN mata_pelajaran m ON m.id_mapel=gm.id_mapel"""))

elif menu=="Jadwal Pelajaran":
    st.subheader("📅 Jadwal Pelajaran")
    tampil(ambil("SELECT hari AS Hari,jam AS Jam,mata_pelajaran AS 'Mata Pelajaran',guru AS Guru,kelas AS Kelas FROM jadwal ORDER BY CASE hari WHEN 'Senin' THEN 1 WHEN 'Selasa' THEN 2 WHEN 'Rabu' THEN 3 WHEN 'Kamis' THEN 4 WHEN 'Jumat' THEN 5 ELSE 6 END,jam"))

elif menu=="Nilai Akademik":
    st.subheader("📝 Nilai Akademik")
    siswa=ambil("SELECT id_siswa,nis,nama,kelas FROM siswa ORDER BY nama")
    if siswa:
        pilih=st.selectbox("Pilih siswa",siswa,format_func=lambda x:f"{x['nama']} - {x['nis']}")
        nilai=ambil("SELECT mata_pelajaran AS 'Mata Pelajaran',nilai AS Nilai FROM nilai WHERE id_siswa=?",(pilih["id_siswa"],))
        tampil(nilai)
        if nilai: st.metric("Rata-rata Nilai",f"{sum(float(x['Nilai']) for x in nilai)/len(nilai):.2f}")
    else: st.info("Belum ada data siswa.")

elif menu=="Kegiatan Sekolah":
    st.subheader("🎉 Kegiatan Sekolah")
    kegiatan=ambil("SELECT nama_kegiatan,tanggal,tempat,keterangan FROM kegiatan ORDER BY tanggal")
    for x in kegiatan:
        with st.container(border=True):
            st.markdown("**"+str(x["nama_kegiatan"])+"**")
            st.write("Tanggal:",x["tanggal"],"• Tempat:",x["tempat"])
            st.write(x["keterangan"])
    if not kegiatan: st.info("Belum ada kegiatan.")

elif menu=="Admin":
    st.subheader("⚙️ Panel Admin")
    st.warning("Panel ini belum dilindungi login. Batasi akses pengelolaan.")
    tabs=st.tabs(["Siswa","Guru","Ruang","Mapel","Pengampu","Pembagian Ruang","Absensi Siswa","Absensi Guru","Jadwal","Kegiatan"])
    with tabs[0]:
        with st.form("form_siswa"):
            nis=st.text_input("NIS"); nama=st.text_input("Nama siswa"); kelas=st.selectbox("Kelas",["X RPL","XI RPL","XII RPL","X TKJ","XI TKJ","XII TKJ"])
            ok=st.form_submit_button("Simpan siswa")
        if ok:
            good,msg=simpan("INSERT INTO siswa(nis,nama,kelas) VALUES(?,?,?)",(nis.strip(),nama.strip(),kelas)); (st.success if good else st.error)(msg)
    with tabs[1]:
        with st.form("form_guru"):
            nip=st.text_input("NIP"); nama=st.text_input("Nama guru"); jk=st.selectbox("Jenis kelamin",["Laki-laki","Perempuan"]); hp=st.text_input("Nomor HP"); alamat=st.text_input("Alamat")
            ok=st.form_submit_button("Simpan guru")
        if ok:
            good,msg=simpan("INSERT INTO guru(nip,nama_guru,jenis_kelamin,no_hp,alamat) VALUES(?,?,?,?,?)",(nip.strip(),nama.strip(),jk,hp.strip(),alamat.strip())); (st.success if good else st.error)(msg)
    with tabs[2]:
        with st.form("form_ruang"):
            nama=st.text_input("Nama ruang"); tingkat=st.selectbox("Tingkat",["X","XI","XII"]); kapasitas=st.number_input("Kapasitas",min_value=1,value=30); wali=st.text_input("Wali kelas")
            ok=st.form_submit_button("Simpan ruang")
        if ok:
            good,msg=simpan("INSERT INTO ruang_kelas(nama_ruang,tingkat,kapasitas,wali_kelas) VALUES(?,?,?,?)",(nama.strip(),tingkat,int(kapasitas),wali.strip())); (st.success if good else st.error)(msg)
    with tabs[3]:
        with st.form("form_mapel"):
            nama=st.text_input("Nama mata pelajaran"); tingkat=st.selectbox("Tingkat kelas",["X","XI","XII"])
            ok=st.form_submit_button("Simpan mata pelajaran")
        if ok:
            good,msg=simpan("INSERT INTO mata_pelajaran(nama_mapel,tingkat) VALUES(?,?)",(nama.strip(),tingkat)); (st.success if good else st.error)(msg)
    with tabs[4]:
        gs=ambil("SELECT id_guru,nama_guru FROM guru ORDER BY nama_guru"); ms=ambil("SELECT id_mapel,nama_mapel FROM mata_pelajaran ORDER BY nama_mapel")
        if gs and ms:
            with st.form("form_pengampu"):
                g=st.selectbox("Guru",gs,format_func=lambda x:x["nama_guru"]); m=st.selectbox("Mata pelajaran",ms,format_func=lambda x:x["nama_mapel"])
                ok=st.form_submit_button("Simpan pengampu")
            if ok:
                good,msg=simpan("INSERT INTO guru_mapel(id_guru,id_mapel) VALUES(?,?)",(g["id_guru"],m["id_mapel"])); (st.success if good else st.error)(msg)
        else: st.info("Tambahkan guru dan mata pelajaran terlebih dahulu.")
    with tabs[5]:
        ss=ambil("SELECT id_siswa,nama,nis FROM siswa ORDER BY nama"); rr=ambil("SELECT id_ruang,nama_ruang FROM ruang_kelas ORDER BY nama_ruang")
        if ss and rr:
            with st.form("form_bagi_ruang"):
                s=st.selectbox("Siswa",ss,format_func=lambda x:f"{x['nama']} ({x['nis']})"); r=st.selectbox("Ruang kelas",rr,format_func=lambda x:x["nama_ruang"])
                ok=st.form_submit_button("Simpan pembagian")
            if ok:
                good,msg=simpan("INSERT INTO pembagian_ruang(id_siswa,id_ruang) VALUES(?,?) ON CONFLICT(id_siswa) DO UPDATE SET id_ruang=excluded.id_ruang",(s["id_siswa"],r["id_ruang"])); (st.success if good else st.error)(msg)
        else: st.info("Tambahkan siswa dan ruang kelas terlebih dahulu.")
    with tabs[6]:
        ss=ambil("SELECT id_siswa,nama,nis FROM siswa ORDER BY nama")
        if ss:
            with st.form("form_abs_siswa"):
                s=st.selectbox("Siswa",ss,format_func=lambda x:f"{x['nama']} ({x['nis']})"); t=st.date_input("Tanggal",value=date.today()); status=st.selectbox("Status",["Hadir","Izin","Sakit","Alpa"])
                ok=st.form_submit_button("Simpan absensi siswa")
            if ok:
                good,msg=simpan("INSERT INTO absensi(id_siswa,tanggal,status) VALUES(?,?,?)",(s["id_siswa"],t.isoformat(),status)); (st.success if good else st.error)(msg)
    with tabs[7]:
        gs=ambil("SELECT id_guru,nama_guru FROM guru ORDER BY nama_guru")
        if gs:
            with st.form("form_abs_guru"):
                g=st.selectbox("Guru",gs,format_func=lambda x:x["nama_guru"]); t=st.date_input("Tanggal guru",value=date.today()); status=st.selectbox("Status guru",["Hadir","Izin","Sakit","Alpa"])
                ok=st.form_submit_button("Simpan absensi guru")
            if ok:
                good,msg=simpan("INSERT INTO absensi_guru(id_guru,tanggal,status) VALUES(?,?,?)",(g["id_guru"],t.isoformat(),status)); (st.success if good else st.error)(msg)
    with tabs[8]:
        with st.form("form_jadwal"):
            hari=st.selectbox("Hari",["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu"]); jam=st.text_input("Jam"); mapel=st.text_input("Mata pelajaran"); guru=st.text_input("Guru"); kelas=st.text_input("Kelas")
            ok=st.form_submit_button("Simpan jadwal")
        if ok:
            good,msg=simpan("INSERT INTO jadwal(hari,jam,mata_pelajaran,guru,kelas) VALUES(?,?,?,?,?)",(hari,jam.strip(),mapel.strip(),guru.strip(),kelas.strip())); (st.success if good else st.error)(msg)
    with tabs[9]:
        with st.form("form_kegiatan"):
            nama=st.text_input("Nama kegiatan"); t=st.date_input("Tanggal kegiatan",value=date.today()); tempat=st.text_input("Tempat"); ket=st.text_area("Keterangan")
            ok=st.form_submit_button("Simpan kegiatan")
        if ok:
            good,msg=simpan("INSERT INTO kegiatan(nama_kegiatan,tanggal,tempat,keterangan) VALUES(?,?,?,?)",(nama.strip(),t.isoformat(),tempat.strip(),ket.strip())); (st.success if good else st.error)(msg)

st.divider()
st.caption("Sistem Informasi Akademik SMK | Python, Streamlit, SQLite")
