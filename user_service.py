from database import get_connection
from models import User
 
 
def create_user(name, role):
    conn = get_connection()
    cursor = conn.cursor()
 
    cursor.execute("INSERT INTO users (name, role) VALUES (?, ?)", (name, role))
 
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id
 
 
def list_users():
    conn = get_connection()
    cursor = conn.cursor()
 
    cursor.execute("SELECT id, name, role FROM users ORDER BY id")
    users = [User.from_row(row) for row in cursor.fetchall()]
 
    conn.close()
    return users
 
 
def user_exists(user_id):
    conn = get_connection()
    cursor = conn.cursor()
 
    cursor.execute("SELECT 1 FROM users WHERE id = ?", (user_id,))
    exists = cursor.fetchone() is not None
 
    conn.close()
    return exists