import sqlite3
from flask import Flask, redirect, render_template, request, session, abort, flash
from datetime import datetime
import secrets
import config
import users
import recipes

app = Flask(__name__)
app.secret_key = config.secret_key

def require_login():
    if "user_id" not in session:
        flash("VIRHE: kirjaudu ensin sisään")
        abort(redirect("/login"))

def check_csrf():
    token = request.form.get("csrf_token")
    if not token or token != session.get("csrf_token"):
        abort(403)

def parse_grade(value):
    return int(value) if value in ("1", "2", "3", "4", "5") else None

def get_existing_recipe(recipe_id):
    recipe = recipes.get_recipe(recipe_id)
    if not recipe:
        flash("VIRHE: reseptiä ei löytynyt")
        abort(redirect("/recipes"))
    return recipe

def get_own_recipe(recipe_id):
    require_login()
    recipe = get_existing_recipe(recipe_id)
    if recipe["user_id"] != session["user_id"]:
        flash("VIRHE: voit muokata vain omia reseptejäsi")
        abort(redirect("/recipe/" + str(recipe_id)))
    return recipe

def read_recipe_form():
    name = request.form["dish_name"].strip()
    ingredients = request.form["ingredients"].strip()
    instructions = request.form["instructions"].strip()
    comment = request.form["comment"].strip()
    grade = request.form.get("grade")
    dish_type = request.form.get("dish_type")
    diets = request.form.getlist("diet")

    filled = {"dish_name": name, "dish_type": dish_type, "diet": diets,
              "ingredients": ingredients, "instructions": instructions, "comment": comment, "grade": grade}

    valid = {}
    for title, rows in recipes.get_classes().items():
        for c in rows:
            valid[str(c["id"])] = title

    if not name:
        return None, filled, "VIRHE: reseptin nimi puuttuu"
    if len(name) > 70:
        return None, filled, "VIRHE: reseptin nimi saa olla enintään 70 merkkiä"
    if valid.get(dish_type) != "Ruokalaji":
        return None, filled, "VIRHE: valitse ruokalaji"
    if any(valid.get(d) != "Ruokavalio" for d in diets):
        abort(400)
    if len(instructions) > 2000:
        return None, filled, "VIRHE: valmistusohje saa olla enintään 2000 merkkiä"
    if not instructions:
        return None, filled, "VIRHE: valmistusohje puuttuu"
    if not ingredients:
        return None, filled, "VIRHE: ainesosat puuttuvat"
    if grade not in ("1", "2", "3", "4", "5"):
        return None, filled, "VIRHE: valitse arvosana"

    class_ids = [int(dish_type)] + sorted({int(d) for d in diets})
    values = (name, ingredients, instructions, comment, int(grade), class_ids)
    return values, filled, None

def age_text(days):
    if days < 1:
        return "alle vuorokausi"
    years = days // 365
    months = (days % 365) // 30
    parts = []
    if years:
        parts.append(f"{years} v")
    if months:
        parts.append(f"{months} kk")
    if not years:
        parts.append(f"{days % 30 if months else days} pv")
    return " ".join(parts)

@app.errorhandler(403)
def forbidden(e):
    return render_template(
        "error.html",
        message="Toiminto estettiin. Jos olet kirjautunut, kirjaudu ulos ja takaisin sisään ja yritä uudelleen."
    ), 403

@app.errorhandler(404)
def not_found(e):
    return render_template("error.html", message="Hakemaasi sivua ei löytynyt."), 404

