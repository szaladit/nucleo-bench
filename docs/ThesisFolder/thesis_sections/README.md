# Diplomamunka Markdown kézirat

Ez a mappa a diplomamunka elsődleges, fejezetenként szétválasztott Markdown-kézirata. A kutatási, tervezési, implementációs és kísérleti tartalmat először ezekben a fájlokban kell kidolgozni és véglegesíteni. A fejezeteknek fokozatosan teljes, összefüggő, a diplomamunkába közvetlenül átemelhető szöveggé kell válniuk.

A `docs/Diplomamunka_piszkozat.docx` és a hozzá tartozó PDF nem elsődleges szerkesztési felület, és nem szinkronizálódik automatikusan. A DOCX külön felhasználói utasításra munkaváltozatként is frissíthető; ez nem jelent tartalmi véglegesítést. A végső munkafázisban az elfogadott Markdown-szöveg kerül át az egyetemi dokumentumsablonba, ahol megtörténik a végleges formázás, hivatkozáskezelés, ábrák és táblázatok elhelyezése, valamint a teljes vizuális ellenőrzés.

## Forrásigazság és szerkesztési sorrend

1. A fejezet tartalma a megfelelő Markdown-fájlban készül el.
2. Az állításokat belső dokumentációval, kóddal, mérési eredményállománnyal vagy ellenőrzött szakirodalmi forrással kell alátámasztani.
3. A fejezetek közötti terminológiát és kereszthivatkozásokat a Markdown-kéziratban kell egységesíteni.
4. A `TODO` és `[KITÖLTENDŐ]` jelölések csak addig maradhatnak, amíg a szükséges implementáció, mérés vagy forrás nem áll rendelkezésre.
5. A teljes Markdown-kézirat tartalmi felülvizsgálata után készül el a végleges DOCX.
6. A DOCX-be történő átemelés után már csak formázási vagy kifejezetten jóváhagyott tartalmi javítás történhet; az eltéréseket vissza kell vezetni a Markdown-forrásba is.

## Használati szabályok

- A fejezetcímek és alcímek a 2026. szeptember 29-én kiolvasott tartalomjegyzéket követik.
- A Markdown-fájlok a készülő diplomamunka kanonikus tartalmi forrásai.
- A felsorolásos vázakat fokozatosan összefüggő tudományos-mérnöki prózává kell alakítani.
- A fejezetek legyenek önmagukban olvashatók, de ne ismételjék szükségtelenül egymást.
- A végleges kéziratban magyar szakkifejezést kell használni, ahol természetes; az angol terminus első előfordulásakor zárójelben megadható.
- Kódazonosító, fájlnév és konfigurációs kulcs csak akkor kerüljön a törzsszövegbe, ha az implementáció megértéséhez szükséges.
- Végleges mérési eredmény, következtetés vagy teljesítményállítás csak ellenőrzött futási eredményállomány alapján írható be.
- A NucleoBench az önállóan megtervezett képfeldolgozó rendszer.
- A végső rendszereredmény több, mérési bizonyítékokkal kiválasztott feladatspecifikus feldolgozási és kiadási profil lehet.
- A modellhez tartozó tanítási célértékeket, veszteségfüggvényeket, kimeneteket és szükséges dekódolókat nem szabad indokolatlanul felcserélhető komponensként bemutatni.
- A `TODO` és `[KITÖLTENDŐ]` jelöléseket a Markdown-kézirat tartalmi lezárása előtt fel kell oldani.

## Fejezetek készültségi szintjei

- `Vázlat`: címsorok, kérdések és felsorolásos tartalmi terv.
- `Kidolgozás alatt`: már tartalmaz összefüggő prózát, de hiányozhatnak források, eredmények vagy átvezetések.
- `Tartalmilag ellenőrzött`: az állítások és eredmények visszakövethetők, a fejezet szerkezete stabil.
- `Átemelésre kész`: nincs nyitott munkajelölés, a terminológia és a hivatkozások egységesek.
- `DOCX-be átemelve`: a végleges sablonban is szerepel, és a Markdown-forrással tartalmilag egyezik.

## Fejezeti fájlok

1. [Absztrakt](00_abstract.md)
2. [Bevezetés és kutatási célkitűzések](01_introduction_and_objectives.md)
3. [Irodalomkutatás](02_literature_review.md)
4. [Kutatási módszertan és összehasonlítási keretrendszer](03_research_methodology.md)
5. [A saját rendszer követelményei és tervezése](04_system_requirements_and_design.md)
6. [A rendszer megvalósítása](05_system_implementation.md)
7. [Kísérleti terv és tesztelési módszertan](06_experimental_plan.md)
8. [Konklúzió](07_conclusion.md)
9. [Alkalmazhatóság, korlátok és továbbfejlesztési lehetőségek](08_applicability_limitations_future_work.md)
10. [Irodalomjegyzék munkajegyzetei](09_bibliography_notes.md)
11. [Mellékletek terve](10_appendices.md)

## Kapcsolódó belső források

- [2026. október 21-i dokumentációs felülvizsgálat és kódbeli bizonyítékok](../research/documentation_review_2026-10-21.md)

