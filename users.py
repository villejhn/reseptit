from werkzeug.security import generate_password_hash, check_password_hash
import db

def create_user(username, password):
    password_hash = generate_password_hash(password)
    db.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
               [username, password_hash])

def check_login(username, password):
    """Palauttaa käyttäjän id:n, jos tunnus ja salasana täsmäävät, muuten None."""
    rows = db.query("SELECT id, password_hash FROM users WHERE username = ?", [username])
    if not rows:
        return None
    if check_password_hash(rows[0]["password_hash"], password):
        return rows[0]["id"]
    return None