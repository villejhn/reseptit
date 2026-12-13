import db

USER_COUNT = "(SELECT COUNT(*) FROM ratings WHERE recipe_id = r.id)"
USER_SUM = "(SELECT COALESCE(SUM(grade), 0) FROM ratings WHERE recipe_id = r.id)"
USER_AVG = "(SELECT AVG(grade) FROM ratings WHERE recipe_id = r.id)"
TOTAL_AVG = "((r.grade + " + USER_SUM + ") * 1.0 / (1 + " + USER_COUNT + "))"

DISH_TYPE_SQL = ("(SELECT c.value FROM recipe_classes rc JOIN classes c ON c.id = rc.class_id "
                 "WHERE rc.recipe_id = r.id AND c.title = 'Ruokalaji')")
DIET_SQL = ("(SELECT COALESCE(group_concat(c.value, ', '), '') FROM recipe_classes rc "
            "JOIN classes c ON c.id = rc.class_id "
            "WHERE rc.recipe_id = r.id AND c.title = 'Ruokavalio')")

BASE_SELECT = ("SELECT r.id, r.user_id, r.name, r.ingredients, r.instructions, r.comment, r.grade, "
               "u.username, "
               + DISH_TYPE_SQL + " AS dish_type, "
               + DIET_SQL + " AS diet, "
               + USER_AVG + " AS avg_rating, "
               + USER_COUNT + " AS rating_count, "
               + TOTAL_AVG + " AS total_avg "
               "FROM recipe r JOIN users u ON u.id = r.user_id")

def get_classes():
    """Palauttaa {'Ruokalaji': [rivit], 'Ruokavalio': [rivit]}."""
    rows = db.query("SELECT id, title, value FROM classes ORDER BY id")
    classes = {}
    for row in rows:
        classes.setdefault(row["title"], []).append(row)
    return classes

def get_values(title):
    rows = db.query("SELECT value FROM classes WHERE title = ? ORDER BY id", [title])
    return [r["value"] for r in rows]

def get_recipe_classes(recipe_id):
    return db.query("SELECT c.id, c.title FROM recipe_classes rc "
                    "JOIN classes c ON c.id = rc.class_id WHERE rc.recipe_id = ?",
                    [recipe_id])

def add_recipe(user_id, name, ingredients, instructions, comment, grade, class_ids):
    db.execute("INSERT INTO recipe (user_id, name, ingredients, instructions, comment, grade) "
               "VALUES (?, ?, ?, ?, ?, ?)",
               [user_id, name, ingredients, instructions, comment, grade])
    recipe_id = db.last_insert_id()
    for class_id in class_ids:
        db.execute("INSERT INTO recipe_classes (recipe_id, class_id) VALUES (?, ?)",
                   [recipe_id, class_id])
    return recipe_id

def get_recipe(recipe_id):
    rows = db.query(BASE_SELECT + " WHERE r.id = ?", [recipe_id])
    return rows[0] if rows else None

def recipe_count():
    return db.query("SELECT COUNT(*) FROM recipe")[0][0]

def comment_count():
    return db.query("SELECT COUNT(*) FROM comments")[0][0]

def rating_count():
    return db.query("SELECT COUNT(*) FROM ratings")[0][0]

def get_newest_recipes(limit):
    return db.query(BASE_SELECT + " ORDER BY r.id DESC LIMIT ?", [limit])

def get_all_recipes(page, page_size):
    sql = (BASE_SELECT + " ORDER BY total_avg DESC, rating_count DESC, r.name"
           " LIMIT ? OFFSET ?")
    return db.query(sql, [page_size, page_size * (page - 1)])

def recipe_count_by_type(dish_type):
    sql = ("SELECT COUNT(*) FROM recipe_classes rc JOIN classes c ON c.id = rc.class_id "
           "WHERE c.title = 'Ruokalaji' AND c.value = ?")
    return db.query(sql, [dish_type])[0][0]

def get_recipes_by_type(dish_type, page, page_size):
    sql = (BASE_SELECT + " WHERE " + _has_class("Ruokalaji", 1)
           + " ORDER BY r.name LIMIT ? OFFSET ?")
    return db.query(sql, [dish_type, page_size, page_size * (page - 1)])

def get_recipes_by_user(user_id):
    return db.query(BASE_SELECT + " WHERE r.user_id = ? ORDER BY r.name", [user_id])

