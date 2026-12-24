Masterprompt: GRØNN Studio, een ruimtelijke website op awardniveau

Opdracht
Ontwerp en bouw de website van GRØNN Studio, een ontwerper en hovenier in Stein (Zuid-Limburg), op het niveau van een Awwwards Site of the Day en Developer Award: het vakmanschap van een topstudio, vergelijkbaar met een traject van € 100.000+. De site moet uniek zijn voor een landschapsontwerper. Geen template en geen trend-kopie, maar een idee dat alleen bij een tuin past. Hij moet future proof zijn: progressive enhancement, onderhoudbaar en snel.

1. Het grote idee: "Een tuin die met je meegroeit"
De site is geen brochure over tuinen, het is een tuin die groeit terwijl je hem bezoekt. Drie dimensies dragen het hele ontwerp:

Ruimte: één doorlopende 3D-tuin op een plint in doorsnede. Pagina's zijn plekken, navigeren is lopen. Boven is plannen, maaiveld is beleven, onder de grond is vakmanschap: grondlagen, folie, drainage, wortels.
Tijd: de tuin verandert mee. Scrollen of een tijdschuif laat dezelfde plek groeien van "dag 1, na de aanleg" naar "jaar 5": planten worden voller, berken hoger, mos op de stenen. De seizoenen wisselen het licht, de kleuren en de bloei. Dag en Nacht volgt de echte klok in Stein.
Zorg: elke plek laat zien wat Nick doet. Hover over een plant toont de naam, het seizoen en het onderhoud. Een klik op de grond toont de opbouw. Het vak wordt zichtbaar in de ruimte.

Elk ontwerpbesluit toetst aan: groeit het, is het echt, is het rustig?

2. Art direction

Stemming: botanisch, ambachtelijk, rustig zelfvertrouwen. Denk aan een architectuurmonografie met een tuinboek: veel lucht, grote typografie, precieze details. Geen glimmende techdemo.
Kleur (60/30/10): #EFEEEA als ruimte, #202020 als inkt, #FF5B04 alleen voor de actie "Kennismaken". Botanische tinten (#23483A, #607A59, #B8C5A8) alleen ín het beeld, nooit als vlak achter tekst. Geen verlopen en geen glow.
Typografie als architectuur: Syne Bold groot en strak, Montserrat voor de rest. Koppen bewegen per regel of per woord, maskerend uit de grond omhoog, alsof ze groeien. Annotaties in kleine kapitalen, als op een bouwtekening: maten, peilen, plantnamen in het Latijn.
Twee weergaven:
Klassiek: de sfeer, met licht, materiaal en beweging.
Blueprint: dezelfde ruimte als technische tekening, met lijnen, maatvoering, schaal 1:1 en een titelblok. Wisselen gaat als een vloeiende morph van materiaal naar lijn.
Beeldmateriaal: echte projectfoto's met het label "Eigen werk" als vlakken in de ruimte. Renders en 3D altijd met "Visualisatie". Sfeerbeelden met "Sfeerbeeld".

3. Ruimtelijke structuur (wereldkaart)

Route	Plek	Hoogte/diepte	Binnen de plek
/	Overzicht: de hele tuin, schuin van boven	boven	Introrit langs alle zones, de tijdschuif van dag 1 naar jaar 5, keuzemoment "Wat wil je?"
/vijvers	Aan het water	maaiveld → onder	Duik van wateroppervlak naar de doorsnede, het ecosysteem uitgelegd
/tuinen	Borders en berken	maaiveld	Seizoenswissel, beplanting in groepen die terugkomen
/plattegrond	Recht van boven	boven	Ontwerp als plattegrond, zones aanklikbaar
/werk	Galerij-zone	maaiveld	Echte projecten als staande panelen, met een klik naar de case
/studio	Werkplaats	maaiveld	Nick, de werkwijze als pad met stenen (stap 1–5)
/journaal	Kas of schuur	maaiveld	Artikelen als zaadzakjes of kaarten
/kennismaken	Rustig bovenaanzicht in de avond	boven	Formulier stil en vlak, de camera staat stil
Wegwijzers: minikaart (plint van boven, met een stip waar je bent), kruimelpad, buren als labels aan de rand van het beeld ("Tuinen →"), plus een gewoon menu dat dezelfde camera stuurt.
Continuïteit: één canvas en één camera voor de hele site. Een routewissel is een camerarit van 1,2–1,8 s over een gebogen pad, nooit door objecten. De terug-knop rijdt terug. Elke URL werkt direct.

