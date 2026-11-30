from db import DB_PATH, reset_database

if __name__ == "__main__":
    reset_database()
    print(f"Banco de dados criado e populado com sucesso em: {DB_PATH}")
