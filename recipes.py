import db

DISH_TYPES = ("Alkuruoka", "Pääruoka", "Jälkiruoka")
DIETS = ("Gluteeniton", "Laktoositon", "Vegaaninen")

BASE_SELECT = ("SELECT r.id, r.user_id, r.name, r.dish_type, r.diet, r.ingredients, "
               "r.comment, r.grade, u.username "
               "FROM recipe r JOIN users u ON u.id = r.user_id")

def add_recipe(user_id, name, dish_type, diet, ingredients, comment, grade):
    db.execute(
        "INSERT INTO recipe (user_id, name, dish_type, diet, ingredients, comment, grade) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        [user_id, name, dish_type, diet, ingredients, comment, grade])
    return db.last_insert_id()

def get_recipe(recipe_id):
    rows = db.query(BASE_SELECT + " WHERE r.id = ?", [recipe_id])
    return rows[0] if rows else None

def get_all_recipes():
    return db.query(BASE_SELECT + " ORDER BY r.name")

def get_recipes_by_type(dish_type):
    return db.query(BASE_SELECT + " WHERE r.dish_type = ? ORDER BY r.name", [dish_type])

def get_recipes_by_user(user_id):
    return db.query(BASE_SELECT + " WHERE r.user_id = ? ORDER BY r.name", [user_id])

def update_recipe(recipe_id, name, dish_type, diet, ingredients, comment, grade):
    db.execute(
        "UPDATE recipe SET name = ?, dish_type = ?, diet = ?, "
        "ingredients = ?, comment = ?, grade = ? WHERE id = ?",
        [name, dish_type, diet, ingredients, comment, grade, recipe_id])

def delete_recipe(recipe_id):
    db.execute("DELETE FROM recipe WHERE id = ?", [recipe_id])

def search_recipes(name="", author="", comment="", dish_types=(), diets=(), grades=()):
    sql = BASE_SELECT + " WHERE 1 = 1"
    params = []

    if name:
        sql += " AND py_lower(r.name) LIKE ?"
        params.append("%" + name.lower() + "%")
    if author:
        sql += " AND py_lower(u.username) LIKE ?"
        params.append("%" + author.lower() + "%")
    if comment:
        sql += " AND py_lower(r.comment) LIKE ?"
        params.append("%" + comment.lower() + "%")
    if dish_types:
        sql += " AND r.dish_type IN (" + ", ".join("?" * len(dish_types)) + ")"
        params += list(dish_types)
    if grades:
        sql += " AND r.grade IN (" + ", ".join("?" * len(grades)) + ")"
        params += list(grades)
    for diet in diets:
        sql += " AND r.diet LIKE ?"
        params.append("%" + diet + "%")

    sql += " ORDER BY r.name"
    return db.query(sql, params)

# --- comments ---

def get_comments(recipe_id):
    return db.query(
        "SELECT c.id, c.user_id, c.content, "
        "datetime(c.sent_at, 'localtime') AS sent_at, u.username "
        "FROM comments c JOIN users u ON u.id = c.user_id "
        "WHERE c.recipe_id = ? ORDER BY c.id", [recipe_id])

def get_comment(comment_id):
    rows = db.query("SELECT id, recipe_id, user_id FROM comments WHERE id = ?", [comment_id])
    return rows[0] if rows else None

def add_comment(recipe_id, user_id, content):
    db.execute("INSERT INTO comments (recipe_id, user_id, content) VALUES (?, ?, ?)",
               [recipe_id, user_id, content])

def delete_comment(comment_id):
    db.execute("DELETE FROM comments WHERE id = ?", [comment_id])