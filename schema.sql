CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE,
    password_hash TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE recipe (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    name TEXT,
    ingredients TEXT,
    instructions TEXT NOT NULL,
    comment TEXT,
    grade INTEGER
);

CREATE TABLE classes (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    value TEXT NOT NULL,
    UNIQUE (title, value)
);

CREATE TABLE recipe_classes (
    recipe_id INTEGER NOT NULL REFERENCES recipe(id) ON DELETE CASCADE,
    class_id INTEGER NOT NULL REFERENCES classes(id),
    PRIMARY KEY (recipe_id, class_id)
);

CREATE TABLE comments (
    id INTEGER PRIMARY KEY,
    recipe_id INTEGER NOT NULL REFERENCES recipe(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id),
    content TEXT NOT NULL,
    sent_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE ratings (
    id INTEGER PRIMARY KEY,
    recipe_id INTEGER NOT NULL REFERENCES recipe(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id),
    grade INTEGER NOT NULL CHECK (grade BETWEEN 1 AND 5),
    UNIQUE (recipe_id, user_id)
);

CREATE INDEX idx_ratings_recipe ON ratings (recipe_id, grade);
CREATE INDEX idx_comments_recipe ON comments (recipe_id);
CREATE INDEX idx_recipe_user ON recipe (user_id);
CREATE INDEX idx_recipe_name ON recipe (name);
CREATE INDEX idx_recipe_classes_class ON recipe_classes (class_id);

INSERT INTO classes (title, value) VALUES
    ('Ruokalaji', 'Alkuruoka'),
    ('Ruokalaji', 'Pääruoka'),
    ('Ruokalaji', 'Jälkiruoka'),
    ('Ruokavalio', 'Gluteeniton'),
    ('Ruokavalio', 'Laktoositon'),
    ('Ruokavalio', 'Vegaaninen');