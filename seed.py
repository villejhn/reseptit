import random
import sqlite3

from werkzeug.security import generate_password_hash

db = sqlite3.connect("database.db")

db.execute("DELETE FROM ratings")
db.execute("DELETE FROM comments")
db.execute("DELETE FROM recipe_classes")
db.execute("DELETE FROM recipe")
db.execute("DELETE FROM users")

USER_COUNT = 1000
RECIPE_COUNT = 10**5
COMMENT_COUNT = 10**6
RATING_COUNT = 10**6

dish_type_ids = [row[0] for row in db.execute(
    "SELECT id FROM classes WHERE title = 'Ruokalaji'")]
diet_ids = [row[0] for row in db.execute(
    "SELECT id FROM classes WHERE title = 'Ruokavalio'")]

# Kaikilla testikäyttäjillä on sama salasana "salasana", jotta
# sovellusta voi kokeilla kirjautumalla esimerkiksi tunnuksella user1.
password_hash = generate_password_hash("salasana")
db.executemany("INSERT INTO users (username, password_hash, created_at) "
               "VALUES (?, ?, datetime('now'))",
               [("user" + str(i), password_hash) for i in range(1, USER_COUNT + 1)])

db.executemany("INSERT INTO recipe (user_id, name, ingredients, instructions, comment, grade) "
               "VALUES (?, ?, ?, ?, ?, ?)",
               [(random.randint(1, USER_COUNT), "recipe" + str(i),
                 "ingredients" + str(i), "instructions" + str(i),
                 "comment" + str(i), random.randint(1, 5))
                for i in range(1, RECIPE_COUNT + 1)])

recipe_classes = []
for recipe_id in range(1, RECIPE_COUNT + 1):
    recipe_classes.append((recipe_id, random.choice(dish_type_ids)))
    for diet_id in random.sample(diet_ids, random.randint(0, len(diet_ids))):
        recipe_classes.append((recipe_id, diet_id))
db.executemany("INSERT INTO recipe_classes (recipe_id, class_id) VALUES (?, ?)",
               recipe_classes)

db.executemany("INSERT INTO comments (recipe_id, user_id, content, sent_at) "
               "VALUES (?, ?, ?, datetime('now'))",
               [(random.randint(1, RECIPE_COUNT), random.randint(1, USER_COUNT),
                 "comment" + str(i))
                for i in range(1, COMMENT_COUNT + 1)])

# Sama käyttäjä voi arvostella reseptin vain kerran, joten
# toistuvat (resepti, käyttäjä)-parit ohitetaan.
db.executemany("INSERT OR IGNORE INTO ratings (recipe_id, user_id, grade) "
               "VALUES (?, ?, ?)",
               [(random.randint(1, RECIPE_COUNT), random.randint(1, USER_COUNT),
                 random.randint(1, 5))
                for _ in range(RATING_COUNT)])

db.commit()
db.close()
