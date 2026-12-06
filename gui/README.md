# NucleoBench GUI

A desktop interface PySide6 es QML alapu. A GUI ugyanazokat a pipeline- es queue-szolgaltatasokat hasznalja, mint a CLI eszkozok.

## Inditas

A repository gyokereben kattints duplan erre a fajlra:

```text
NucleoBenchGUI.cmd
```

Az indito automatikusan a projekt sajat Python-kornyezetet hasznalja, es nem hagy nyitva terminalablakot. Nem kell virtualis kornyezetet aktivalni vagy Python-parancsot beirni.

Fejlesztoi inditas, ha terminalkimenetre is szukseg van:

```powershell
.\.venv\Scripts\Activate.ps1
python -m gui.main
```

## Jelenlegi funkciok

A Train & Eval oldalon a **Load benchmark preset** mellett a **Save as preset**
az aktualis konfiguracios ful teljes beallitasat menti JSON fajlba. A mentes es
a **Load preset** tallozoja a `config/saved_presets` mappabol indul. A betoltes
uj konfiguracios fuleket nyit, a meglevo fulek tartalmat megorzi.
A konfiguracios muveletek az Enabled kapcsolo mellett, 36x36-as keretes
ikonokkal jelennek meg. A teljes felirat ramutataskor es billentyuzetes
fokusznal is lathato.

A run comparison riportok egyszeru Markdown szakaszokbol es tablazatokbol
allnak. A GUI kulon formazza a cimeket, a tablazatfejleceket, a valtakozo
sorhattereket es a jobb/rosszabb eredmenyek szineit. A korabbi, beagyazott
HTML-tablazatos riportok is megnyithatok; a megjelenito egymas ala rendezi
a szakaszokat, az eredeti riportfajl modosítása nelkul.

- modern dark munkafelület es oldalsavos navigacio;
- bongeszoszeru fuleken legfeljebb ot, teljes konfiguracio szerkesztese;
- konfiguracionkenti enable/disable allapot;
- Preprocessing, Training es Evaluation pipeline-szakaszok konfiguracionkenti kapcsolasa;
- az Evaluation reszen beluli automatikus decoder es kozos output-processing parameterezes (`connected_components` vagy `watershed`);
- a pipeline sorrendjet koveto konfiguracios kartyak, kartyankenti tematikus alcsoportokkal;
- az engedelyezett konfiguraciok automatikus mentese es szekvencialis queue-ba rendezese;
- a queue inditasa kulon `QProcess` folyamatban;
- elo terminalkimenet;
- a korabbi run mappak es fontos osszegzo adataik listazasa;
- dataset-, compare-, test- es settings-oldalak bovitheto feluletvaza.

A Compare es Test oldal elso korben megjelenesi es navigacios vaz. A kovetkezo integracios lepesben kapcsolhatok a mar meglevo `compare_runs.py` es `test_run.py` szolgaltatasokhoz.
