import sqlite3
from flask import Flask, redirect, render_template, request, session, abort, flash
import config
import users
import recipes

app = Flask(__name__)
app.secret_key = config.secret_key

def require_login():
    if "user_id" not in session:
        abort(403)

def get_own_recipe(recipe_id):
    require_login()
    recipe = recipes.get_recipe(recipe_id)
    if not recipe:
        abort(404)
    if recipe["user_id"] != session["user_id"]:
        abort(403)
    return recipe

def read_recipe_form():
    """Lukee ja tarkistaa reseptilomakkeen. Palauttaa (arvot, virheviesti)."""
    name = request.form["dish_name"].strip()
    dish_type = request.form.get("dish_type")
    diet = ", ".join(d for d in request.form.getlist("diet") if d in recipes.DIETS)
    ingredients = request.form["ingredients"]
    comment = request.form["comment"]
    grade = request.form.get("grade")

    if not name or not dish_type or not grade:
        return None, "Täytä vähintään nimi, ruokalaji ja arvosana"
    if dish_type not in recipes.DISH_TYPES:
        abort(400)
    if grade not in ("1", "2", "3", "4", "5"):
        abort(400)
    return (name, dish_type, diet, ingredients, comment, int(grade)), None

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"].strip()
    password = request.form["password"]
    user_id = users.check_login(username, password)
    if user_id is None:
        flash("VIRHE: virheellinen tunnus tai salasana")
    else:
        session["user_id"] = user_id
        session["username"] = username
    return redirect("/")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html", filled={})
    
    if request.method == "POST":
        username = request.form["username"].strip()
        if len(username) < 3:
            flash("VIRHE: tunnuksen on oltava vähintään 3 merkkiä pitkä")
            return render_template("register.html", filled={"username": username})
        elif len(username) > 20:
            flash("VIRHE: tunnuksen on oltava enintään 20 merkkiä pitkä")
            return render_template("register.html", filled={"username": username})
        password1 = request.form["password1"]
        password2 = request.form["password2"]
        if password1 != password2:
            flash("VIRHE: salasanat eivät täsmää")
            return render_template("register.html", filled={"username": username})
        try:
            users.create_user(username, password1)
        except sqlite3.IntegrityError:
            flash("VIRHE: valitsemasi käyttäjätunnus on jo käytössä")
            return render_template("register.html", filled={"username": username})
        flash("Käyttäjä luotu onnistuneesti. Voit nyt kirjautua sisään.")
        return redirect("/")

@app.route("/user/<int:user_id>")
def show_user(user_id):
    user = users.get_user(user_id)
    if not user:
        abort(404)

    user_recipes = recipes.get_recipes_by_user(user_id)
    by_type = {}
    for dish_type in recipes.DISH_TYPES:
        by_type[dish_type] = [r for r in user_recipes if r["dish_type"] == dish_type]

    return render_template("user.html", user=user, count=len(user_recipes), by_type=by_type)

@app.route("/recipes")
def recipes_page():
    results = recipes.get_all_recipes()
    return render_template("recipes.html", recipes=results)

@app.route("/starters")
def starters():
    results = recipes.get_recipes_by_type("Alkuruoka")
    return render_template("starters.html", recipes=results)

@app.route("/mains")
def mains():
    results = recipes.get_recipes_by_type("Pääruoka")
    return render_template("mains.html", recipes=results)

@app.route("/desserts")
def desserts():
    results = recipes.get_recipes_by_type("Jälkiruoka")
    return render_template("desserts.html", recipes=results)

@app.route("/recipe/<int:recipe_id>")
def show_recipe(recipe_id):
    recipe = recipes.get_recipe(recipe_id)
    if not recipe:
        abort(404)
    comments = recipes.get_comments(recipe_id)
    return render_template("recipe.html", recipe=recipe, comments=comments)

@app.route("/add_recipe")
def add_recipe():
    require_login()
    return render_template("add_recipe.html")

@app.route("/send", methods=["POST"])
def send():
    require_login()
    values, error = read_recipe_form()
    if error:
        return error
    recipe_id = recipes.add_recipe(session["user_id"], *values)
    return redirect("/recipe/" + str(recipe_id))

@app.route("/edit_recipe/<int:recipe_id>", methods=["GET", "POST"])
def edit_recipe(recipe_id):
    recipe = get_own_recipe(recipe_id)
    if request.method == "GET":
        return render_template("edit_recipe.html", recipe=recipe)

    values, error = read_recipe_form()
    if error:
        return error
    recipes.update_recipe(recipe_id, *values)
    return redirect("/recipe/" + str(recipe_id))

@app.route("/delete_recipe/<int:recipe_id>", methods=["POST"])
def delete_recipe(recipe_id):
    get_own_recipe(recipe_id)
    recipes.delete_recipe(recipe_id)
    return redirect("/recipes")

@app.route("/search")
def search():
    name = request.args.get("name", "").strip()
    author = request.args.get("author", "").strip()
    comment = request.args.get("comment", "").strip()
    dish_types = [d for d in request.args.getlist("dish_type") if d in recipes.DISH_TYPES]
    diets = [d for d in request.args.getlist("diet") if d in recipes.DIETS]
    grades = [int(g) for g in request.args.getlist("grade") if g in ("1", "2", "3", "4", "5")]

    searched = bool(request.args)
    results = []
    if searched:
        results = recipes.search_recipes(name, author, comment, dish_types, diets, grades)

    return render_template("search.html", results=results, searched=searched,
                           name=name, author=author, comment=comment,
                           dish_types=dish_types, diets=diets, grades=grades)

@app.route("/add_comment/<int:recipe_id>", methods=["POST"])
def add_comment(recipe_id):
    require_login()
    if not recipes.get_recipe(recipe_id):
        abort(404)
    content = request.form["content"].strip()
    if not content or len(content) > 1000:
        abort(400)
    recipes.add_comment(recipe_id, session["user_id"], content)
    return redirect("/recipe/" + str(recipe_id))

@app.route("/delete_comment/<int:comment_id>", methods=["POST"])
def delete_comment(comment_id):
    require_login()
    comment = recipes.get_comment(comment_id)
    if not comment:
        abort(404)
    if comment["user_id"] != session["user_id"]:
        abort(403)
    recipes.delete_comment(comment_id)
    return redirect("/recipe/" + str(comment["recipe_id"]))

if __name__ == "__main__":
    app.run(debug=True)