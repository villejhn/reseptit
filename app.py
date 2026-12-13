import math
import secrets
import sqlite3
# import time
from datetime import datetime
from urllib.parse import urlencode

from flask import Flask, redirect, render_template, request, session, abort, flash
# from flask import g

import config
import users
import recipes

app = Flask(__name__)
app.secret_key = config.secret_key

PAGE_SIZE = 20
USERNAME_MIN = 3
USERNAME_MAX = 20
PASSWORD_MIN = 4
PASSWORD_MAX = 100
SEARCH_TEXT_MAX = 100

# Sivujen latausajan mittaus suuren tietomäärän testausta varten.
# Ota käyttöön poistamalla kommentit sekä tästä että import-riveiltä.
#
# @app.before_request
# def before_request():
#     g.start_time = time.time()
#
# @app.after_request
# def after_request(response):
#     elapsed_time = round(time.time() - g.start_time, 2)
#     print("elapsed time:", elapsed_time, "s")
#     return response

def require_login():
    if "user_id" not in session:
        flash("VIRHE: kirjaudu ensin sisään")
        abort(redirect("/"))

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

def get_class_titles():
    """Palauttaa sanakirjan, jossa luokitteluvaihtoehdon id:n (merkkijonona)
    arvona on luokittelun nimi, esimerkiksi {"1": "Ruokalaji"}."""
    titles = {}
    for title, rows in recipes.get_classes().items():
        for row in rows:
            titles[str(row["id"])] = title
    return titles

def line_count(text):
    return text.count("\n") + 1 if text else 0

def read_recipe_form():
    name = request.form["dish_name"].strip()
    ingredients = request.form["ingredients"].strip()
    instructions = request.form["instructions"].strip()
    comment = request.form["comment"].strip()
    grade = request.form.get("grade")
    dish_type = request.form.get("dish_type")
    diets = request.form.getlist("diet")

    filled = {"dish_name": name, "dish_type": dish_type, "diet": diets,
              "ingredients": ingredients, "instructions": instructions,
              "comment": comment, "grade": grade}

    valid = get_class_titles()
    if any(valid.get(d) != "Ruokavalio" for d in diets):
        abort(400)

    errors = []
    if not name:
        errors.append("VIRHE: reseptin nimi puuttuu")
    if valid.get(dish_type) != "Ruokalaji":
        errors.append("VIRHE: valitse ruokalaji")
    if not ingredients:
        errors.append("VIRHE: ainesosat puuttuvat")
    if not instructions:
        errors.append("VIRHE: valmistusohje puuttuu")
    if grade not in ("1", "2", "3", "4", "5"):
        errors.append("VIRHE: valitse arvosana")

    for value, max_length, message in (
            (name, 70, "VIRHE: reseptin nimi saa olla enintään 70 merkkiä"),
            (ingredients, 2000, "VIRHE: ainesosat saavat olla enintään 2000 merkkiä"),
            (instructions, 2000, "VIRHE: valmistusohje saa olla enintään 2000 merkkiä"),
            (comment, 2000, "VIRHE: kommentti saa olla enintään 2000 merkkiä")):
        if len(value) > max_length:
            errors.append(message)

    for value, max_lines, message in (
            (ingredients, 50, "VIRHE: ainesosissa saa olla enintään 50 riviä"),
            (instructions, 100, "VIRHE: valmistusohjeessa saa olla enintään 100 riviä"),
            (comment, 20, "VIRHE: kommentissa saa olla enintään 20 riviä")):
        if line_count(value) > max_lines:
            errors.append(message)

    if errors:
        return None, filled, errors

    class_ids = [int(dish_type)] + sorted({int(d) for d in diets})
    return (name, ingredients, instructions, comment, int(grade), class_ids), filled, []

def weighted_average(rated_recipes):
    votes = sum(r["rating_count"] for r in rated_recipes)
    if not votes:
        return None
    total = sum(r["avg_rating"] * r["rating_count"] for r in rated_recipes)
    return round(total / votes, 1)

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
def forbidden(_error):
    message = ("Toiminto estettiin. Jos olet kirjautunut, "
               "kirjaudu ulos ja takaisin sisään ja yritä uudelleen.")
    return render_template("error.html", message=message), 403

@app.errorhandler(404)
def not_found(_error):
    return render_template("error.html", message="Hakemaasi sivua ei löytynyt."), 404

@app.errorhandler(400)
def bad_request(_error):
    return render_template("error.html", message="Pyyntö oli virheellinen."), 400

@app.route("/")
def index():
    return render_front_page()

