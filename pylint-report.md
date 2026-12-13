# Pylint-raportti

Pylint antaa seuraavan raportin sovelluksesta:

```
************* Module app
app.py:1:0: C0114: Missing module docstring (missing-module-docstring)
app.py:14:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:19:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:24:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:27:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:34:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:42:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:42:0: R0911: Too many return statements (8/6) (too-many-return-statements)
app.py:81:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:88:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:103:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:109:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:113:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:117:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:121:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:134:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:139:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:166:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:204:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:211:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:216:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:220:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:224:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:228:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:242:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:260:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:265:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:277:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:303:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:314:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:338:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:354:0: C0116: Missing function or method docstring (missing-function-docstring)
************* Module config
config.py:1:0: C0114: Missing module docstring (missing-module-docstring)
config.py:1:0: C0103: Constant name "secret_key" doesn't conform to UPPER_CASE naming style (invalid-name)
************* Module db
db.py:1:0: C0114: Missing module docstring (missing-module-docstring)
db.py:4:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:11:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:20:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:23:0: C0116: Missing function or method docstring (missing-function-docstring)
************* Module recipes
recipes.py:1:0: C0114: Missing module docstring (missing-module-docstring)
recipes.py:31:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:35:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:40:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:40:0: R0913: Too many arguments (7/5) (too-many-arguments)
recipes.py:40:0: R0917: Too many positional arguments (7/5) (too-many-positional-arguments)
recipes.py:50:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:54:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:57:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:61:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:64:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:64:0: R0913: Too many arguments (7/5) (too-many-arguments)
recipes.py:64:0: R0917: Too many positional arguments (7/5) (too-many-positional-arguments)
recipes.py:78:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:81:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:81:0: R0913: Too many arguments (8/5) (too-many-arguments)
recipes.py:81:0: R0917: Too many positional arguments (8/5) (too-many-positional-arguments)
recipes.py:118:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:124:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:129:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:137:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:144:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:149:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:153:0: C0116: Missing function or method docstring (missing-function-docstring)
************* Module users
users.py:1:0: C0114: Missing module docstring (missing-module-docstring)
users.py:4:0: C0116: Missing function or method docstring (missing-function-docstring)
users.py:10:0: C0116: Missing function or method docstring (missing-function-docstring)

-----------------------------------------------------------------------------------------------------
Your code has been rated at 8.35/10 (previous run: 8.35/10, +0.00) -- below fail-under threshold (10)
```

Käydään seuraavaksi läpi tarkemmin raportin sisältö ja perustellaan, miksi kyseisiä asioita ei ole korjattu sovelluksessa.

## Docstring-ilmoitukset

Suurin osa raportin ilmoituksista on seuraavan tyyppisiä:

```
app.py:1:0: C0114: Missing module docstring (missing-module-docstring)
app.py:14:0: C0116: Missing function or method docstring (missing-function-docstring)
```

Nämä ilmoitukset tarkoittavat, että moduuleissa ja funktioissa ei ole docstring-kommentteja. Sovelluksen kehityksessä on tehty tietoinen päätös olla käyttämättä docstring-kommentteja. Moduulien ja funktioiden nimet on pyritty valitsemaan niin, että ne kertovat itsessään, mitä moduuli tai funktio tekee (esimerkiksi `get_recipe`, `delete_comment` ja `check_csrf`).

## Liian monta return-komentoa

Raportissa on seuraava ilmoitus:

```
app.py:42:0: R0911: Too many return statements (8/6) (too-many-return-statements)
```

Ilmoitus koskee funktiota `read_recipe_form`, joka lukee ja tarkastaa reseptilomakkeen tiedot. Funktio tarkastaa kentät yksi kerrallaan ja palauttaa virheviestin heti, kun se löytää ensimmäisen virheellisen kentän. Tämän vuoksi funktiossa on monta `return`-komentoa. Tarkastukset voisi koota esimerkiksi listaan, mutta nykyinen tapa on selkeä: jokainen tarkastus ja sitä vastaava virheviesti näkyvät suoraan peräkkäin, ja funktion lukija näkee helposti, missä järjestyksessä kentät tarkastetaan.

## Liian monta parametria

Raportissa on seuraavat ilmoitukset:

```
recipes.py:40:0: R0913: Too many arguments (7/5) (too-many-arguments)
recipes.py:40:0: R0917: Too many positional arguments (7/5) (too-many-positional-arguments)
recipes.py:64:0: R0913: Too many arguments (7/5) (too-many-arguments)
recipes.py:64:0: R0917: Too many positional arguments (7/5) (too-many-positional-arguments)
recipes.py:81:0: R0913: Too many arguments (8/5) (too-many-arguments)
recipes.py:81:0: R0917: Too many positional arguments (8/5) (too-many-positional-arguments)
```

Ilmoitukset koskevat funktioita `add_recipe`, `update_recipe` ja `search_recipes`. Kaksi ensimmäistä funktiota saavat parametreina reseptin kaikki kentät (nimi, ainekset, valmistusohje, kommentti, arvosana ja luokittelut), ja `search_recipes` saa parametreina kaikki hakulomakkeen hakuehdot. Parametrit vastaavat siis suoraan tietokannan sarakkeita ja lomakkeen kenttiä, ja jokaista niistä tarvitaan SQL-komennossa. Parametrit voisi koota esimerkiksi sanakirjaan, mutta silloin funktion kutsusta ei näkisi yhtä selvästi, mitä tietoja funktio käyttää. Tämän vuoksi parametrit on jätetty ennalleen.

## Vakion nimi

Raportissa on seuraava ilmoitus:

```
config.py:1:0: C0103: Constant name "secret_key" doesn't conform to UPPER_CASE naming style (invalid-name)
```

Tämä ilmoitus tarkoittaa, että Pylint tulkitsee muuttujan `secret_key` vakioksi, jonka nimen tulisi olla kirjoitettu suurilla kirjaimilla. Tässä tapauksessa nimi `secret_key` on kuitenkin kurssimateriaalin mukainen, ja pienillä kirjaimilla kirjoitettu nimi on yhtenäinen sovelluksen muun nimeämisen kanssa.
