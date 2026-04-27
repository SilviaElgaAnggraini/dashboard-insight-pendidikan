from flask import Flask, render_template, request, redirect, url_for, session, flash
import pandas as pd
import numpy as np
from statsmodels.tsa.holtwinters import Holt
from sqlalchemy import create_engine, text
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'kunci_rahasia_pusdatin_super_aman'

engine = create_engine('mysql+pymysql://root:@localhost/dashboard_pusdatin')

# LOGIN & LOGOUT
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'loggedin' in session:
        return redirect(url_for('skala_prioritas'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        with engine.connect() as conn:
            query = text("SELECT * FROM users WHERE username = :user")
            akun = conn.execute(query, {"user": username}).fetchone()

            if akun and check_password_hash(akun.password, password):
                session['loggedin'] = True
                session['id'] = akun.id
                session['username'] = akun.username
                session['nama_lengkap'] = akun.nama_lengkap
                session['role'] = akun.role
                return redirect(url_for('skala_prioritas'))
            else:
                flash('Username atau Password salah!', 'danger')
                
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# EDIT PENGGUNA
@app.route('/edit_pengguna', methods=['POST'])
def edit_pengguna():
    if session.get('role') != 'Super Admin': 
        return redirect(url_for('skala_prioritas'))

    id_user = request.form['id_user']
    nama_lengkap = request.form['nama_lengkap']
    username = request.form['username']
    role = request.form['role']
    password_baru = request.form['password']

    with engine.begin() as conn:
        if password_baru.strip() != "":
            hashed_pw = generate_password_hash(password_baru)
            query = text("UPDATE users SET nama_lengkap=:n, username=:u, role=:r, password=:p WHERE id=:id")
            conn.execute(query, {"n": nama_lengkap, "u": username, "r": role, "p": hashed_pw, "id": id_user})
        else:
            query = text("UPDATE users SET nama_lengkap=:n, username=:u, role=:r WHERE id=:id")
            conn.execute(query, {"n": nama_lengkap, "u": username, "r": role, "id": id_user})
            
    flash('Data pengguna berhasil diperbarui!', 'success')
    return redirect(url_for('kelola_pengguna'))

# SKALA PRIORITAS 
@app.route('/')
def skala_prioritas():
    if 'loggedin' not in session: return redirect(url_for('login'))

    with engine.connect() as conn:
        tahun_tersedia = conn.execute(text("SELECT DISTINCT Tahun FROM data_inferensial ORDER BY Tahun DESC")).scalars().all()

    tahun_pilih = request.args.get('tahun', tahun_tersedia[0] if tahun_tersedia else 2024)

    query = text("SELECT * FROM data_inferensial WHERE Tahun = :t")
    df = pd.read_sql(query, engine, params={"t": tahun_pilih})
    df['Jenjang'] = df['Jenjang'].astype(str).str.strip()

    BATAS_RASIO = 30.0
    BATAS_RUSAK = 10.0

    def proses_data_jenjang(sub_df):
        if sub_df.empty: return []
        df_prov = sub_df.groupby('Provinsi').agg({'Jml_Siswa': 'sum', 'Jml_Guru': 'sum', 'Kelas_Rusak_Berat': 'sum', 'Total_Kelas': 'sum'}).reset_index()
        df_prov['Rasio_Siswa_Guru'] = df_prov.apply(lambda r: round(r['Jml_Siswa']/r['Jml_Guru'], 2) if r['Jml_Guru'] > 0 else 0, axis=1)
        df_prov['Persen_Rusak'] = df_prov.apply(lambda r: round((r['Kelas_Rusak_Berat']/r['Total_Kelas'])*100, 2) if r['Total_Kelas'] > 0 else 0, axis=1)
        
        def evaluasi_spm(row):
            if row['Rasio_Siswa_Guru'] > BATAS_RASIO and row['Persen_Rusak'] > BATAS_RUSAK: return "Kritis (Guru & Fisik)"
            elif row['Persen_Rusak'] > BATAS_RUSAK: return "Mendesak (Infrastruktur)"
            elif row['Rasio_Siswa_Guru'] > BATAS_RASIO: return "Mendesak (Kurang Guru)"
            else: return "Aman / Sesuai Standar"

        df_prov['Status'] = df_prov.apply(evaluasi_spm, axis=1)
        df_prov['Skor_Kritis'] = ((df_prov['Rasio_Siswa_Guru'] / BATAS_RASIO) + (df_prov['Persen_Rusak'] / BATAS_RUSAK)).round(2)
        df_prov = df_prov.sort_values(by='Skor_Kritis', ascending=False).reset_index(drop=True)
        return df_prov.to_dict(orient='records')

    data_lengkap = {
        "Semua": proses_data_jenjang(df),
        "RA": proses_data_jenjang(df[df['Jenjang'] == 'RA']),
        "MI": proses_data_jenjang(df[df['Jenjang'] == 'MI']),
        "MTs": proses_data_jenjang(df[df['Jenjang'] == 'MTs']),
        "MA": proses_data_jenjang(df[df['Jenjang'] == 'MA'])
    }

    rekap_jenjang = {"Semua": {'siswa': int(df['Jml_Siswa'].sum()), 'guru': int(df['Jml_Guru'].sum())}}
    for j in ['RA', 'MI', 'MTs', 'MA']:
        sub = df[df['Jenjang'] == j]
        rekap_jenjang[j] = {'siswa': int(sub['Jml_Siswa'].sum()) if not sub.empty else 0, 'guru': int(sub['Jml_Guru'].sum()) if not sub.empty else 0}

    df_all = pd.DataFrame(data_lengkap["Semua"])
    teks_korelasi = "Data tidak cukup untuk analisis korelasi."
    if not df_all.empty and len(df_all) > 1:
        korelasi = df_all['Rasio_Siswa_Guru'].corr(df_all['Persen_Rusak'])
        if korelasi > 0.5: teks_korelasi = "Terdapat korelasi positif kuat: Kepadatan rasio siswa berbanding lurus dengan tingginya persentase kelas rusak."
        elif korelasi > 0: teks_korelasi = "Terdapat korelasi positif lemah antara rasio kepadatan siswa dengan tingkat kerusakan ruang kelas."
        else: teks_korelasi = "Tidak ditemukan korelasi linier yang signifikan."

    return render_template(
        "skala_prioritas.html",
        teks_korelasi=teks_korelasi,
        rekap_jenjang=rekap_jenjang,  
        data_lengkap=data_lengkap,
        tahun_tersedia=tahun_tersedia,
        tahun_aktif=int(tahun_pilih)
    )

@app.route('/import_inferensial', methods=['POST'])
def import_inferensial():
    if session.get('role') != 'Super Admin': return redirect(url_for('login'))
    file = request.files['file_excel']
    if file and file.filename.endswith(('.xlsx', '.xls')):
        df = pd.read_excel(file)
        required_cols = ['Tahun', 'Provinsi', 'Jenjang', 'Jml_Siswa', 'Jml_Guru', 'Kelas_Rusak_Berat', 'Total_Kelas']
        if all(col in df.columns for col in required_cols):
            with engine.begin() as conn:
                df.to_sql('data_inferensial', con=conn, if_exists='append', index=False)
            flash('Data Evaluasi Tahunan Berhasil Diimpor!', 'success')
        else:
            flash('Format Excel Salah! Pastikan ada kolom Kelas_Rusak_Berat & Total_Kelas', 'danger')
    return redirect(url_for('skala_prioritas'))

@app.route('/hapus_inferensial', methods=['POST'])
def hapus_inferensial():
    if 'loggedin' not in session or session.get('role') != 'Super Admin': 
        return redirect(url_for('login'))

    tahun_hapus = request.form['tahun_hapus']

    try:
        with engine.begin() as conn:
            query = text("DELETE FROM data_inferensial WHERE Tahun = :t")
            conn.execute(query, {"t": tahun_hapus})
        
        flash(f'Data Skala Prioritas tahun {tahun_hapus} berhasil dihapus!', 'success')
    except Exception as e:
        flash(f'Gagal menghapus data: {str(e)}', 'danger')

    return redirect(url_for('skala_prioritas'))

# FORECASTING
@app.route('/forecasting')
def forecasting():
    if 'loggedin' not in session: return redirect(url_for('login')) 

    query = "SELECT * FROM data_forecasting"
    df = pd.read_sql(query, engine)
    df['Jenjang'] = df['Jenjang'].astype(str).str.strip()

    def hitung_prediksi(sub_df):
        if sub_df.empty: return {}
        
        # [TAMBAHKAN BARIS INI] DATA CLEANSING: Buang tahun anomali agar Holt sangat akurat
        sub_df = sub_df[sub_df['Tahun'] >= 2021]
        
        # --- 1. PROSES NASIONAL (UNTUK GRAFIK UTAMA & MAPE) ---
        df_year = sub_df.groupby('Tahun', as_index=False).agg({'Jml_Siswa': 'sum', 'Jml_Guru': 'sum'})
        # ... (kodingan bawahnya biarkan sama persis) ...
        
        # --- 1. PROSES NASIONAL (UNTUK GRAFIK UTAMA & MAPE) ---
        df_year = sub_df.groupby('Tahun', as_index=False).agg({'Jml_Siswa': 'sum', 'Jml_Guru': 'sum'})
        x_nas = df_year['Tahun'].values
        y_nas = df_year['Jml_Siswa'].values
        
        if len(x_nas) < 3: return {} # Butuh minimal 3 data untuk Holt

        # Double Exponential Smoothing (Holt's Method)
        model_nas = Holt(y_nas, initialization_method="estimated").fit(optimized=True)

        # Evaluasi MAPE Historis
        historical_predicted = model_nas.fittedvalues.astype(int).tolist()
        errors = []
        tabel_evaluasi = []
        
        for i in range(len(x_nas)):
            aktual = int(y_nas[i])
            prediksi = historical_predicted[i]
            selisih = abs(aktual - prediksi)
            persentase_error = (selisih / aktual * 100) if aktual > 0 else 0
            errors.append(persentase_error)
            
            tabel_evaluasi.append({
                'tahun': int(x_nas[i]),
                'aktual': aktual,
                'prediksi': prediksi,
                'error_persen': round(persentase_error, 2)
            })

        mape = round(np.mean(errors), 2) if errors else 0
        
        if mape < 10: status_akurasi = "Sangat Akurat (Holt's Method)"
        elif mape < 20: status_akurasi = "Cukup Akurat (Holt's Method)"
        else: status_akurasi = "Kurang Akurat"

        # Forecasting Nasional 3 Tahun
        last_year = int(x_nas.max())
        last_guru = int(df_year[df_year['Tahun'] == last_year]['Jml_Guru'].values[0])
        future_years = [last_year + 1, last_year + 2, last_year + 3]
        future_students = model_nas.forecast(3).astype(int).tolist()

        kebutuhan_guru = [int(s / 30) for s in future_students]
        kekurangan_guru = [int(kg - last_guru) for kg in kebutuhan_guru]
        insight_nasional = f"Berdasarkan model Holt, defisit {kekurangan_guru[-1]:,} guru akan terjadi pada {future_years[-1]}." if kekurangan_guru[-1] > 0 else "Ketersediaan guru diproyeksikan aman."

        # --- 2. PROSES PER PROVINSI (PURE DATA PROJECTION) ---
        provinces = sub_df['Provinsi'].unique()
        rincian_provinsi_all = [[], [], []] 
        
        for prov in provinces:
            df_p = sub_df[sub_df['Provinsi'] == prov].groupby('Tahun').agg({'Jml_Siswa': 'sum', 'Jml_Guru': 'sum'}).reset_index()
            if len(df_p) >= 3:
                m_p = Holt(df_p['Jml_Siswa'].values, initialization_method="estimated").fit(optimized=True)
                pred_p = m_p.forecast(3).astype(int)
                guru_skrg = int(df_p['Jml_Guru'].iloc[-1])
                
                for i in range(3):
                    siswa_masa_depan = int(pred_p[i])
                    kebutuhan_ideal = int(siswa_masa_depan / 30)
                    selisih_prov = kebutuhan_ideal - guru_skrg
                    
                    rincian_provinsi_all[i].append({
                        'provinsi': prov,
                        'siswa_masa_depan': siswa_masa_depan,
                        'guru_eksisting': guru_skrg,
                        'kebutuhan_ideal': kebutuhan_ideal,
                        'selisih': selisih_prov
                    })

        # Urutkan berdasarkan yang paling kekurangan guru (selisih terbesar)
        for i in range(3):
            rincian_provinsi_all[i] = sorted(rincian_provinsi_all[i], key=lambda x: x['selisih'], reverse=True)

        return {
            'tahun': df_year['Tahun'].tolist(), 
            'siswa': df_year['Jml_Siswa'].tolist(), 
            'guru': df_year['Jml_Guru'].tolist(), 
            'future_years': future_years, 
            'future_students': future_students, 
            'kebutuhan_guru': kebutuhan_guru, 
            'kekurangan_guru': kekurangan_guru, 
            'insight': insight_nasional,
            'mape': mape,
            'status_akurasi': status_akurasi,
            'tabel_evaluasi': tabel_evaluasi,
            'rincian_provinsi_all': rincian_provinsi_all
        }

    semua_prediksi = {'Nasional': hitung_prediksi(df)}
    for jenjang in ['RA', 'MI', 'MTs', 'MA']:
        df_filter = df[df['Jenjang'] == jenjang]
        semua_prediksi[jenjang] = hitung_prediksi(df_filter) if not df_filter.empty else semua_prediksi['Nasional']

    return render_template("forecasting.html", semua_prediksi=semua_prediksi, data_awal=semua_prediksi['Nasional'])

# LAPORAN
@app.route('/laporan')
def laporan():
    if 'loggedin' not in session: return redirect(url_for('login'))

    query = "SELECT kode_wilayah, Provinsi, Jenjang, Tahun, Jml_Siswa, Jml_Guru FROM data_forecasting ORDER BY Tahun DESC, Provinsi ASC"
    df = pd.read_sql(query, engine)
    df['Jenjang'] = df['Jenjang'].astype(str).str.strip()
    tahun_list = sorted(df['Tahun'].unique().tolist(), reverse=True)
    return render_template("laporan.html", tabel=df.to_dict(orient='records'), tahun_list=tahun_list)

@app.route('/import_excel', methods=['POST'])
def import_excel():
    if 'loggedin' not in session or session.get('role') != 'Super Admin': 
        return redirect(url_for('login'))

    if 'file_excel' not in request.files:
        flash('Tidak ada file yang diunggah!', 'danger')
        return redirect(url_for('laporan'))
    
    file = request.files['file_excel']
    
    if file.filename == '':
        flash('File belum dipilih!', 'danger')
        return redirect(url_for('laporan'))

    if file and (file.filename.endswith('.xlsx') or file.filename.endswith('.xls')):
        try:
            df_baru = pd.read_excel(file)
            with engine.begin() as conn:
                df_baru.to_sql(name='data_forecasting', con=conn, if_exists='append', index=False)
            
            flash('Data Excel berhasil diimpor ke dalam sistem!', 'success')
        except Exception as e:
            flash(f'Gagal mengimpor data. Pastikan format kolom sama persis! Error: {str(e)}', 'danger')
    else:
        flash('Format file harus .xlsx atau .xls', 'danger')

    return redirect(url_for('laporan'))

@app.route('/hapus_data_tahun', methods=['POST'])
def hapus_data_tahun():
    if 'loggedin' not in session or session.get('role') != 'Super Admin': 
        return redirect(url_for('login'))

    tahun_hapus = request.form['tahun_hapus']

    try:
        with engine.begin() as conn:
            query = text("DELETE FROM data_forecasting WHERE Tahun = :t")
            conn.execute(query, {"t": tahun_hapus})
        
        flash(f'Seluruh data pada tahun {tahun_hapus} berhasil dihapus!', 'success')
    except Exception as e:
        flash(f'Gagal menghapus data: {str(e)}', 'danger')

    return redirect(url_for('laporan'))

# CRUD KELOLA PENGGUNA
@app.route('/kelola_pengguna', methods=['GET', 'POST'])
def kelola_pengguna():
    if 'loggedin' not in session: return redirect(url_for('login'))
    if session['role'] != 'Super Admin': 
        return "Akses Ditolak! Hanya Super Admin yang bisa membuka halaman ini."

    if request.method == 'POST':
        username = request.form['username']
        nama_lengkap = request.form['nama_lengkap']
        role = request.form['role']
        password = generate_password_hash(request.form['password'])

        with engine.begin() as conn:
            query = text("INSERT INTO users (username, password, nama_lengkap, role) VALUES (:u, :p, :n, :r)")
            conn.execute(query, {"u": username, "p": password, "n": nama_lengkap, "r": role})
        flash('Pengguna baru berhasil ditambahkan!', 'success')
        return redirect(url_for('kelola_pengguna'))

    with engine.connect() as conn:
        users = conn.execute(text("SELECT id, username, nama_lengkap, role FROM users")).mappings().all()

    return render_template('kelola_pengguna.html', users=users)

@app.route('/hapus_pengguna/<int:id>')
def hapus_pengguna(id):
    if 'loggedin' not in session or session['role'] != 'Super Admin': return redirect(url_for('login'))
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM users WHERE id = :id"), {"id": id})
    flash('Pengguna berhasil dihapus!', 'success')
    return redirect(url_for('kelola_pengguna'))

if __name__ == '__main__':
    app.run(debug=True)