def render_front_page(filled_username=""):
    statistics = {"recipes": recipes.recipe_count(),
                  "users": users.user_count(),
                  "comments": recipes.comment_count(),
                  "ratings": recipes.rating_count()}
    return render_template("index.html", statistics=statistics,
                           best_recipes=recipes.get_all_recipes(1, 5),
                           newest_recipes=recipes.get_newest_recipes(5),
                           filled_username=filled_username)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return redirect("/")

    username = request.form["username"].strip()
    password = request.form["password"]
    user_id = None
    if len(username) <= USERNAME_MAX and len(password) <= PASSWORD_MAX:
        user_id = users.check_login(username, password)
    if user_id is None:
        flash("VIRHE: virheellinen tunnus tai salasana")
        return render_front_page(filled_username=username)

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

    username = request.form["username"].strip()
    password1 = request.form["password1"]
    password2 = request.form["password2"]
    filled = {"username": username}

    errors = []
    if not USERNAME_MIN <= len(username) <= USERNAME_MAX:
        errors.append(f"VIRHE: tunnuksen on oltava {USERNAME_MIN}–{USERNAME_MAX} merkkiä pitkä")
    if not PASSWORD_MIN <= len(password1) <= PASSWORD_MAX:
        errors.append(f"VIRHE: salasanan on oltava {PASSWORD_MIN}–{PASSWORD_MAX} merkkiä pitkä")
    if password1 != password2:
        errors.append("VIRHE: salasanat eivät täsmää")
    if errors:
        for error in errors:
            flash(error)
        return render_template("register.html", filled=filled)
    try:
        users.create_user(username, password1)
    except sqlite3.IntegrityError:
        flash("VIRHE: valitsemasi käyttäjätunnus on jo käytössä")
        return render_template("register.html", filled=filled)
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
    overall_avg = weighted_average(all_rated)

    stats = []
    for dish_type in recipes.get_values("Ruokalaji"):
        items = [r for r in user_recipes if r["dish_type"] == dish_type]
        count = len(items)
        rated = [r for r in items if r["rating_count"]]
        votes = sum(r["rating_count"] for r in rated)
        stats.append({
            "dish_type": dish_type,
            "items": items,
            "count": count,
            "percent": round(100 * count / total) if total else 0,
            "average": round(sum(r["grade"] for r in items) / count, 1) if count else None,
            "best": max(items, key=lambda r: r["grade"]) if count else None,
            "votes": votes,
            "community_avg": weighted_average(rated),
            "community_best": max(rated, key=lambda r: r["avg_rating"]) if rated else None,
        })

    created = datetime.strptime(user["created_at"], "%Y-%m-%d %H:%M:%S").strftime("%d.%m.%Y")

    return render_template("user.html", user=user, total=total, stats=stats,
                           created=created, age=age_text(user["age_days"]),
                           overall_avg=overall_avg, all_votes=all_votes)

def get_page_count(item_count):
    return max(math.ceil(item_count / PAGE_SIZE), 1)

@app.route("/recipes")
@app.route("/recipes/<int:page>")
def recipes_page(page=1):
    page_count = get_page_count(recipes.recipe_count())
    if page < 1:
        return redirect("/recipes/1")
    if page > page_count:
        return redirect("/recipes/" + str(page_count))

    results = recipes.get_all_recipes(page, PAGE_SIZE)
    return render_template("recipes.html", recipes=results, page=page,
                           page_count=page_count, first_rank=PAGE_SIZE * (page - 1) + 1,
                           page_url="/recipes/")

def dish_type_page(dish_type, title, url, page):
    page_count = get_page_count(recipes.recipe_count_by_type(dish_type))
    if page < 1:
        return redirect(url + "/1")
    if page > page_count:
        return redirect(url + "/" + str(page_count))

    results = recipes.get_recipes_by_type(dish_type, page, PAGE_SIZE)
    return render_template("dish_type.html", recipes=results, title=title,
                           page=page, page_count=page_count, page_url=url + "/")

@app.route("/starters")
@app.route("/starters/<int:page>")
def starters(page=1):
    return dish_type_page("Alkuruoka", "Alkuruoat", "/starters", page)

@app.route("/mains")
@app.route("/mains/<int:page>")
def mains(page=1):
    return dish_type_page("Pääruoka", "Pääruoat", "/mains", page)

@app.route("/desserts")
@app.route("/desserts/<int:page>")
def desserts(page=1):
    return dish_type_page("Jälkiruoka", "Jälkiruoat", "/desserts", page)

@app.route("/recipe/<int:recipe_id>")
def show_recipe(recipe_id):
    recipe = get_existing_recipe(recipe_id)
    return render_recipe_page(recipe)

def render_recipe_page(recipe, filled_comment="", filled_grade=""):
    recipe_id = recipe["id"]
    comments = recipes.get_comments(recipe_id)
    my_rating = None
    if "user_id" in session:
        my_rating = recipes.get_user_rating(recipe_id, session["user_id"])
    selected_grade = parse_grade(filled_grade) or my_rating
    return render_template("recipe.html", recipe=recipe, comments=comments,
                           my_rating=my_rating,
                           selected_grade=selected_grade,
                           filled_comment=filled_comment)

