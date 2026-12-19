
import hashlib
import secrets
import hmac
import sqlite3

from database import connect_database


HASH_ITERATIONS = 260000


def hash_password(password):
    """Hash a password securely."""

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        HASH_ITERATIONS
    )

    return (
        f"pbkdf2_sha256${HASH_ITERATIONS}"
        f"${salt.hex()}${password_hash.hex()}"
    )


def verify_password(password, stored_hash):
    """Verify a password against its stored hash."""

    try:
        algorithm, iterations, salt_hex, hash_hex = stored_hash.split("$")

        if algorithm != "pbkdf2_sha256":
            return False

        salt = bytes.fromhex(salt_hex)
        expected_hash = bytes.fromhex(hash_hex)

        entered_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            int(iterations)
        )

        return hmac.compare_digest(
            entered_hash,
            expected_hash
        )

    except (ValueError, TypeError, AttributeError):
        return False


def authenticate_user(email, password):
    """Login an existing user."""

    email = email.strip().lower()

    if not email or not password:
        return None

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                User_ID,
                First_Name,
                Middle_Name,
                Last_Name,
                Email,
                Password_Hash,
                Role,
                Green_Points
            FROM Users
            WHERE LOWER(Email) = ?
        """, (email,))

        user = cursor.fetchone()

        if user is None:
            return None

        if not verify_password(password, user[5]):
            return None

        return {
            "User_ID": user[0],
            "First_Name": user[1],
            "Middle_Name": user[2],
            "Last_Name": user[3],
            "Email": user[4],
            "Role": user[6],
            "Green_Points": user[7]
        }

    finally:
        connection.close()


def register_user(
    first_name,
    middle_name,
    last_name,
    email,
    password
):
    """Register a new student account."""

    first_name = first_name.strip()
    middle_name = middle_name.strip()
    last_name = last_name.strip()
    email = email.strip().lower()

    if not first_name or not last_name or not email or not password:
        return False, "Please fill in all required fields."

    if "@" not in email or "." not in email.split("@")[-1]:
        return False, "Please enter a valid email address."

    if len(password) < 6:
        return False, "Password must contain at least 6 characters."

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT User_ID
            FROM Users
            WHERE LOWER(Email) = ?
        """, (email,))

        if cursor.fetchone() is not None:
            return False, "This email is already registered."

        password_hash = hash_password(password)

        cursor.execute("""
            INSERT INTO Users (
                First_Name,
                Middle_Name,
                Last_Name,
                Email,
                Password_Hash,
                Role,
                Green_Points
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            first_name,
            middle_name if middle_name else None,
            last_name,
            email,
            password_hash,
            "Student",
            0
        ))

        connection.commit()

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:
        return False, "Could not create account. Please check your information."

    finally:
        connection.close()


def set_user_password(email, new_password):
    """Set a new hashed password for an existing account."""

    email = email.strip().lower()

    if not email or not new_password:
        return False

    password_hash = hash_password(new_password)

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE Users
            SET Password_Hash = ?
            WHERE LOWER(Email) = ?
        """, (password_hash, email))

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
