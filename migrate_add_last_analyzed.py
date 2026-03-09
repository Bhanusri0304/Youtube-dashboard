"""
Migration script to add last_analyzed column to channels table.
Run this once to update your database schema.
"""
from sqlalchemy import text
from db_connection import engine

def migrate_add_last_analyzed():
    """Add last_analyzed column to channels table if it doesn't exist."""
    try:
        with engine.connect() as conn:
            # Check if column exists
            check_query = """
                SELECT COLUMN_NAME 
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_NAME='channels' AND COLUMN_NAME='last_analyzed'
            """
            result = conn.execute(text(check_query)).fetchone()
            
            if result is None:
                # Column doesn't exist, add it
                alter_query = """
                    ALTER TABLE channels 
                    ADD COLUMN last_analyzed TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                """
                conn.execute(text(alter_query))
                conn.commit()
                print("✅ Successfully added 'last_analyzed' column to channels table!")
            else:
                print("ℹ️ 'last_analyzed' column already exists in channels table.")
    except Exception as e:
        print(f"❌ Error during migration: {e}")
        raise

if __name__ == "__main__":
    migrate_add_last_analyzed()
