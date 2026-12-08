
import sqlite3
from config import DATABASE_PATH


def get_connection():
    return sqlite3.connect(DATABASE_PATH)


def initialize_database():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            document_type TEXT,
            file_hash TEXT,
            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'Uploaded',
            risk_score REAL DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS verification_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER,
            result TEXT,
            risk_level TEXT,
            findings TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(document_id) REFERENCES documents(id)
        )
    """)

    connection.commit()
    connection.close()


def save_document(filename, document_type, file_hash):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO documents
        (filename, document_type, file_hash)
        VALUES (?, ?, ?)
    """, (filename, document_type, file_hash))

    connection.commit()
    document_id = cursor.lastrowid
    connection.close()

    return document_id


def get_all_documents():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM documents
        ORDER BY upload_date DESC
    """)

    records = cursor.fetchall()
    connection.close()

    return records