4. Choreografie van beweging

Principe: alles beweegt als iets dat groeit of waait: organische easing, nooit stuiterend. Rust is de standaard, en beweging betekent iets.
Scrollen: Lenis met camerarritten over Catmull-Rom-paden, gedempt. De tekst staat vast op glaspanelen, en de koppen vervagen met diepte-blur in elkaar over.
Overgangen: panelen kantelen weg in de diepte, de camera vliegt, het nieuwe paneel komt uit de ruimte naar voren. View Transitions API voor de HTML, gekoppeld aan de camerarit.
Signatuurmomenten (maximaal 4, elk perfect uitgevoerd):
Groeien: bij de eerste scroll groeit de tuin in 3 seconden van kale grond naar volle beplanting. Planten schalen met een lichte overshoot op en gras golft omhoog.
De snede: op /vijvers scheurt de grond langzaam open tot een doorsnede, en de lagen schuiven met labels uit elkaar (exploded view).
Seizoenen: een schuif of scroll verkleurt de hele tuin: lentegroen, zomerbloei, herfstoranje, wintersilhouet met rijp.
Blueprint: het materiaal smelt weg tot lijnwerk, de maatvoering tekent zich, en er verschijnt een titelblok.
Micro-interacties: de cursor wordt een kleine cirkel die bij hover over een plant de naam toont. Knoppen reageren magnetisch en subtiel. Hover over het woordmerk laat de Ø langzaam draaien.
Laadmoment: één keer per bezoek. Een zaadje, een lijn die uitgroeit tot de plint, met een echte voortgang en geen nep-teller.

5. Sfeer en zintuigen

Licht: zon met zachte schaduwen, een omgevingsmap, ACES tone mapping en lichte mist in de paginakleur. Nacht betekent warme padlampjes, maanlicht op het water en vuurvliegjes in de zomer.
Leven: wind in gras en bladeren via een vertex shader, rimpelend water met reflectie, een enkele libel of vlinder op een pad, vallende bladeren in de herfst. Altijd subtiel.
Geluid: alleen na een klik op "geluid aan", met de keuze onthouden. Water, wind en vogels zitten op hun plek in de ruimte: dichter bij de vijver hoor je meer water. Een zachte tik bij interactie.

6. Inhoud en conversie

Teksten in de ik-vorm, kort en concreet: wat, voor wie, waar. Prijzen inclusief btw.
Eén primaire actie op elk scherm: "Kennismaken". Het keuzemoment ("Vijver · Tuin · Onderhoud") vult het formulier vooraf (?onderwerp=), en elke 3D-pin heeft "Vraag hierover".
Cases (alleen echt werk, met toestemming): vóór en na als tijdschuif, de plattegrond, materialen, beplantingslijst en de rol van Nick.
Contact altijd binnen één klik: WhatsApp, bellen, e-mail.

7. Future proof en techniek

Progressive enhancement:
Basis: snelle, semantische HTML die volledig werkt.
Laag twee: CSS-beweging en View Transitions.
Laag drie: WebGL2.
Laag vier: WebGPU (Three.js WebGPURenderer met TSL-shaders) waar beschikbaar, met automatische terugval.
Architectuur:
Eén blijvende 3D-runtime met een router, scènes per zone en geen herladen.
Inhoud gescheiden van code (JSON of markdown, later aan een headless CMS te koppelen), zodat Nick zelf projecten en journaalstukken toevoegt.
Componenten met design tokens: kleuren, typeschaal, afstanden en easing.
Assets:
Modellen uit Blender als GLB, gecomprimeerd met meshopt of Draco, texturen als KTX2.
Zones laden pas als je ernaartoe gaat.
Budget: eerste weergave onder 1 MB, totaal 3D onder 6 MB.
Prestatiebudget: LCP onder 2,0 s op 4G, CLS 0, INP onder 200 ms, 60fps op een middenklasse laptop, 30fps of meer op een telefoon uit 2022. DPR maximaal 2, adaptieve kwaliteit (minder instances en schaduwen bij een lage framerate), en renderen pauzeert als het tabblad verborgen is.
SEO: per route een echte URL, titel, meta, Open Graph-beeld en gestructureerde data (LocalBusiness, Service).
Duurzaam: donkere modus en Nacht besparen energie, geen autoplay-video, statische hosting met CDN.

