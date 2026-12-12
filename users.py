from werkzeug.security import generate_password_hash, check_password_hash
import db

def create_user(username, password):
    password_hash = generate_password_hash(password)
    try:
        db.execute("INSERT INTO users (username, password_hash, created_at) "
                   "VALUES (?, ?, datetime('now'))",
                   [username, password_hash])
    except sqlite3.IntegrityError:
        return False
    return True

def get_user(user_id):
    rows = db.query(
        "SELECT id, username, "
        "datetime(created_at, 'localtime') AS created_at, "
        "CAST(julianday('now') - julianday(created_at) AS INTEGER) AS age_days "
        "FROM users WHERE id = ?", [user_id])
    return rows[0] if rows else None

def check_login(username, password):
    """Palauttaa käyttäjän id:n, jos tunnus ja salasana täsmäävät, muuten None."""
    rows = db.query("SELECT id, password_hash FROM users WHERE username = ?", [username])
    if not rows:
        return None
    if check_password_hash(rows[0]["password_hash"], password):
        return rows[0]["id"]
    return None