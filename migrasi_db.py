import pandas as pd
from sqlalchemy import create_engine, text

# Koneksi database (sesuaikan kalau password root-nya beda)
engine = create_engine('mysql+pymysql://root:@localhost/dashboard_pusdatin')

def migrasi_semua_data():
    print("⏳ 1. Membaca data dari CSV yang sudah bersih...")
    df_inf = pd.read_csv('data_master_inferensial.csv')
    df_fc = pd.read_csv('data_master_forecasting.csv')

    # Bersihkan spasi gaib di teks (mencegah error relasi antar tabel)
    df_inf['Jenjang'] = df_inf['Jenjang'].astype(str).str.strip()
    df_fc['Jenjang'] = df_fc['Jenjang'].astype(str).str.strip()
    df_inf['Provinsi'] = df_inf['Provinsi'].astype(str).str.strip()
    df_fc['Provinsi'] = df_fc['Provinsi'].astype(str).str.strip()

    # 🟢 Pastikan kolom angka dibaca murni sebagai Integer (Bilangan Bulat)
    # Ini buat jaga-jaga kalau ada sel kosong di CSV biar nggak bikin error
    kolom_angka_inf = ['Jml_Siswa', 'Jml_Guru', 'Total_Kelas', 'Kelas_Rusak_Berat']
    for kol in kolom_angka_inf:
        df_inf[kol] = pd.to_numeric(df_inf[kol], errors='coerce').fillna(0).astype(int)

    kolom_angka_fc = ['Jml_Siswa', 'Jml_Guru', 'Tahun']
    for kol in kolom_angka_fc:
        df_fc[kol] = pd.to_numeric(df_fc[kol], errors='coerce').fillna(0).astype(int)

    print("🧹 2. Membersihkan database lama...")
    with engine.begin() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS=0;"))
        conn.execute(text("TRUNCATE TABLE data_forecasting;"))
        conn.execute(text("TRUNCATE TABLE data_inferensial;"))
        conn.execute(text("TRUNCATE TABLE wilayah;"))
        conn.execute(text("TRUNCATE TABLE jenjang;"))
        conn.execute(text("SET FOREIGN_KEY_CHECKS=1;"))

    print("⏳ 3. Mengisi Tabel Master Wilayah...")
    wilayah_unik = df_inf[['Kode_Wilayah', 'Provinsi']].drop_duplicates()
    wilayah_unik = wilayah_unik.rename(columns={'Kode_Wilayah': 'kode_wilayah'})
    wilayah_unik.to_sql('wilayah', con=engine, if_exists='append', index=False)

    print("⏳ 4. Mengisi Tabel Master Jenjang...")
    data_jenjang = pd.DataFrame({
        'Jenjang': ['RA', 'MI', 'MTs', 'MA'],
        'nama_jenjang': ['Raudhatul Athfal', 'Madrasah Ibtidaiyah', 'Madrasah Tsanawiyah', 'Madrasah Aliyah']
    })
    data_jenjang.to_sql('jenjang', con=engine, if_exists='append', index=False)

    print("⏳ 5. Memasukkan Data Inferensial...")
    df_inf = df_inf.rename(columns={'Kode_Wilayah': 'kode_wilayah'})
    kolom_db_inf = ['kode_wilayah', 'Provinsi', 'Jenjang', 'Jml_Siswa', 'Jml_Guru', 'Total_Kelas', 'Kelas_Rusak_Berat']
    df_inf_bersih = df_inf[kolom_db_inf]
    df_inf_bersih.to_sql('data_inferensial', con=engine, if_exists='append', index=False)

    print("⏳ 6. Memasukkan Data Forecasting...")
    df_fc = df_fc.rename(columns={'Kode_Wilayah': 'kode_wilayah'})
    kolom_db_fc = ['kode_wilayah', 'Provinsi', 'Jenjang', 'Tahun', 'Jml_Siswa', 'Jml_Guru']
    df_fc_bersih = df_fc[kolom_db_fc]
    df_fc_bersih.to_sql('data_forecasting', con=engine, if_exists='append', index=False)

    print("✅ MIGRASI SUKSES 100%! Data CSV yang baru sudah masuk ke MySQL dengan rapi.")

if __name__ == '__main__':
    migrasi_semua_data()