8. Toegankelijkheid (geen compromis)

WCAG 2.2 AA. Contrast minstens 4.5:1, zichtbare focus, en elke 3D-interactie heeft een gewone knop als tegenhanger.
Bij "minder beweging": geen ritten (crossfades), geen parallax, geen blur, en de groei-animatie staat meteen op het eindbeeld.
Weergave-instellingen: taal NL/EN, Dag/Nacht/Auto, Klassiek/Blueprint, tekstgrootte 100–150%, meer contrast, links onderstreept.
⌘K-zoekpalet en sneltoetsen (G + letter).
Zonder WebGL krijgt elke plek een illustratie in doorsnede (SVG), en de site werkt volledig.

9. Eerlijkheid (harde eis)

Geen verzonnen projecten, reviews, logo's of cijfers. Lege plekken heten "Nog in te vullen".
3D en renders hebben "Visualisatie", echte foto's "Eigen werk", sfeerfoto's "Sfeerbeeld". Een visualisatie wordt nooit gepresenteerd als opgeleverd werk.

10. Werkwijze en oplevering

Concept: het grote idee, moodboard, wereldkaart en 3 styleframes (overzicht, doorsnede, nacht). Akkoord vóór de bouw.
Prototype: de plint met één camerarit en één overgang, getest op gevoel en snelheid.
Bouw: per zone, met elke stap werkend opgeleverd.
Polish: de signatuurmomenten, geluid, micro-interacties.
QA: 1440, 1024, 768 en 390px, Safari, Chrome en Firefox, iOS en Android. De terug-knop, routes direct openen, klikken tijdens een rit, toetsenbord, schermlezer en een Lighthouse-rapport. Geen geheugengroei na 20 keer navigeren.
Overdracht: de broncode, de Blender-bestanden met scripts, een handleiding voor nieuwe inhoud, en een lijst van wat niet getest is.

11. Awwwards-toets (zelfbeoordeling vóór oplevering)

Design: is elk scherm een poster? Usability: vind je binnen 10 seconden contact? Creativiteit: kan dit alleen voor een tuinontwerper? Content: echt, specifiek, lokaal?
Developer: semantiek, prestaties, toegankelijkheid, nette code.
Scoort een onderdeel lager dan 8/10, verbeteren vóór de lancering.

---

# Levend logboek

De opdracht hierboven is het vertrekpunt. Wijkt iets hieronder daarvan af, dan geldt de nieuwste keuze van Nick. Vaste afspraken staan in `CLAUDE.md`.

## Keuzes van Nick (23 december 2026)
- Hyperrealistische wereld, op het niveau van roe.num77 en Mr omi. Tijd en rekenkracht zijn geen bezwaar.
- Niets uit vorige projecten gebruiken.
- Higgsfield alleen spaarzaam en na overleg over de kosten.
- De websiteregels in `docs/regels-website.md` gelden, met extra routes `/shop` en `/merk` en een NL/EN-schakelaar.

## Gekozen techniek
- De camerarit wordt in Blender (Cycles) gerenderd en in de browser aan het scrollen gekoppeld. Live 3D in de browser haalt dit niveau niet.
- Groeien, seizoenen, dag en nacht worden gerenderde varianten vanaf vaste camerastandpunten, die in elkaar overlopen.
- Blueprint en De snede krijgen een aparte, lichtere laag bovenop het beeld.
- Tekst, menu en alle pagina's blijven gewone HTML en werken ook zonder JavaScript.

## Concept
Een echte tuin op ooghoogte, geen maquette. Stapstenen leiden langs een border vol zomerbloei naar een vijver met keien en waterlelies, een vlonder en een muur van mergel, omsloten door een beukenhaag. Het script is `blender/wereld.py`. De eerdere proefopstelling op een plint (`blender/tuin.py`) is vervallen.

