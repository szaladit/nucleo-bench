# Mellékletek terve

> Készültség: Kidolgozás alatt

> Forrásállapot: 2026. október 21-én felülvizsgált Markdown-kézirat; külön felhasználói kérés alapján a DOCX munkaváltozatába is átvezetve. A mérésfüggő részek és a véglegesítéshez szükséges ellenőrzések külön jelölve maradnak.

[A DOCX jelenlegi változatában ehhez a fejezethez még nincs kidolgozott törzsszöveg.]

## Szerkesztési jegyzetek és aktualizálási terv

Az alábbi rész az import előtt létrehozott, új NucleoBench-irányhoz igazított szerkesztési terv. A fenti kéziratszöveg átdolgozásakor ezt kell felhasználni; nem része automatikusan a végleges dolgozati törzsszövegnek.

### Javasolt mellékletek

#### A Benchmark presetek

- Modellazonosító és fidelity level.
- Upstream repository, commit vagy release.
- Effektív konfiguráció és dokumentált eltérések.

#### B Dataset inventory

- Képszám, szövettípus, annotáció, split, MPP, méret, osztályok és licenc.

#### C Kísérleti runok jegyzéke

- Runazonosító.
- Modell, dataset, seed és preset.
- Checkpoint és summary elérhetősége.
- A dolgozat mely táblájához vagy ábrájához tartozik.

#### D Metrikadefiníciók és matching policy

- Képletek és implementációs döntések.
- Empty-case és edge-case kezelés.

#### E Modellintegrációs eltérések

- Upstream működés.
- NucleoBench implementáció.
- Átvett, adaptált és elhagyott komponensek.

#### F Feladatspecifikus release-manifestek

- Feladat és output contract.
- Kiválasztott run és checkpoint.
- Preprocessing, decoder, postprocessing és threshold.
- Támogató eredmények.
- Ismert korlátok.

#### G További eredménytáblák és vizualizációk

- Teljes datasetenkénti táblák.
- Több seed részletes eredményei.
- Qualitative best/worst minták.
- Resource usage plotok.

#### H Reprodukciós útmutató

- Környezet létrehozása.
- Datasetek előkészítése.
- Preset futtatása.
- Test és release export.
- Artifactok ellenőrzése.

### Mellékletbe helyezés szabálya

A fő érveléshez szükséges eredmény maradjon a törzsszövegben. A melléklet részletes bizonyítékot, konfigurációt és reprodukciós információt tartalmazzon, de ne legyen a fő következtetések megértésének egyetlen forrása.