- [Összehasonlítási szabályzat](../research/benchmark_contract.md)
- [Jövőbeli tervek és vizsgálati kör-határok](../future_plans.md)
- [Model-centred összehasonlító vizsgálat vizsgálati kör](../decisions/0001-model-centred-benchmark-scope.md)
- [Modell-definíciók és összehasonlító vizsgálatokhoz előre összeállított konfigurációk](../decisions/0002-model-definitions-and-benchmark-presets.md)
- [Feladatspecifikus feldolgozási és kiadási profilok](../decisions/0003-task-specific-pipeline-profiles.md)
- [Magas szintű architektúra](../arch/highlevel_architecture.md)
- [Feldolgozási architektúra](../arch/pipeline_architecture.md)

## A jelenlegi tartalomjegyzék tisztázandó pontjai

- Nincs külön „Eredmények” fejezet. A kísérleti fájl ezért ideiglenesen eredménytábla-helyeket is tartalmaz; később eldöntendő, hogy a kísérleti módszertan és az eredmények külön fejezetet kapnak-e.
- A NuCLS szerepel az irodalmi adathalmazok között, de nem része a jelenlegi kötelező összehasonlító vizsgálat-készletnek. Eldöntendő, hogy kizárólag szakirodalmi példaként marad-e.
- A korábbi „A saját megoldás vagy kombináció terve” alcím a Markdown-kéziratban „A feladatspecifikus feldolgozási és kiadási profilok terve” címre módosult. A DOCX címsorát ez nem változtatta meg.
- A tartalomjegyzékben szereplő „A rendszer megvalósítás” cím nyelvileg később ellenőrizendő; ebben a mappában „A rendszer megvalósítása” alak szerepel.

## DOCX-import és frissítés állapota

A `docs/Diplomamunka_piszkozat.docx` 2026. szeptember 29-i szövege fejezetenként bekerült a Markdown-kéziratba. A DOCX-et az import és az azt követő szerkesztés nem módosította. Ettől a ponttól a Markdown a kanonikus tartalmi forrás.

Az import során megjelölt problémák közül az igazolatlan absztraktállításokat, a korábbi egyetlen kombinált feldolgozási láncra épülő K5/H4 megfogalmazást, a módszertan szerzői munkajegyzetét és 80/20 adatfelosztás-hivatkozását kijavítottuk. A 4–6. fejezetek placeholder szövegét a NucleoBench jelenlegi terve és implementációja alapján első kidolgozott törzsszöveg váltotta fel. A 7. fejezet eredményfüggő helyei szándékosan `[KITÖLTENDŐ]` jelöléssel maradnak a végleges összehasonlító vizsgálat lezárásáig, a 8. fejezet pedig már tartalmazza az alkalmazhatóság, a korlátok és a továbbfejlesztés jelenleg alátámasztható leírását.

## 2026. október 21-i teljes felülvizsgálat

Az absztraktok, az 1–8. fejezetek, az irodalomjegyzék és a mellékletterv tartalmi és konzisztencia-ellenőrzésen estek át. Külön felhasználói kérés alapján a felülvizsgált törzsszöveg a DOCX munkaváltozatába is átkerült. A szerkesztési metaadatok és belső forráslisták nem részei a dolgozati törzsszövegnek. A végleges eredményekhez kötött jelölések megmaradnak; a DOCX-be másolás nem emeli a fejezetek státuszát véglegesre.

## Követelmények a konzulensi egyeztetéshez

A külön [követelménydokumentáció](../requirements/README.md) a kézirat és a jelenlegi kód alapján rögzíti a rendszer elvárt viselkedését, az elfogadási feltételeket és a megvalósítási állapotot. A konzulensi jóváhagyás után ennek azonosítóira épülhet a 4. fejezet követelményhivatkozása és a későbbi ellenőrzési terv.

## Egységes magyar szakkifejezések

A 2026. október 22-i nyelvi felülvizsgálat az alábbi alakokat használja a magyar törzsszövegben. Az angol absztrakt, a forrásművek címei, a kódazonosítók, az elérési utak és a konfigurációs értékek az eredeti nyelvükön maradnak.

| Angol kifejezés | Magyar megnevezés |
| --- | --- |
| pipeline | feldolgozási lánc |
| instance segmentation | példányszintű szegmentáció |
| preprocessing / postprocessing | előfeldolgozás / utófeldolgozás |
| target / loss | tanítási célérték / veszteségfüggvény |
| decoder / encoder | dekódoló / kódoló |
| benchmark / baseline | összehasonlító vizsgálat / viszonyítási alap |
| checkpoint | mentett modellállapot |
| seed | a véletlenszám-generátor kezdőértéke |
| release | kiadási csomag |
| manifest | leíró állomány |
| artifact | eredményállomány; memóriában kezelt típus esetén adatobjektum |
| tiling / padding | képfelosztás / képszéli kiegészítés |

A magyar mondatokban a jelölt objektumok, az adatállományok és a köztes adatobjektumok megnevezése a tényleges szerepüket kövesse. A szócsere után a ragozást és a teljes mondat szerkezetét is ellenőrizni kell.