@app.errorhandler(400)
def bad_request(e):
    return render_template("error.html", message="Pyyntö oli virheellinen."), 400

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
        session["csrf_token"] = secrets.token_hex(16)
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
        flash("VIRHE: käyttäjää ei löytynyt")
        return redirect("/recipes")

    user_recipes = recipes.get_recipes_by_user(user_id)
    total = len(user_recipes)

    all_rated = [r for r in user_recipes if r["rating_count"]]
    all_votes = sum(r["rating_count"] for r in all_rated)
    overall_avg = round(sum(r["avg_rating"] * r["rating_count"] for r in all_rated) / all_votes, 1) if all_votes else None

    stats = []
    for dish_type in recipes.get_values("Ruokalaji"):
        items = [r for r in user_recipes if r["dish_type"] == dish_type]
        count = len(items)
        rated = [r for r in items if r["rating_count"]]          # items, ei user_recipes
        votes = sum(r["rating_count"] for r in rated)            # rated, ei all_rated
        stats.append({
            "dish_type": dish_type,
            "items": items,
            "count": count,
            "percent": round(100 * count / total) if total else 0,
            "average": round(sum(r["grade"] for r in items) / count, 1) if count else None,
            "best": max(items, key=lambda r: r["grade"]) if count else None,
            "votes": votes,
            "community_avg": (round(sum(r["avg_rating"] * r["rating_count"] for r in rated) / votes, 1)
                            if votes else None),
            "community_best": max(rated, key=lambda r: r["avg_rating"]) if rated else None,
        })

    created = datetime.strptime(user["created_at"], "%Y-%m-%d %H:%M:%S").strftime("%d.%m.%Y")

    return render_template("user.html", user=user, total=total, stats=stats,
                        created=created, age=age_text(user["age_days"]),
                        overall_avg=overall_avg, all_votes=all_votes)

@app.route("/recipes")
def recipes_page():
    results = recipes.get_all_recipes()
    by_type = {}
    for dish_type in recipes.get_values("Ruokalaji"):
        by_type[dish_type] = [r for r in results if r["dish_type"] == dish_type]
    return render_template("recipes.html", by_type=by_type)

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
        flash("VIRHE: reseptiä ei löytynyt")
        return redirect("/recipes")
    comments = recipes.get_comments(recipe_id)
    summary = recipes.get_rating_summary(recipe_id)
    my_rating = None
    if "user_id" in session:
        my_rating = recipes.get_user_rating(recipe_id, session["user_id"])
    return render_template("recipe.html", recipe=recipe, comments=comments,
                           summary=summary, my_rating=my_rating)

@app.route("/rate/<int:recipe_id>", methods=["POST"])
def rate_recipe(recipe_id):
    require_login()
    check_csrf()
    recipe = recipes.get_recipe(recipe_id)
    if recipe["user_id"] == session["user_id"]:
        flash("VIRHE: et voi arvostella omaa reseptiäsi")
        return redirect("/recipe/" + str(recipe_id))
    if not recipe:
        flash("VIRHE: reseptiä ei löytynyt")
        return redirect("/recipes")

    grade = request.form.get("grade")
    if grade not in ("1", "2", "3", "4", "5"):
        flash("VIRHE: valitse arvosana")
        return redirect("/recipe/" + str(recipe_id))

    recipes.set_rating(recipe_id, session["user_id"], int(grade))
    flash("Arvosana tallennettu")
    return redirect("/recipe/" + str(recipe_id))

@app.route("/add_recipe")
def add_recipe():
    require_login()
    return render_template("add_recipe.html", filled={}, classes=recipes.get_classes())

@app.route("/send", methods=["POST"])
def send():
    require_login()
    check_csrf()
    values, filled, error = read_recipe_form()
    if error:
        flash(error)
        return render_template("add_recipe.html", filled=filled, classes=recipes.get_classes())
    recipe_id = recipes.add_recipe(session["user_id"], *values)
    flash("Resepti lisätty onnistuneesti!")
    return redirect("/recipe/" + str(recipe_id))

