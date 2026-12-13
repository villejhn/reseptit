# Pylint-raportti

Pylint antaa seuraavan raportin sovelluksesta:

```
************* Module app
app.py:1:0: C0114: Missing module docstring (missing-module-docstring)
app.py:33:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:38:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:43:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:46:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:53:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:61:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:61:0: R0911: Too many return statements (8/6) (too-many-return-statements)
app.py:101:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:108:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:123:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:129:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:133:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:137:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:141:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:157:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:162:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:189:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:226:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:231:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:243:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:256:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:261:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:266:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:270:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:284:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:302:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:307:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:319:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:345:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:355:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:371:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:394:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:410:0: C0116: Missing function or method docstring (missing-function-docstring)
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
recipes.py:62:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:67:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:72:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:75:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:75:0: R0913: Too many arguments (7/5) (too-many-arguments)
recipes.py:75:0: R0917: Too many positional arguments (7/5) (too-many-positional-arguments)
recipes.py:89:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:128:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:133:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:138:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:144:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:149:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:157:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:164:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:169:0: C0116: Missing function or method docstring (missing-function-docstring)
recipes.py:173:0: C0116: Missing function or method docstring (missing-function-docstring)
************* Module seed
seed.py:1:0: C0114: Missing module docstring (missing-module-docstring)
************* Module users
users.py:1:0: C0114: Missing module docstring (missing-module-docstring)
users.py:4:0: C0116: Missing function or method docstring (missing-function-docstring)
users.py:10:0: C0116: Missing function or method docstring (missing-function-docstring)

----------------------------------------------------------------------
Your code has been rated at 8.48/10 -- below fail-under threshold (10)
```

Käydään seuraavaksi läpi tarkemmin raportin sisältö ja perustellaan, miksi kyseisiä asioita ei ole korjattu sovelluksessa.

## Docstring-ilmoitukset

Suurin osa raportin ilmoituksista on seuraavan tyyppisiä:

```
app.py:1:0: C0114: Missing module docstring (missing-module-docstring)
app.py:33:0: C0116: Missing function or method docstring (missing-function-docstring)
```

Nämä ilmoitukset tarkoittavat, että moduuleissa ja funktioissa ei ole docstring-kommentteja. Sovelluksen kehityksessä on tehty tietoinen päätös olla käyttämättä docstring-kommentteja. Moduulien ja funktioiden nimet on pyritty valitsemaan niin, että ne kertovat itsessään, mitä moduuli tai funktio tekee (esimerkiksi `get_recipe`, `delete_comment` ja `check_csrf`).

## Liian monta return-komentoa

Raportissa on seuraava ilmoitus:

```
app.py:61:0: R0911: Too many return statements (8/6) (too-many-return-statements)
```

Ilmoitus koskee funktiota `read_recipe_form`, joka lukee ja tarkastaa reseptilomakkeen tiedot. Funktio tarkastaa kentät yksi kerrallaan ja palauttaa virheviestin heti, kun se löytää ensimmäisen virheellisen kentän. Tämän vuoksi funktiossa on monta `return`-komentoa. Tarkastukset voisi koota esimerkiksi listaan, mutta nykyinen tapa on selkeä: jokainen tarkastus ja sitä vastaava virheviesti näkyvät suoraan peräkkäin, ja funktion lukija näkee helposti, missä järjestyksessä kentät tarkastetaan.

## Liian monta parametria

Raportissa on seuraavat ilmoitukset:

```
recipes.py:40:0: R0913: Too many arguments (7/5) (too-many-arguments)
recipes.py:40:0: R0917: Too many positional arguments (7/5) (too-many-positional-arguments)
recipes.py:75:0: R0913: Too many arguments (7/5) (too-many-arguments)
recipes.py:75:0: R0917: Too many positional arguments (7/5) (too-many-positional-arguments)
```

Ilmoitukset koskevat funktioita `add_recipe` ja `update_recipe`, jotka saavat parametreina reseptin kaikki kentät (nimi, ainekset, valmistusohje, kommentti, arvosana ja luokittelut) sekä käyttäjän tai reseptin tunnuksen. Parametrit vastaavat siis suoraan tietokannan sarakkeita ja lomakkeen kenttiä, ja jokaista niistä tarvitaan SQL-komennossa. Parametrit voisi koota esimerkiksi sanakirjaan, mutta silloin funktion kutsusta ei näkisi yhtä selvästi, mitä tietoja funktio tallentaa. Tämän vuoksi parametrit on jätetty ennalleen.

Hakufunktiossa `search_recipes` oli aiemmin sama ongelma, koska se sai jokaisen hakuehdon omana parametrinaan. Hakuehdot koottiin sivutuksen toteuttamisen yhteydessä sanakirjaan, koska samoja hakuehtoja tarvitaan sekä hakutulosten että niiden määrän hakemisessa.

## Vakion nimi

Raportissa on seuraava ilmoitus:

```
config.py:1:0: C0103: Constant name "secret_key" doesn't conform to UPPER_CASE naming style (invalid-name)
```

Tämä ilmoitus tarkoittaa, että Pylint tulkitsee muuttujan `secret_key` vakioksi, jonka nimen tulisi olla kirjoitettu suurilla kirjaimilla. Tässä tapauksessa nimi `secret_key` on kuitenkin kurssimateriaalin mukainen, ja pienillä kirjaimilla kirjoitettu nimi on yhtenäinen sovelluksen muun nimeämisen kanssa.