## Geleerd uit de video's
- Geef een voorbeeld om mee te vergelijken, geen losse omschrijving.
- Een taalmodel is sterk in code en camera's, zwak in losse 3D-modellen. Gebruik dus gescande modellen en strooi die met code.
- Strooi in lagen: bomen, jonge bomen, grote en kleine struiken, varens, takken, bladafval, bodembedekkers. Wissel schaal en draaiing af en laat groepen ontstaan met ruispatronen.
- Houd de lucht en het licht apart instelbaar. Maak aarde ruw en laat haar niet glimmen.
- Zware modellen dicht bij de camera, lichte versies verder weg. Wat buiten beeld valt, wordt niet gerenderd.

## Geleerd bij het bouwen
- Regel de zichtbare lucht en het licht dat ze geeft apart. Een lichte lucht overstemt de zon en haalt alle schaduw weg.
- Gescande materialen verstoppen hun kleur soms in een nodegroep. Corrigeer dus direct achter de kleurfoto.
- Losse graspollen geven een kaal gazon. Bundel ze tot zoden van 30 cm en leg die om de 17 cm.
- Laat alleen planten samen bloeien die dat in het echt ook doen.
- Zelfgemaakte bloemen werken van dichtbij pas met echte bladvormen, nerven en kleurverloop (`blender/bloemen.py`).
- Controleer het camerapad met afstanden tot hoekpunten, niet met stralen: 241 beelden in een seconde.
- Render grof naar fijn en sla per beeld op. Dan is er altijd een complete rit en kan het werk stoppen en verdergaan.
- Telefoons krijgen een eigen staande uitsnede. Een brede foto bijsnijden in de browser kost onnodig data.
- Regels in `.vercelignore` zonder schuine streep vooraan gelden in elke map: `bron` liet ook `content/bron` weg.
- `$$` in de vervangtekst van JavaScript `replace` wordt `$`. Geef de vervanging als functie mee.
- Laat de rit altijd stoppen op een bestaand beeld. Stilstaan tussen twee beelden geeft een dubbel beeld.
- Beeldsnelheid meten kan alleen als het browservenster zichtbaar is.

