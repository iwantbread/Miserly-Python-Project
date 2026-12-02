import hashlib
import hmac
import secrets
import sqlite3

from .errors import DuplicateError, ValidationError
from .validation import validate_age, validate_email, validate_name

SCHEMA = [
    """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        foreName TEXT NOT NULL,
        surName TEXT NOT NULL,
        age INTEGER NOT NULL,
        email TEXT UNIQUE NOT NULL COLLATE NOCASE
    )
    """,
]

PUBLIC_USER_COLUMNS = "id, foreName, surName, age, email, is_admin"
PASSWORD_ROUNDS = 600_000


def _password_digest(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PASSWORD_ROUNDS)


def _hash_password(password):
    salt = secrets.token_bytes(16)
    return f"{salt.hex()}:{_password_digest(password, salt).hex()}"


def migrate_accounts(connection):
    columns = {row["name"] for row in connection.execute("PRAGMA table_info(users)")}
    if "password_hash" in columns:
        return

    connection.execute("ALTER TABLE users ADD COLUMN password_hash TEXT NOT NULL DEFAULT ''")
    connection.execute("ALTER TABLE users ADD COLUMN is_admin INTEGER NOT NULL DEFAULT 0")
    connection.execute("ALTER TABLE users ADD COLUMN login_name TEXT")
    for user in connection.execute("SELECT id, foreName FROM users").fetchall():
        password = "_" + user["foreName"].lower()
        connection.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (_hash_password(password), user["id"]),
        )

    email = "admin@miserly.local"
    suffix = 1
    while connection.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
        email = f"admin{suffix}@miserly.local"
        suffix += 1
    connection.execute(
        """INSERT INTO users (foreName, surName, age, email, password_hash, is_admin, login_name)
           VALUES ('Admin', 'Miserly', 0, ?, ?, 1, 'Admin')""",
        (email, _hash_password("Admin01")),
    )


def authenticate_user(connection, login, password):
    login = login.strip()
    if not password.strip() or len(password) > 128:
        raise ValidationError("Enter a password of up to 128 characters.")
    if login.lower() == "admin":
        field, value = "login_name", "Admin"
    else:
        field, value = "email", validate_email(login)

    row = connection.execute(
        f"SELECT {PUBLIC_USER_COLUMNS}, password_hash FROM users WHERE {field} = ?", (value,)
    ).fetchone()
    # Do the same hashing work for an unknown account.
    salt, expected = row["password_hash"].split(":") if row else ("00" * 16, "00" * 32)
    digest = _password_digest(password, bytes.fromhex(salt))
    if hmac.compare_digest(digest, bytes.fromhex(expected)) and row:
        user = dict(row)
        del user["password_hash"]
        return user
    return None


def register_user(connection, foreName, surName, age, email, password, *, is_admin=False) -> int:
    """Create a user and return the new user's ID."""
    profile = (
        validate_name(foreName, "first name"),
        validate_name(surName, "second name"),
        validate_age(age),
        validate_email(email),
    )
    if not password.strip() or not 8 <= len(password) <= 128:
        raise ValidationError("Password must be 8–128 characters and cannot be blank.")
    values = (*profile, _hash_password(password), int(is_admin))
    query = """INSERT INTO users (foreName, surName, age, email, password_hash, is_admin)
               VALUES (?, ?, ?, ?, ?, ?)"""
    try:
        with connection:
            return connection.execute(query, values).lastrowid
    except sqlite3.IntegrityError:
        raise DuplicateError("an account with that email already exists")


def get_user(connection, user_id: int):
    row = connection.execute(
        f"SELECT {PUBLIC_USER_COLUMNS} FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    return dict(row) if row else None


def fetch_user(connection, **criteria) -> list[dict]:
    """Search by id, foreName, surName and/or email. Intended for admin use only."""
    allowed = {"id", "foreName", "surName", "email"}
    nocase = {"foreName", "surName", "email"}

    if not criteria:
        raise ValueError("Provide at least one field to search by")

    clauses, params = [], []
    for field, value in criteria.items():
        if field not in allowed:
            raise ValueError(f"Cannot search by '{field}'")
        if field in nocase:
            clauses.append(f"{field} = ? COLLATE NOCASE")
            value = str(value).strip()
        else:
            clauses.append(f"{field} = ?")
        params.append(value)

    query = f"SELECT {PUBLIC_USER_COLUMNS} FROM users WHERE " + " AND ".join(clauses)
    return [dict(row) for row in connection.execute(query, params).fetchall()]


def fetch_all_users(connection, *, include_admins=True) -> list[dict]:
    query = f"SELECT {PUBLIC_USER_COLUMNS} FROM users"
    if not include_admins:
        query += " WHERE is_admin = 0"
    rows = connection.execute(query).fetchall()
    return [dict(row) for row in rows]


def update_user(connection, user_id: int, **changes) -> bool:
    """Change chosen fields of one user. Returns False if the user doesn't exist."""
    validators = {
        "foreName": lambda v: validate_name(v, "first name"),
        "surName": lambda v: validate_name(v, "second name"),
        "age": validate_age,
        "email": validate_email,
    }
    if not changes:
        raise ValueError("Provide at least one field to update")

    clauses, params = [], []
    for field, value in changes.items():
        if field not in validators:
            raise ValueError(f"Cannot update '{field}'")
        clauses.append(f"{field} = ?")
        params.append(validators[field](value))
    params.append(user_id)

    query = "UPDATE users SET " + ", ".join(clauses) + " WHERE id = ?"
    try:
        with connection:
            return connection.execute(query, params).rowcount > 0
    except sqlite3.IntegrityError:
        raise DuplicateError("that email is already used by another account")


def delete_user(connection, user_id: int) -> bool:
    """Delete a user and, through the foreign key, all of their purchases."""
    with connection:
        deleted = connection.execute(
            """DELETE FROM users WHERE id = ? AND
               (is_admin = 0 OR EXISTS (SELECT 1 FROM users WHERE is_admin = 1 AND id != ?))""",
            (user_id, user_id),
        ).rowcount
        if not deleted and get_user(connection, user_id):
            raise ValidationError("The last admin account cannot be deleted.")
        return bool(deleted)
