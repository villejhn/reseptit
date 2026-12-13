# Reseptit

Reseptit on sovellus, jossa käyttäjät jakavat ruokareseptejä, arvostelevat niitä ja keskustelevat niistä.

## Sovelluksen toiminnot

* Käyttäjä pystyy luomaan tunnuksen ja kirjautumaan sisään sovellukseen.
* Käyttäjä pystyy lisäämään reseptejä sekä muokkaamaan ja poistamaan omia reseptejään.
* Reseptissä lukee nimi, tarvittavat ainekset ja valmistusohje. Lisäksi tekijä antaa reseptille oman arvosanan (1–5) ja voi kirjoittaa siihen kommentin.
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
