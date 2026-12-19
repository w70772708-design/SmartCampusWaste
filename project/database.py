import sqlite3
import os
import hashlib
import secrets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "SmartCampusWaste.db")


def _quick_hash(password):
    salt = secrets.token_bytes(16)
    pw_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 260000)
    return f"pbkdf2_sha256$260000${salt.hex()}${pw_hash.hex()}"


def connect_database():
    """Create and return a database connection."""
    if not os.path.exists(DB_NAME):
        raise FileNotFoundError(f"Database not found: {DB_NAME}")

    connection = sqlite3.connect(DB_NAME)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def fix_default_passwords():
    """Reset default test accounts passwords to 123456."""
    connection = connect_database()
    try:
        cursor = connection.cursor()
        default_emails = [
            "admin@campus.com",
            "sara@campus.com",
            "omar@campus.com",
            "worker@campus.com",
            "mariam@campus.com"
        ]
        for email in default_emails:
            cursor.execute(
                "UPDATE Users SET Password_Hash = ? WHERE LOWER(Email) = ?",
                (_quick_hash("123456"), email)
            )
        connection.commit()
    finally:
        connection.close()



if __name__ == "__main__":
    fix_default_passwords()
    print("Database connected and default passwords set to: 123456")
