from werkzeug.security import generate_password_hash, check_password_hash
import db

def create_user(username, password):
    password_hash = generate_password_hash(password)
    try:
        db.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                   [username, password_hash])
    except sqlite3.IntegrityError:
        return False

def get_user(user_id):
    rows = db.query("SELECT id, username FROM users WHERE id = ?", [user_id])
    return rows[0] if rows else None

def check_login(username, password):
    """Palauttaa käyttäjän id:n, jos tunnus ja salasana täsmäävät, muuten None."""
    rows = db.query("SELECT id, password_hash FROM users WHERE username = ?", [username])
    if not rows:
        return None
    if check_password_hash(rows[0]["password_hash"], password):
        return rows[0]["id"]
    return None