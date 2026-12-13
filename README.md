# Reseptit

Reseptit on sovellus, jossa käyttäjät jakavat ruokareseptejä, arvostelevat niitä ja keskustelevat niistä.

## Sovelluksen toiminnot

* Käyttäjä pystyy luomaan tunnuksen ja kirjautumaan sisään sovellukseen.
* Käyttäjä pystyy lisäämään reseptejä sekä muokkaamaan ja poistamaan omia reseptejään.
* Reseptissä lukee nimi, tarvittavat ainekset ja valmistusohje. Lisäksi tekijä antaa reseptille oman arvosanan (1–5) ja voi kirjoittaa siihen kommentin.
* Etusivulla näkyvät sovelluksen tilastot (reseptien, käyttäjien, kommenttien ja arvostelujen määrä) sekä viisi parhaiten arvioitua ja viisi uusinta reseptiä.
* Käyttäjä näkee sovellukseen lisätyt reseptit. Ne näytetään ruokalajeittain parhausjärjestyksessä, ja jokaiselle ruokalajille on myös oma sivunsa.
* Käyttäjä pystyy etsimään reseptejä seuraavilla ehdoilla:
  * nimi
  * tekijä
  * ruokalaji
  * ruokavalio
  * arvosana
  * hakusana, jota etsitään reseptin nimestä, aineksista ja valmistusohjeesta
* Käyttäjäsivulla näkyy:
  * liittymispäivä
  * lisättyjen reseptien määrä ja lista
  * ruokalajikohtaiset tilastot: osuus resepteistä, keskiarvot ja parhaat reseptit
* Käyttäjä pystyy valitsemaan reseptille luokittelut. Luokittelujen vaihtoehdot on tallennettu tietokantaan.
  * Ruokalaji: alkuruoka, pääruoka tai jälkiruoka. Valitaan tasan yksi.
  * Ruokavalio: gluteeniton, laktoositon tai vegaaninen. Voi valita useita.
* Käyttäjä pystyy kommentoimaan reseptejä ja poistamaan omia kommenttejaan.
* Käyttäjä pystyy antamaan arvosanan (1–5) muiden käyttäjien resepteille. Reseptistä näytetään kommentit, käyttäjien arvosanojen keskiarvo sekä kokonaisarvosana, jossa tekijän oma arvosana lasketaan yhtenä äänenä.

## Sovelluksen asennus

Sovellus on tehty Python 3.12:lla.

1. Lataa repositorio ja siirry sen kansioon:

   ```
   git clone https://github.com/villejhn/reseptit.git
   cd reseptit
   ```

2. Luo virtuaaliympäristö ja ota se käyttöön:

   ```
   python -m venv venv
   ```

   Windows (PowerShell):

   ```
   venv\Scripts\Activate.ps1
   ```

   Linux ja macOS:

   ```
   source venv/bin/activate
   ```

3. Asenna `flask`-kirjasto:

   ```
   pip install flask
   ```

4. Luo tietokannan taulut ja lisää luokittelujen vaihtoehdot:

   ```
   sqlite3 database.db < schema.sql
   ```

   PowerShell ei tue `<`-merkkiä, joten anna siellä komento muodossa `sqlite3 database.db ".read schema.sql"`.

   Jos `sqlite3`-ohjelmaa ei ole asennettu, saman voi tehdä Pythonilla:

   ```
   python -c "import sqlite3; sqlite3.connect('database.db').executescript(open('schema.sql', encoding='utf-8').read())"
   ```

