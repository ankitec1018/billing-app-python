from storage.db import get_connection

def init_db():
    with open("storage/schema.sql", "r") as f:
        schema = f.read()

    conn = get_connection()
    conn.executescript(schema)
    conn.close()


if __name__ == "__main__":
    init_db()
    print("Database initialized")