@app.route("/add_recipe", methods=["GET", "POST"])
def add_recipe():
    require_login()
    if request.method == "GET":
        return render_template("add_recipe.html", filled={}, classes=recipes.get_classes())

    check_csrf()
    values, filled, errors = read_recipe_form()
    if errors:
        for error in errors:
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
                  "ingredients": recipe["ingredients"],
                  "instructions": recipe["instructions"],
                  "comment": recipe["comment"],
                  "grade": str(recipe["grade"])}
        return render_template("edit_recipe.html", recipe=recipe, filled=filled,
                               classes=recipes.get_classes())

    check_csrf()
    values, filled, errors = read_recipe_form()
    if errors:
        for error in errors:
            flash(error)
        return render_template("edit_recipe.html", recipe=recipe, filled=filled,
                               classes=recipes.get_classes())
    recipes.update_recipe(recipe_id, *values)
    flash("Resepti päivitetty onnistuneesti!")
    return redirect("/recipe/" + str(recipe_id))

def get_return_url(default):
    """Palauttaa lomakkeen tai osoitteen next-parametrin, jos se on
    sovelluksen oma osoite. Muuten palautetaan oletusosoite."""
    url = request.values.get("next", "")
    if url.startswith("/") and not url.startswith("//") and "\\" not in url:
        return url
    return default

@app.route("/delete_recipe/<int:recipe_id>", methods=["GET", "POST"])
def delete_recipe(recipe_id):
    recipe = get_own_recipe(recipe_id)
    recipe_url = "/recipe/" + str(recipe_id)
    return_url = get_return_url(recipe_url)
    if request.method == "GET":
        return render_template("delete_recipe.html", recipe=recipe, return_url=return_url)

    check_csrf()
    recipes.delete_recipe(recipe_id)
    flash("Resepti poistettu onnistuneesti!")
    if return_url == recipe_url:
        return redirect("/recipes")
    return redirect(return_url)

def read_search_criteria():
    valid_dish_types = recipes.get_values("Ruokalaji")
    valid_diets = recipes.get_values("Ruokavalio")
    args = request.args
    return {
        "name": args.get("name", "").strip(),
        "author": args.get("author", "").strip(),
        "keyword": args.get("keyword", "").strip(),
        "dish_types": [d for d in args.getlist("dish_type") if d in valid_dish_types],
        "diets": [d for d in args.getlist("diet") if d in valid_diets],
        "grades": [int(g) for g in args.getlist("grade") if g in ("1", "2", "3", "4", "5")],
        "user_min": parse_grade(args.get("user_min", "")),
        "user_max": parse_grade(args.get("user_max", "")),
    }

@app.route("/search")
def search():
    criteria = read_search_criteria()
    searched = bool(request.args)
    results = []

    text_fields = (("name", "reseptin nimi"), ("author", "reseptin tekijä"),
                   ("keyword", "reseptissä esiintyvä sana"))
    for key, label in text_fields:
        if len(criteria[key]) > SEARCH_TEXT_MAX:
            flash(f"VIRHE: hakuehto {label} saa olla enintään {SEARCH_TEXT_MAX} merkkiä")
            searched = False

    page = request.args.get("page", 1, type=int)
    page_count = 1
    query = urlencode([(key, value) for key, value in request.args.items(multi=True)
                       if key != "page"])
    page_url = "/search?" + query + "&page="

    if searched:
        page_count = get_page_count(recipes.search_count(criteria))
        if page < 1:
            return redirect(page_url + "1")
        if page > page_count:
            return redirect(page_url + str(page_count))
        results = recipes.search_recipes(criteria, page, PAGE_SIZE)

    return render_template("search.html", results=results, searched=searched,
                           page=page, page_count=page_count, page_url=page_url,
                           classes=recipes.get_classes(), **criteria)

@app.route("/review/<int:recipe_id>", methods=["POST"])
def review_recipe(recipe_id):
    require_login()
    check_csrf()
    recipe = get_existing_recipe(recipe_id)
    grade = request.form.get("grade", "")
    content = request.form.get("content", "").strip()

    # Arvosana ja kommentti käsitellään toisistaan riippumatta, jotta
    # kelvollinen arvosana tallentuu, vaikka kommentissa olisi virhe.
    errors = []
    if grade and recipe["user_id"] == session["user_id"]:
        errors.append("VIRHE: et voi arvostella omaa reseptiäsi")
    elif grade and grade not in ("1", "2", "3", "4", "5"):
        errors.append("VIRHE: virheellinen arvosana")
    elif grade and int(grade) != recipes.get_user_rating(recipe_id, session["user_id"]):
        recipes.set_rating(recipe_id, session["user_id"], int(grade))
        flash("Arvosana tallennettu")

    if not grade and not content:
        if recipe["user_id"] == session["user_id"]:
            errors.append("VIRHE: kommentti ei voi olla tyhjä")
        else:
            errors.append("VIRHE: anna arvosana tai kirjoita kommentti")
    if len(content) > 1000:
        errors.append("VIRHE: kommentti saa olla enintään 1000 merkkiä")
    if line_count(content) > 20:
        errors.append("VIRHE: kommentissa saa olla enintään 20 riviä")
    if errors:
        for error in errors:
            flash(error)
        # Resepti haetaan uudelleen, jotta juuri tallennettu arvosana
        # näkyy reseptin keskiarvoissa.
        return render_recipe_page(recipes.get_recipe(recipe_id),
                                  filled_comment=content, filled_grade=grade)

    if content:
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
