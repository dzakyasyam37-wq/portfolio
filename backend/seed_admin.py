import sqlite3 
from getpass import getpass
from app.database import DB_PATH
from app.auth import hash_password

def main():
    username = input("username atmin: ").strip()
    password = getpass("password atmin: ")
    if not username or not password:
        print("[!] username dan password gk boleh kosong ygy")
        return
    with sqlite3.connect(DB_PATH) as conn:
        try:
            conn.execute(
                "INSERT INTO admin_users (username, password_hash) VALUES (?, ?)",
                (username, hash_password(password)))
            conn.commit()
            print(f"[ok] Atmin '{username}' berhasil dibuat")
        except sqlite3.IntegrityError:
            print(f"[!] username '{username}' sudah ada")

if __name__ == "__main__":
    main()