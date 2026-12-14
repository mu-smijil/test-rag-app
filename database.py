
import sqlite3
import os

DB_PATH = "data/app.db"


def get_connection():
    os.makedirs("data", exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    return conn


def initialize_database():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                filename TEXT NOT NULL,
                stored_path TEXT NOT NULL,
                extracted_text TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        """)


def create_user(user_id, username, password_hash, salt):

    try:
        with get_connection() as conn:

            conn.execute("""
                INSERT INTO users
                (id, username, password_hash, salt)
                VALUES (?, ?, ?, ?)
            """, (user_id, username, password_hash, salt))

        return True

    except sqlite3.IntegrityError:
        return False


def get_user(username):

    with get_connection() as conn:

        return conn.execute("""
            SELECT *
            FROM users
            WHERE username = ?
        """, (username,)).fetchone()


def save_document(
    document_id,
    user_id,
    filename,
    stored_path,
    extracted_text
):

    with get_connection() as conn:

        conn.execute("""
            INSERT INTO documents
            (id, user_id, filename, stored_path, extracted_text)
            VALUES (?, ?, ?, ?, ?)
        """, (
            document_id,
            user_id,
            filename,
            stored_path,
            extracted_text
        ))


def get_user_documents(user_id):

    with get_connection() as conn:

        return conn.execute("""
            SELECT id, filename, created_at
            FROM documents
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, (user_id,)).fetchall()


def get_user_document(document_id, user_id):

    with get_connection() as conn:

        return conn.execute("""
            SELECT *
            FROM documents
            WHERE id = ? AND user_id = ?
        """, (document_id, user_id)).fetchone()


def delete_user_document(document_id, user_id):

    with get_connection() as conn:

        return conn.execute("""
            DELETE FROM documents
            WHERE id = ? AND user_id = ?
        """, (document_id, user_id)).rowcount


def save_chat_message(user_id, role, content):

    if role not in ("user", "assistant"):
        raise ValueError("Invalid message role.")

    with get_connection() as conn:

        conn.execute("""
            INSERT INTO chat_messages
            (user_id, role, content)
            VALUES (?, ?, ?)
        """, (user_id, role, content))


def get_chat_history(user_id):

    with get_connection() as conn:

        return conn.execute("""
            SELECT role, content
            FROM chat_messages
            WHERE user_id = ?
            ORDER BY id ASC
        """, (user_id,)).fetchall()


def clear_chat_history(user_id):

    with get_connection() as conn:

        conn.execute("""
            DELETE FROM chat_messages
            WHERE user_id = ?
        """, (user_id,))
