import sqlite3
 
DB_NAME = "incident_system.db"
 
def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn
 
def initialize_database():
    """Create tables if they don't already exist. Safe to call every run —
    does NOT wipe existing data."""
    conn = get_connection()
 
    with open("schema.sql", "r") as file:
        sql_script = file.read()
 
    conn.executescript(sql_script)
    conn.commit()
    conn.close()
 
def reset_database():
    """Drop all tables and recreate them from scratch. Use for testing or
    when you explicitly want a clean slate — this deletes all data."""
    conn = get_connection()
    conn.executescript("""
        DROP TABLE IF EXISTS comments;
        DROP TABLE IF EXISTS incidents;
        DROP TABLE IF EXISTS users;
    """)
    conn.commit()
    conn.close()
    initialize_database()