5. Käynnistä sovellus:

   ```
   flask run
   ```

   Avaa sitten selaimessa osoite, jonka komento tulostaa (yleensä http://127.0.0.1:5000).

## Sovelluksen testaus

1. Luo etusivulla kaksi käyttäjätunnusta ja kirjaudu sisään ensimmäisellä.
2. Lisää muutama resepti eri ruokalajeista ja ruokavalioista. Kokeile reseptin muokkausta ja poistoa.
3. Kokeile hakua eri hakuehdoilla.
4. Kirjaudu ulos ja kirjaudu sisään toisella tunnuksella. Kommentoi ja arvostele ensimmäisen käyttäjän reseptejä. Oman reseptin arvostelu ei ole mahdollista.
5. Tarkastele käyttäjäsivuja, joille pääsee reseptin tekijän nimestä tai linkistä "Oma sivu".

## Suuren tietomäärän testaus

Sovellusta testattiin suurella tietomäärällä skriptin [seed.py](seed.py) avulla. Skripti luo tietokantaan:

* 1 000 käyttäjää (`user1`–`user1000`, kaikkien salasana on `salasana`)
* 100 000 reseptiä, joista jokaisella on yksi ruokalaji ja 0–3 ruokavaliota (noin 250 000 luokittelua)
* 1 000 000 kommenttia
* noin 1 000 000 arvosanaa

Testitietokannan voi luoda seuraavasti. **Huom!** Skripti poistaa ensin kaikki tietokannassa olevat tiedot.

```
sqlite3 database.db < schema.sql
python seed.py
```

Testit tehtiin Windows 11 -koneella Python 3.12:lla. Tietokannan koko oli noin 95 Mt. Sivujen latausaika mitattiin Flaskin `before_request`- ja `after_request`-funktioilla, ja jokainen sivu ladattiin kolme kertaa. Mittauskoodi on jätetty kommentoituna tiedostoon `app.py`.

### Sivutus

Ennen sivutusta reseptilistaus `/recipes` näytti kaikki 100 000 reseptiä yhdellä sivulla. Sivun lataus kesti noin 4,5 sekuntia ja HTML-sivun koko oli noin 18 Mt. Ruokalajisivu `/starters` (noin 33 000 reseptiä) latautui noin 1,6 sekunnissa ja oli kooltaan noin 12 Mt.

Sivutuksen jälkeen jokaisella sivulla näytetään 20 reseptiä, ja sivun koko on muutamia kilotavuja. Sivutus on käytössä reseptilistauksessa, ruokalajisivuilla ja hakutuloksissa.

### Indeksit

Sivutuksen jälkeen reseptilistaus oli edelleen hidas, koska reseptit järjestetään kokonaisarvosanan mukaan. Tätä varten tietokannan täytyy laskea jokaisen reseptin arvosanojen määrä ja summa, eli käydä läpi miljoona arvosanaa. Tämän vuoksi tietokantaan lisättiin seuraavat indeksit:

```sql
CREATE INDEX idx_ratings_recipe ON ratings (recipe_id, grade);
CREATE INDEX idx_comments_recipe ON comments (recipe_id);
CREATE INDEX idx_recipe_user ON recipe (user_id);
CREATE INDEX idx_recipe_name ON recipe (name);
CREATE INDEX idx_recipe_classes_class ON recipe_classes (class_id);
```

Indeksissä `idx_ratings_recipe` on mukana myös sarake `grade`. Näin arvosanojen määrä, summa ja keskiarvo voidaan laskea pelkän indeksin avulla hakematta jokaista riviä erikseen taulusta. Pelkkä indeksi `ratings (recipe_id)` ei nopeuttanut reseptilistausta lainkaan.

Latausajat (sekunteina, kolmen latauksen tulokset):

| Sivu | Ilman indeksejä | Indeksien kanssa |
|---|---|---|
| `/recipes` (sivu 1) | 3,08 / 3,15 / 3,07 | 0,18 / 0,17 / 0,18 |
| `/recipes/2500` (viimeinen sivu) | 3,78 / 3,83 / 3,77 | 0,59 / 0,54 / 0,54 |
| `/starters` (sivu 1) | 0,05 / 0,05 / 0,05 | 0,00 / 0,00 / 0,00 |
| `/starters/1000` | 0,84 / 0,81 / 0,83 | 0,03 / 0,03 / 0,03 |
| `/search?name=recipe12` | 0,06 / 0,06 / 0,05 | 0,03 / 0,03 / 0,03 |
| `/recipe/500` (reseptisivu) | 0,05 / 0,05 / 0,05 | 0,01 / 0,00 / 0,00 |
| `/user/1` (käyttäjäsivu) | 0,02 / 0,02 / 0,01 | 0,01 / 0,00 / 0,00 |

Indeksit nopeuttivat kaikkia testattuja sivuja. Suurin muutos oli reseptilistauksessa, joka nopeutui noin 3 sekunnista alle 0,2 sekuntiin. Reseptilistauksen viimeiset sivut ovat edelleen hieman hitaampia, koska tietokannan täytyy käydä läpi kaikki aiemmat sivut ennen haluttua sivua (`OFFSET`).

Testauksen aikana huomattiin myös, että indeksien lisäämisen jälkeen ruokalajisivujen reseptien määrän laskeva kysely hidastui, koska SQLite valitsi sille aiempaa huonomman suoritustavan. Kysely muutettiin laskemaan reseptit suoraan luokittelujen liitostaulusta `recipe_classes`, jolloin se nopeutui.