## Voortgang
- [x] Kanalen bestudeerd, merk en live site uitgelezen (`content/bron/`, Nederlands en Engels)
- [x] Gescande modellen en materialen (`node blender/haal-assets.mjs`)
- [x] Tuinwereld met zomerlicht, vier teststandpunten (`docs/beelden/`)
- [x] Borderbloemen geschikt gemaakt voor dichtbij
- [x] Akkoord van Nick op de sfeer (24 december 2026)
- [x] Camerapad: 0 van 241 beelden raken iets, kleinste afstand 0,52 m; ruwe voorvertoning staat in de site
- [ ] Eindrender loopt (`sh blender/alles.sh`, hervatbaar): de acht groei- en seizoensbeelden zijn klaar en geplaatst (circa 4 minuten per beeld), nu de 241 beelden van de rit. De eerste 121 (stap 2) staan scherp in de site
- [x] Proef: een steenrode heidelibel vliegt mee op de homepage (`src/libel.js`, live 3D over de gerenderde rit). Hij gebruikt hetzelfde camerapad als Blender (`src/baan.js`), rust op een lisdodde rond beeld 184 en zoekt zelf een plek waar geen tekst of knop staat. Nick wilde hem kleiner en natuurlijker: hij neemt nu zelf besluiten (stilhangen, wegschieten, landen) en volgt de scroll alleen op afstand. Geleerd: koppel een dier nooit star aan de scroll, geef het een doel en laat het er zelf heen vliegen
- [x] Lisdodde, kattenstaart, gele lis en waterlelie opnieuw gemodelleerd uit echte plantdelen (`blender/oever.py`), op dezelfde plek en met dezelfde top, zodat de libel er nog op rust. Geleerd: laat de oude plaatshouder het toeval blijven verbruiken, dan verschuift er verder niets in de tuin; en neem bij een deelrender ook de omtrek van de oude plant mee, anders blijven er resten staan
- [x] De eerste helft van de rit (121 even beelden) en de acht momentbeelden met deze planten: gerenderd, nagekeken, omgezet en gepubliceerd (24 december)
- [x] De hele rit van 241 beelden met deze planten: gerenderd, nagekeken, omgezet en gepubliceerd (24 december). Gemeten in Chrome op Nicks laptop: 60 beelden per seconde, p99 17 ms, LCP 0,4 s (lokaal). Zonder scrollen 15,7 MB, hele rit 60 MB. Spaarstand of trage verbinding (2g/3g) krijgt de helft van de beelden
- Geleerd: meet na elke uitbreiding ook het dataverbruik in rust. Met 241 beelden paste raster (31) plus kring (29) niet meer in de geheugenlimiet (56), waardoor beelden eindeloos werden weggegooid en opnieuw geladen (53 MB zonder te scrollen). Raster plus kring moet altijd onder de limiet blijven
- Geleerd: test tekstgrootte 150% ook op een breed scherm. Mediaquery's groeien niet mee met de tekst, daardoor viel het logo uit de menubalk
- [x] Schermvullend tuinbeeld met matglas (24 december): menubalk, tekst en kaarten zijn glazen panelen, geen witte balken meer. Leesbaarheid gemeten over alle 241 beelden met `node gereedschap-contrast.mjs`: laagste waarde 5,29, nodig is 4,5
- [x] Stotteren bij scrollen opgelost (24 december). Oorzaak: de camera verspringt 2 tot 60 cm per beeld en overvloeien gaf dubbele planten. Nu heeft elk beeld een dieptekaart (`wereld.py`, stand `diep`, nog geen seconde per beeld) en berekent `src/rit.js` elke camerastand ertussen. Gemeten tegen echte renders: 19 tot 26 dB, met overvloeien 14 tot 19 dB
- Geleerd: 60 beelden per seconde zegt niets over soepelheid als de inhoud tussen twee beelden dubbel is. Kijk ook naar een tussenbeeld zelf
- Geleerd: verandert de tuin of het camerapad, render dan ook de dieptekaarten opnieuw. Zwaar opstartwerk (de libel) wacht tot er niet gescrold wordt
- [ ] Grote tuin (24 december, tak `grote-tuin`, nog niet op de preview). Wens van Nick: tekentafel, een vlonder met echte planken die over het water steekt, grotere vijver en tuin, meer planten, een waterval, een wereld om doorheen te lopen. Gebouwd: vijver van circa 11 bij 8 meter, waterval in drie treden (`blender/waterval.py`), stapstenen door het water, vlonder met planken uit één stuk, tekentafel met beplantingsplan van deze tuin (`blender/tafel.py`, `gereedschap-tafel.mjs`), negen nieuwe plantensoorten (`blender/soorten.py`), nieuwe looproute. Camerapad: 0 van 241 beelden raken iets
- [ ] Na akkoord van Nick op de testbeelden: hele rit, dieptekaarten en de acht momentbeelden opnieuw renderen; daarna pas `public/model/maquette.json`, `src/libel.js` (vliegroute en rustplek), de 3D-weergave en de leesbaarheid bijwerken en publiceren. `src/baan.js` op deze tak hoort bij de nieuwe rit en mag niet eerder op `preview` staan
- [ ] Idee van Nick: fotoborden met eigen werk in de tuin
- Verbeterd na akkoord van Nick (24 december): water valt in losse strengen, stenen steken niet meer door het water, fijner gazon op een fijner terrein. De hele rit loopt met `sh blender/alles.sh` (hervatbaar, naar schatting 10 tot 11 uur) naar `rit-tuin`, `diepte-tuin` en `moment-tuin`
- Geleerd: lichte vlekken in een gazon komen door te grof terrein en een te lichte ondergrond, niet door te weinig sprieten
- Geleerd: een houtfoto met meerdere plankjes over een vlonder leggen geeft tegels. Geef elke plank één plank uit de foto, over de volle lengte
- [x] Site met alle routes, NL/EN, camerarit, 3D-maquette, Blueprint, zoeken en instellingen
- [x] Preview op Vercel, tak `preview`: https://gronn-g3d-git-preview-gronn.vercel.app
- [ ] Fijnere stappen (2, 1) in de site zetten en opnieuw controleren
- [ ] Openstaande tests, zie `docs/overdracht.md`