def update_recipe(recipe_id, name, ingredients, instructions, comment, grade, class_ids):
    db.execute("UPDATE recipe SET name = ?, ingredients = ?, instructions = ?, "
               "comment = ?, grade = ? WHERE id = ?",
               [name, ingredients, instructions, comment, grade, recipe_id])
    db.execute("DELETE FROM recipe_classes WHERE recipe_id = ?", [recipe_id])
    for class_id in class_ids:
        db.execute("INSERT INTO recipe_classes (recipe_id, class_id) VALUES (?, ?)",
                   [recipe_id, class_id])

def _has_class(title, count):
    return ("EXISTS (SELECT 1 FROM recipe_classes rc JOIN classes c ON c.id = rc.class_id "
            "WHERE rc.recipe_id = r.id AND c.title = '" + title + "' AND c.value IN ("
            + ", ".join("?" * count) + "))")

def delete_recipe(recipe_id):
    db.execute("DELETE FROM recipe WHERE id = ?", [recipe_id])

def _search_conditions(criteria):
    """Muodostaa hakuehdoista WHERE-osan ja sen parametrit."""
    sql = " WHERE 1 = 1"
    params = []

    if criteria["keyword"]:
        like = "%" + criteria["keyword"].lower() + "%"
        sql += (" AND (py_lower(r.name) LIKE ?"
                " OR py_lower(r.ingredients) LIKE ?"
                " OR py_lower(r.instructions) LIKE ?)")
        params += [like, like, like]
    if criteria["name"]:
        sql += " AND py_lower(r.name) LIKE ?"
        params.append("%" + criteria["name"].lower() + "%")
    if criteria["author"]:
        sql += " AND py_lower(u.username) LIKE ?"
        params.append("%" + criteria["author"].lower() + "%")
    if criteria["dish_types"]:
        sql += " AND " + _has_class("Ruokalaji", len(criteria["dish_types"]))
        params += criteria["dish_types"]
    if criteria["grades"]:
        sql += (" AND ROUND(" + TOTAL_AVG + ") IN ("
                + ", ".join("?" * len(criteria["grades"])) + ")")
        params += criteria["grades"]
    if criteria["user_min"] is not None:
        sql += " AND " + USER_AVG + " >= ?"
        params.append(criteria["user_min"])
    if criteria["user_max"] is not None:
        sql += " AND " + USER_AVG + " <= ?"
        params.append(criteria["user_max"])
    for diet in criteria["diets"]:
        sql += " AND " + _has_class("Ruokavalio", 1)
        params.append(diet)

    return sql, params

def search_count(criteria):
    where, params = _search_conditions(criteria)
    sql = "SELECT COUNT(*) FROM recipe r JOIN users u ON u.id = r.user_id" + where
    return db.query(sql, params)[0][0]

def search_recipes(criteria, page, page_size):
    where, params = _search_conditions(criteria)
    sql = BASE_SELECT + where + " ORDER BY r.name LIMIT ? OFFSET ?"
    return db.query(sql, params + [page_size, page_size * (page - 1)])

def get_rating_summary(recipe_id):
    row = db.query("SELECT AVG(grade) AS average, COUNT(*) AS count "
                   "FROM ratings WHERE recipe_id = ?", [recipe_id])[0]
    average = round(row["average"], 1) if row["average"] is not None else None
    return {"average": average, "count": row["count"]}

def get_user_rating(recipe_id, user_id):
    rows = db.query("SELECT grade FROM ratings WHERE recipe_id = ? AND user_id = ?",
                    [recipe_id, user_id])
    return rows[0]["grade"] if rows else None

def set_rating(recipe_id, user_id, grade):
    db.execute(
        "INSERT INTO ratings (recipe_id, user_id, grade) VALUES (?, ?, ?) "
        "ON CONFLICT (recipe_id, user_id) DO UPDATE SET grade = excluded.grade",
        [recipe_id, user_id, grade])

# --- comments ---

def get_comments(recipe_id):
    return db.query(
        "SELECT c.id, c.user_id, c.content, "
        "datetime(c.sent_at, 'localtime') AS sent_at, u.username "
        "FROM comments c JOIN users u ON u.id = c.user_id "
        "WHERE c.recipe_id = ? ORDER BY c.id", [recipe_id])

def get_comment(comment_id):
    rows = db.query("SELECT id, recipe_id, user_id, content FROM comments WHERE id = ?",
                    [comment_id])
    return rows[0] if rows else None

def add_comment(recipe_id, user_id, content):
    db.execute("INSERT INTO comments (recipe_id, user_id, content) VALUES (?, ?, ?)",
               [recipe_id, user_id, content])

def delete_comment(comment_id):
    db.execute("DELETE FROM comments WHERE id = ?", [comment_id])
