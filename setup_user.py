from sqlalchemy import create_engine, text
from werkzeug.security import generate_password_hash

# Koneksi database
engine = create_engine('mysql+pymysql://root:@localhost/dashboard_pusdatin')

def setup_database_user():
    with engine.begin() as conn:
        print("Membuat tabel users")
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                nama_lengkap VARCHAR(100) NOT NULL,
                role VARCHAR(50) NOT NULL
            ) ENGINE=InnoDB;
        """))
        
        # Enkripsi password 'admin123'
        hashed_pw = generate_password_hash('admin123')
        
        # Pake IGNORE biar kalau di-run berkali-kali nggak error duplicate
        conn.execute(text("""
            INSERT IGNORE INTO users (username, password, nama_lengkap, role) 
            VALUES ('admin', :pw, 'Administrator Pusat', 'Super Admin')
        """), {"pw": hashed_pw})
        
    print("Berhasil")

if __name__ == '__main__':
    setup_database_user()