@app.route("/edit_recipe/<int:recipe_id>", methods=["GET", "POST"])
def edit_recipe(recipe_id):
    recipe = get_own_recipe(recipe_id)
    if request.method == "GET":
        rows = recipes.get_recipe_classes(recipe_id)
        dish = [str(r["id"]) for r in rows if r["title"] == "Ruokalaji"]
        filled = {"dish_name": recipe["name"],
                  "dish_type": dish[0] if dish else None,
                  "diet": [str(r["id"]) for r in rows if r["title"] == "Ruokavalio"],
                  "ingredients": recipe["ingredients"], "instructions": recipe["instructions"], "comment": recipe["comment"],
                  "grade": str(recipe["grade"])}
        return render_template("edit_recipe.html", recipe=recipe, filled=filled,
                               classes=recipes.get_classes())

    check_csrf()
    values, filled, error = read_recipe_form()
    if error:
        flash(error)
        return render_template("edit_recipe.html", recipe=recipe, filled=filled, classes=recipes.get_classes())
    recipes.update_recipe(recipe_id, *values)
    flash("Resepti päivitetty onnistuneesti!")
    return redirect("/recipe/" + str(recipe_id))

@app.route("/delete_recipe/<int:recipe_id>", methods=["GET", "POST"])
def delete_recipe(recipe_id):
    recipe = get_own_recipe(recipe_id)
    if request.method == "GET":
        return render_template("delete_recipe.html", recipe=recipe)

    check_csrf()
    recipes.delete_recipe(recipe_id)
    flash("Resepti poistettu onnistuneesti!")
    return redirect("/recipes")

@app.route("/search")
def search():
    name = request.args.get("name", "").strip()
    author = request.args.get("author", "").strip()
    questionnaire = request.args.get("questionnaire", "").strip()
    dish_types = [d for d in request.args.getlist("dish_type") if d in recipes.get_values("Ruokalaji")]
    diets = [d for d in request.args.getlist("diet") if d in recipes.get_values("Ruokavalio")]
    grades = [int(g) for g in request.args.getlist("grade") if g in ("1", "2", "3", "4", "5")]
    user_min = parse_grade(request.args.get("user_min", ""))
    user_max = parse_grade(request.args.get("user_max", ""))

    searched = bool(request.args)
    results = []
    if searched:
        results = recipes.search_recipes(questionnaire, name, author, dish_types, diets,
                                 grades, user_min, user_max)

    return render_template("search.html", results=results, searched=searched,
                           name=name, author=author, questionnaire=questionnaire,
                           dish_types=dish_types, diets=diets, grades=grades,
                           user_min=user_min, user_max=user_max, classes=recipes.get_classes())

@app.route("/add_comment/<int:recipe_id>", methods=["POST"])
def add_comment(recipe_id):
    require_login()
    check_csrf()
    get_existing_recipe(recipe_id)
    content = request.form["content"].strip()
    if not content:
        flash("VIRHE: kommentti ei voi olla tyhjä")
        return redirect("/recipe/" + str(recipe_id))
    if len(content) > 1000:
        flash("VIRHE: kommentti saa olla enintään 1000 merkkiä")
        return redirect("/recipe/" + str(recipe_id))
    recipes.add_comment(recipe_id, session["user_id"], content)
    flash("Kommentti lisätty onnistuneesti!")
    return redirect("/recipe/" + str(recipe_id))

@app.route("/delete_comment/<int:comment_id>", methods=["GET", "POST"])
def delete_comment(comment_id):
    require_login()
    comment = recipes.get_comment(comment_id)
    if not comment:
        flash("VIRHE: kommenttia ei löytynyt")
        return redirect("/recipes")
    if comment["user_id"] != session["user_id"]:
        flash("VIRHE: voit poistaa vain omia kommenttejasi")
        return redirect("/recipe/" + str(comment["recipe_id"]))
    if request.method == "GET":
        return render_template("delete_comment.html", comment=comment)

    check_csrf()
    recipes.delete_comment(comment_id)
    flash("Kommentti poistettu onnistuneesti!")
    return redirect("/recipe/" + str(comment["recipe_id"]))

if __name__ == "__main__":
    app.run(debug=True)