from sqlalchemy import text
from db_connection import get_engine

def create_tables():
    engine = get_engine()

    with engine.connect() as conn:
        with open("schema.sql", "r") as file:
            schema = file.read()

        for stmt in schema.split(";"):
            if stmt.strip():
                conn.execute(text(stmt))

    print("✅ Tables Created Successfully!")

if __name__ == "__main__":
    create_tables()
