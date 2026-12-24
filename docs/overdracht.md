# Overdracht G3D

## Werken aan de site
- Lokaal bouwen: `npm run build`, bekijken: `node bedien.mjs` op http://localhost:4173
- Teksten en pagina's: `site/paginas.mjs`. Vormgeving: `src/stijl.css`. Gedrag: `src/main.js`, `src/rit.js`, `src/maquette.js`
- Online zetten: push naar de tak `preview`. De tak `main` wordt niet gepubliceerd (`vercel.json`). Gronn.studio staat hier los van.
- De preview is afgeschermd: alleen zichtbaar voor wie is ingelogd bij Vercel. Zoekmachines worden geweerd.

## Beelden renderen
- Alles: `sh blender/alles.sh`. Stoppen mag; opnieuw starten gaat verder waar het bleef.
- De waterplanten (lisdodde, kattenstaart, gele lis, waterlelie) staan in `blender/oever.py`; los bekijken met `blender -b --factory-startup -P blender/oever.py`. De rit met deze planten komt in `renders/rit-oever`. De stand `lap` van `wereld.py` rendert in bestaande beelden alleen de uitsnede waar die planten staan en legt die met een zachte naad terug.
- Naar de site: `node gereedschap-rit.mjs rit-oever`, dan `npm run build`. Het script neemt alleen de fijnste stap die helemaal klaar is (61, 121 of 241 beelden).
- De libel op de homepage: gedrag en route in `src/libel.js` (`GROOT` voor de maat in de tuin, `maat` voor de maat op het papier, `ROUTE`, `ZIT`, `DODDE`), vleugeltekening met `node gereedschap-libel.mjs`. Uitzetten: haal de import van `./libel.js` weg uit `src/main.js`. Verandert het camerapad in Blender, pas dan ook `src/baan.js` aan.

## Getest op 24 december 2026 (lokaal, ingebouwde browser)
- Alle routes, directe adressen, terug en vooruit met behoud van plek, taalwissel, zoeken, sneltoetsen, 404
- Geen horizontale overloop op 390, 768 en 1024 px; hoofdpagina's bekeken op 1440 en 390 px
- Licht, donker, Blueprint, tekst op 150%, minder beweging, leesbaar zonder JavaScript
- Formulier maakt het juiste WhatsApp-bericht; geluid start pas na een klik
- Acht groei- en seizoensbeelden in volle kwaliteit bekeken en geplaatst; alle beeldverwijzingen nagelopen
- Startpagina lokaal op 768 px: grootste beeld na 0,7 s, geen verschuiving van de opmaak

## Nog niet getest
- Echte telefoon of tablet, Safari en Firefox, schermlezer
- Beeldsnelheid, reactietijd en geheugen met de volledige rit
- Laadtijd via internet
- Slepen van de maquette met de hand, versturen via e-mail

## Voor livegang nog nodig van Nick
- Akkoord op teksten en beeld
- Keuze over gegevens die op de huidige site tegenstrijdig zijn: reactietijd, aantal onderhoudsbezoeken en de prijs van de opname
