# Irodalomkutatás

> Készültség: Kidolgozás alatt

> Forrásállapot: 2026. október 21-én felülvizsgált Markdown-kézirat; külön felhasználói kérés alapján a DOCX munkaváltozatába is átvezetve. A mérésfüggő részek és a véglegesítéshez szükséges ellenőrzések külön jelölve maradnak.

A sejtmagok automatikus szegmentációjának vizsgálatához nem elegendő kizárólag az alkalmazott algoritmusok vagy neurális hálózatok működését ismerni. A feldolgozott képek tulajdonságait alapvetően meghatározza a szövettani minta előkészítése, a festési eljárás, a digitalizálás módja, valamint a vizsgált szövet biológiai változékonysága. Ezek a tényezők közvetlenül befolyásolják a sejtmagok színét, alakját, kontrasztját és elkülöníthetőségét, így a szegmentáció eredményességét is.

A fejezet célja a digitális patológiai képfeldolgozás és a sejtmag-szegmentáció legfontosabb alapfogalmainak bemutatása. Ismerteti a teljes tárgylemezes képalkotás jellemzőit, a hematoxilin-eozin festés képi következményeit, a sejtmagok morfológiai jelentőségét, valamint a patológiai képek változékonyságának fő forrásait. Ezt követően elkülöníti egymástól a szegmentáció különböző feladattípusait, végül összefoglalja azokat a mérnöki problémákat, amelyeket egy összehasonlítható és reprodukálható feldolgozási rendszernek kezelnie kell.

## Digitális patológia és whole-slide imaging

A hagyományos szövettani diagnosztika során a patológus festett szövetmetszeteket vizsgál fénymikroszkóp segítségével. A digitális patológia ezt a munkafolyamatot egészíti ki vagy részben alakítja át azzal, hogy a tárgylemezeket nagy felbontású digitális képként rögzíti. A teljes tárgylemezes képalkotás, angolul whole-slide imaging lehetővé teszi, hogy a mikroszkópos metszet teljes vizsgálható területe digitális formában tárolható, megjeleníthető, megosztható és számítógépes módszerekkel elemezhető legyen [12, 13].

A teljes tárgylemezes kép, röviden WSI, nem egy hagyományos méretű fénykép. Egyetlen digitalizált metszet több milliárd képpontot is tartalmazhat, ezért kezelése speciális fájlformátumokat és többszintű képi reprezentációt igényel. A képeket rendszerint piramisszerkezetben tárolják: a piramis felső szintjei kisebb felbontású áttekintő képet biztosítanak, míg az alsó szintek tartalmazzák a nagy nagyítású részleteket. Ez lehetővé teszi, hogy a felhasználó a digitális térképekhez hasonlóan navigáljon a metszeten, és csak az aktuálisan megjelenített területhez szükséges adatokat kelljen betölteni.

A WSI-k nagy mérete miatt a legtöbb képfeldolgozó modell nem képes egy teljes tárgylemezt egyszerre feldolgozni. A gyakorlatban ezért a metszeteket kisebb, jellemzően néhány száz vagy néhány ezer képpont oldalhosszúságú képkivágásokra, úgynevezett patch-ekre bontják. A feldolgozás eredményeit később vissza lehet vetíteni a teljes tárgylemez koordinátarendszerébe. A kivágásos megközelítés csökkenti a memóriaigényt, ugyanakkor új problémákat is létrehoz. Egy sejtmag például a képkivágás határára kerülhet, egy nagyobb szöveti struktúra kontextusa pedig részben elveszhet. A kivágások mérete, átfedése és mintavételi módja ezért a teljes pipeline eredményét befolyásoló tervezési döntés.

A digitalizálás előnye, hogy a vizuális megfigyelésekből számszerűsíthető adatok képezhetők. Mérhetővé válhat például a sejtek és sejtmagok száma, mérete, alakja, térbeli sűrűsége és festődési intenzitása. Ezek az adatok támogathatják a kutatási célú morfometriai elemzést, a biomarkerek értékelését, a szövettani régiók lokalizálását, valamint különböző döntéstámogató rendszerek fejlesztését [14, 1].

A digitális patológia és a számítógépes képelemzés kapcsolatára gyakran a computational pathology, vagyis számítógépes patológia kifejezést használják. Ez nemcsak a képek digitalizálását jelenti, hanem a képi és esetenként klinikai adatok algoritmikus elemzését is. A leggyakoribb feladatok közé tartozik a teljes metszetek osztályozása, a szöveti régiók felismerése, a sejtek detektálása, a sejtmagok szegmentálása, a sejttípusok osztályozása és a térbeli szöveti mintázatok elemzése [14, 2].

A digitális forma önmagában ugyanakkor nem teszi objektívvé a patológiai értékelést. A digitalizált kép tulajdonságait befolyásolja a tárgylemez minősége, a szkenner optikai rendszere, a beállított nagyítás, a fókuszálás, a megvilágítás és a képtömörítés. Emiatt egy algoritmus klinikai vagy kutatási felhasználhatósága nem állapítható meg kizárólag egyetlen adathalmazon végzett mérésből. A rendszernek különböző mintákon, készülékeken és laboratóriumi körülmények között is értékelhetően kell működnie [13, 1].

## A H&E-festés működése és képi jellemzői

A szövettani minták önmagukban általában nem biztosítanak elegendő vizuális kontrasztot a sejtek és szöveti struktúrák egyértelmű megkülönböztetéséhez. A minták vizsgálhatóságát ezért különböző festési eljárásokkal javítják. A rutin szövettani diagnosztikában az egyik legelterjedtebb eljárás a hematoxilin-eozin festés, amelyet a két alkalmazott festék kezdőbetűi alapján H&E-festésnek neveznek [15].

![A DOCX-ból átvett ábra](assets/02_literature_review_figure_01.png)

A mintakészítés során a szövetet rendszerint fixálják, paraffinba ágyazzák, vékony metszetekre vágják, majd tárgylemezre helyezik. A festési folyamatban a hematoxilin a nukleinsavakban gazdag és más bazofil struktúrákat, mindenekelőtt a sejtmagokat teszi jól láthatóvá, jellemzően kékes vagy lilás árnyalatban. Az eozin elsősorban a citoplazma fehérjéit és az extracelluláris állomány bizonyos komponenseit emeli ki rózsaszínes vagy vöröses színekkel [15].

A két festék által kialakított kontraszt miatt a sejtmagok sok esetben sötétebb, lilás objektumokként jelennek meg a világosabb citoplazma és háttér előtt. Ez kedvező kiindulópontot jelent a képfeldolgozás számára, de nem jelenti azt, hogy a sejtmagok egyszerű színküszöböléssel minden esetben elkülöníthetők. A hematoxilinhez hasonló árnyalatot vehetnek fel más képi struktúrák, festéklerakódások vagy szövettani artefaktumok is. Emellett a halványan festődő sejtmagok és a környezetük között alacsony lehet a kontraszt.

A digitális H&E-képek általában RGB színtérben állnak rendelkezésre, azonban az RGB-csatornák nem feleltethetők meg közvetlenül a hematoxilin és az eozin festékkomponenseinek. A festékek optikai hatása összekeveredik az egyes színcsatornákban, ezért a sejtmagok elkülönítéséhez gyakran színfelbontási vagy color deconvolution eljárásokat alkalmaznak. Ezek célja a festékkomponensek hozzájárulásának becslése és különálló reprezentációk létrehozása. A hematoxilinkomponensből előállított kép több klasszikus és mélytanulási pipeline előfeldolgozási lépéseként is felhasználható.

A festés eredménye nem teljesen standardizált. A festék koncentrációja, a festési és differenciálási idő, a minta vastagsága, a szövet rögzítése, valamint a használt reagensek állapota laboratóriumonként és időben is eltérhet. Ennek következtében két, biológiailag hasonló metszet színeloszlása jelentősen különbözhet. A színkülönbségek különösen problémásak lehetnek olyan algoritmusok számára, amelyek a tanítóadatok színvilágához erősen alkalmazkodnak.

A probléma mérséklésére színnormalizálási eljárások használhatók. Ezek egy kiválasztott referenciaképhez vagy becsült festékeloszláshoz igazítják a feldolgozott képek színeit. A Macenko és munkatársai által javasolt módszer például optikai sűrűségi reprezentációban becsüli meg a domináns festékvektorokat [16]. A színnormalizálás azonban nem minden esetben eredményez automatikus teljesítményjavulást. Hatása függ az alkalmazott modelltől, az adataugmentációtól, a tanító- és tesztadatok közötti eltéréstől, valamint a normalizáció konkrét megvalósításától [4]. Emiatt a normalizálás a dolgozatban nem pusztán technikai előfeltételként, hanem vizsgálható pipeline-komponensként kezelendő.

## A sejtmagok morfológiai és diagnosztikai jelentősége

A sejtmag a genetikai állomány jelentős részét tartalmazó sejtszervecske, amelynek szerkezete szoros kapcsolatban áll a sejt működésével és állapotával. A patológiai értékelés során a sejtmag mérete, alakja, kontúrja, kromatinszerkezete, festődési intenzitása és a sejtmag–citoplazma arány egyaránt informatív morfológiai jellemző lehet. A daganatos szövetekben gyakran megfigyelhetők megnagyobbodott, szabálytalan kontúrú, eltérő festődésű vagy egymástól jelentősen különböző megjelenésű sejtmagok. Ezek a tulajdonságok azonban önmagukban nem tekinthetők egy adott betegség kizárólagos vagy automatikus bizonyítékának; értelmezésük mindig a szöveti környezettel és más patológiai jellemzőkkel együtt történik [17].

![A DOCX-ból átvett ábra](assets/02_literature_review_figure_02.png)

![A DOCX-ból átvett ábra](assets/02_literature_review_figure_03.png)

A sejtmagok automatikus szegmentációja azért alapvető képfeldolgozási feladat, mert az egyedi objektumok elkülönítése után számos morfometriai jellemző számítható. Ilyen lehet többek között:

a sejtmag területe és kerülete;

a hossz- és rövidtengely mérete;

a körkörösség vagy excentricitás;

a kontúr szabályossága;

az átlagos és lokális festődési intenzitás;

a texturális tulajdonságok;

a sejtmagok közötti távolság;

a sejtek térbeli sűrűsége és eloszlása.

Az ilyen jellemzők felhasználhatók statisztikai elemzésekhez, sejttípusok osztályozásához vagy összetettebb képalapú modellek bemeneteként. A pontos szegmentáció hiányában azonban a számított jellemzők megbízhatósága csökken. Ha két érintkező sejtmag egyetlen objektumként jelenik meg, akkor a rendszer túlbecsülheti az objektum méretét, miközben alábecsüli a sejtek számát. Ha egy sejtmag több részre szakad, akkor ennek ellenkezője történhet.

A sejtmagok elhelyezkedése szintén hordozhat információt. Nemcsak az egyes objektumok alakja, hanem azok térbeli szerveződése, egymáshoz és a szöveti struktúrákhoz viszonyított helyzete is elemezhető. A daganatszövet, az immunsejtek, a kötőszöveti sejtek és más sejttípusok térbeli kapcsolatai a tumor mikrokörnyezetének vizsgálatában is jelentőséggel bírhatnak [1]. Ennek előfeltétele, hogy a rendszer az egyedi sejtmagokat megfelelő pontossággal lokalizálja és lehetőség szerint külön objektumként reprezentálja.

A szövettani értelmezés a sejtmagok jellemzőit a szöveti szerkezettel együtt veszi figyelembe. Az alábbi szemléltető ábra nem a sejtmag-szegmentáció címkekészletét vagy a dolgozat diagnosztikai célváltozóját határozza meg. A szegmentációs maszkból önmagában nem következik szövettani diagnózis.

![A DOCX-ból átvett ábra](assets/02_literature_review_figure_04.jpeg)

A sejtmag-szegmentáció eredménye ugyanakkor nem azonos a sejt teljes szegmentációjával. H&E-festett képeken a citoplazma határai sok esetben kevésbé egyértelműek, a szomszédos sejtek citoplazmája pedig összeolvadhat. Emiatt a sejtmagok általában stabilabb és jobban annotálható célobjektumot jelentenek. Bizonyos alkalmazásokban a sejtmag helyzete használható a teljes sejt közelítő lokalizálására, de ez nem minden szövettípus esetében biztosít pontos sejthatárokat.

## A patológiai képek változékonyságának forrásai

A digitális patológiai képek változékonysága több, egymással összefüggő forrásból származik. Ezek a tényezők négy fő csoportba sorolhatók: biológiai változékonyság, minta-előkészítési változékonyság, digitalizálási változékonyság és annotációs változékonyság.

Biológiai változékonyság

A különböző szervekből és szövettípusokból származó sejtek természetes módon eltérő méretűek, alakúak és elrendeződésűek. Még azonos szerv vagy diagnosztikai kategória esetén is jelentős különbségek lehetnek a betegek és a minták között. A daganatok heterogenitása miatt egyetlen metszeten belül is előfordulhatnak eltérő sejtsűrűségű, differenciáltságú vagy szerkezetű területek. Egy meghatározott szövettípuson tanított modell ezért nem feltétlenül működik megfelelően más szöveteken.

Minta-előkészítési változékonyság

A rögzítés időtartama és minősége, a paraffinba ágyazás, a metszet vastagsága, a szárítás és a festési protokoll egyaránt befolyásolja a kép megjelenését. A metszés során gyűrődések, szakadások vagy összenyomódott területek alakulhatnak ki. A tárgylemezen légbuborék, szennyeződés, festéklerakódás vagy fedőlemezhez kapcsolódó artefaktum is megjelenhet. Ezek némelyike színében vagy méretében hasonlíthat a sejtmagokra, ezért téves pozitív detektálást okozhat.

Digitalizálási változékonyság

Különböző szkennerek eltérő színkarakterisztikával, optikai felbontással és képfeldolgozási beállításokkal működhetnek. A fókuszálási hibák miatt egyes területek elmosódhatnak, a tömörítés pedig csökkentheti a finom képi részletek megőrzését. A választott nagyítás vagy képpontonkénti fizikai méret közvetlenül meghatározza, hogy egy átlagos sejtmag hány képponttal reprezentálható. Ezért a különböző felbontású adatok egységes kezelése a modellek összehasonlításának egyik fontos feltétele.

Annotációs változékonyság

A felügyelt tanulási módszerekhez referencia-annotációkra van szükség. A sejtmagok körvonalainak manuális megjelölése azonban időigényes, és nem minden esetben egyértelmű. A halvány, részben takart, sérült vagy képkivágás szélén található sejtmagok esetén az annotátorok eltérően dönthetnek arról, hogy az objektumot figyelembe kell-e venni, illetve hol helyezkedik el a pontos határa.

A különböző annotációs protokollok szintén eltérhetnek. Egyes adathalmazok minden látható sejtmagot jelölnek, míg mások csak bizonyos sejttípusokra koncentrálnak. Eltérhet az is, hogy a mitotikus, elhalt, részlegesen látható vagy bizonytalan objektumok bekerülnek-e a referenciaadatokba. A modell által elkövetett hibák értékelése ezért csak az annotációs szabályok ismeretében értelmezhető [10].

A fenti különbségek együttesen úgynevezett doméneltolódást, angolul domain shiftet okozhatnak. Doméneltolódásról akkor beszélhetünk, amikor a modell tanításához használt adatok eloszlása eltér az alkalmazási környezetben megjelenő adatokétól. Egy modell például jó eredményt érhet el azon intézmény képein, ahonnan a tanítóadatok származnak, de gyengébben teljesíthet másik laboratóriumban vagy más szkennerrel digitalizált mintákon. A színnormalizálás, az adataugmentáció és a több intézményből származó tanítóadatok mérsékelhetik ezt a problémát, de nem szüntetik meg automatikusan.

## A szegmentáció feladattípusai

A szegmentáció célja a képi elemekhez tartozó területek meghatározása. A pontos feladat azonban többféleképpen fogalmazható meg attól függően, hogy a kimenetnek milyen információt kell tartalmaznia. A sejtmagok elemzése szempontjából különösen fontos a detektálás, a szemantikus szegmentáció, az instance szegmentáció, valamint a szegmentációval összekapcsolt objektumosztályozás megkülönböztetése.

Sejtmagdetektálás

A detektálási feladat célja a sejtmagok helyének meghatározása. A kimenet lehet egy középpont-koordináta, pontjelölés vagy befoglaló téglalap. A detektálás elegendő lehet sejtszámláláshoz vagy a sejtsűrűség becsléséhez, de nem szolgáltat pontos információt az objektumok alakjáról és határáról.

Bináris szemantikus szegmentáció

Bináris szemantikus szegmentáció esetén a kép minden képpontja két kategória valamelyikébe kerül: sejtmag vagy háttér. A kimenet rendszerint egy bináris maszk. Ez a megközelítés viszonylag egyszerűen definiálható, és jól értékelhető pixelalapú metrikákkal. Hátránya, hogy az egymással érintkező sejtmagok gyakran egyetlen összefüggő régiót alkotnak.

A bináris szegmentáció megfelelő lehet akkor, ha a cél kizárólag a sejtmagok által elfoglalt teljes terület meghatározása. Kevésbé alkalmas azonban egyedi objektumok számának, méretének vagy alakjának mérésére.

Többosztályos szemantikus szegmentáció

Többosztályos szemantikus szegmentáció esetén minden képponthoz több lehetséges kategória közül rendel a rendszer címkét. Elkülöníthető például a háttér, a sejtmag belső része és a sejtmaghatár, vagy különböző szövettípusokhoz tartozó régiók. A külön határosztály alkalmazása segítheti az érintkező sejtmagok elkülönítését, de a végső objektumok előállításához utófeldolgozásra van szükség.

Instance szegmentáció

Az instance szegmentáció minden egyes sejtmagot külön objektumként reprezentál. Két érintkező sejtmag akkor is eltérő azonosítót kap, ha ugyanabba a szemantikus kategóriába tartoznak. Ez lehetővé teszi az objektumok számának meghatározását és az egyedi morfológiai jellemzők kiszámítását.

Az instance szegmentáció különösen fontos a sűrű sejtes területeken, ahol a magok egymáshoz közel vagy részben egymást fedve jelennek meg. A probléma megoldására többféle reprezentáció alakult ki. A StarDist csillagkonvex sokszögek sugárirányú távolságait becsüli [6], míg a HoVer-Net a sejtmag képpontjainak horizontális és vertikális távolságviszonyait használja fel az objektumok szétválasztásához [5]. A reprezentációkat a jelen fejezet további alfejezetei tárgyalják; a saját összehasonlítás protokollját a harmadik fejezet rögzíti.

Szegmentáció és osztályozás

Egyes rendszerek az egyedi sejtmagok szegmentációja mellett azok típusát is meghatározzák. A kimenet ilyenkor nemcsak az objektum helyét és alakját, hanem például epiteliális, gyulladásos, kötőszöveti vagy egyéb kategóriáját is tartalmazhatja. Ez a feladat összetettebb annotációt és megfelelő számú, típus szerint címkézett tanítópéldát igényel.

A panoptikus szegmentáció a szemantikus és instance szegmentáció egységesítésére törekszik: a kép minden képpontjához szemantikus kategóriát rendel, miközben az elkülönítendő objektumokat egyedi példányokként is kezeli [18]. A fogalom elsősorban általános számítógépes látási feladatokból származik, de a kapcsolódó értékelési elvek, például a Panoptic Quality, a sejtmag-szegmentáció elemzésében is használhatók.

A diplomamunka szempontjából a bináris és instance szegmentáció elkülönítése a legfontosabb. A bináris feladat egyszerűbb baseline létrehozását teszi lehetővé, míg az instance szegmentáció közvetlenebbül támogatja az egyedi sejtmagok morfológiai elemzését. Emiatt a bináris szegmentáció önálló összehasonlítási alapként, az instance szegmentáció pedig elsődleges célfeladatként kezelhető.

## A sejtmag-szegmentáció fő mérnöki nehézségei

A H&E-festett képeken végzett sejtmag-szegmentáció nehézsége nem vezethető vissza egyetlen problémára. Az eredményességet a képalkotás, az adatok, a modell, az utófeldolgozás és az értékelés tulajdonságai együttesen határozzák meg.

Nagy képméret és számítási igény. A teljes tárgylemezes képek közvetlen feldolgozása a legtöbb modell számára nem megvalósítható. A képeket kisebb régiókra kell bontani, majd az eredményeket szükség esetén vissza kell illeszteni a teljes kép koordinátarendszerébe. A képkivágások előállítása, tárolása és feldolgozása jelentős tárhelyet és számítási kapacitást igényelhet. A pipeline teljesítményét ezért nemcsak a modell inferenciaideje, hanem az adatbetöltés, az előfeldolgozás, a tiling és az eredmények egyesítése is befolyásolja.

Érintkező és átfedő sejtmagok. A sűrű sejtes területeken a sejtmagok határai egymással érintkezhetnek vagy vizuálisan átfedhetik egymást. Egy bináris szemantikus modell ilyenkor több különálló objektumot egyetlen összefüggő régióként jeleníthet meg. A szétválasztás klasszikus geometriai módszerekkel, például távolságtranszformációval és watershed algoritmussal is megkísérelhető, azonban az eredmény érzékeny a kiinduló maszk minőségére és az objektumok geometriájára. Emiatt több modern módszer már a modell kimenetében is olyan strukturális információt becsül, amely segíti az egyes instance-ok elkülönítését. A HoVer-Net horizontális és vertikális távolságtérképeket [5], a StarDist explicit geometriai objektumreprezentációt [6], míg a Cellpose tanult vektormezőt alkalmaz [7].

Bizonytalan és halvány objektumhatárok. A sejtmagok kontúrja nem minden esetben éles. A festődési intenzitás a magon belül is változhat, a kromatinszerkezet heterogén lehet, a környezet pedig hasonló színű struktúrákat tartalmazhat. Ez megnehezíti a pontos pixelhatár meghatározását, és az annotátorok közötti eltérésekhez is hozzájárulhat.

Osztályegyensúly és objektumméret. Egy képkivágáson a háttérhez tartozó képpontok száma jelentősen meghaladhatja a sejtmagokhoz tartozó pixelekét. Ez osztályegyensúlyi problémát okozhat a tanítás során. Emellett a sejtmagok mérete és alakja szövettípusonként és sejttípusonként változhat, ezért a modellnek eltérő léptékű objektumokat kell megfelelően felismernie.

Annotációk mennyisége és minősége. A pontos instance maszkok kézi előállítása időigényes, és nagyszámú sejtmag esetén jelentős szakértői munkát igényel. A részben takart, halvány vagy képszélre eső objektumok esetében az annotáció nem mindig egyértelmű. A referenciaadatok minősége ezért közvetlenül korlátozhatja a modell elérhető teljesítményét.

Általánosíthatóság. Egy modellnek nemcsak a tanítóadatokhoz hasonló képeken kell megfelelően működnie, hanem eltérő festésű, szkennerű és szövettípusú mintákon is. Egy magas belső teszteredmény nem feltétlenül jelent jó teljesítményt másik adatforráson. Emiatt több, eltérő eredetű adathalmaz bevonása fontos információt nyújthat a modellek általánosíthatóságáról.

Egységes értékelés hiánya. A pixelalapú metrikák, például a Dice-együttható vagy az Intersection over Union elsősorban a predikált és referencia-területek átfedését mérik. Ezek akkor is magas értéket adhatnak, ha több érintkező sejtmag egyetlen régióvá olvad össze. Az objektumszintű mérőszámok ezzel szemben az egyes instance-ok detektálását és szétválasztását is figyelembe veszik. A pipeline-ok összehasonlításához ezért több, egymást kiegészítő metrika használata szükséges.

Az összehasonlítást tovább nehezíti, ha a modelleket különböző adathalmazokon, eltérő képfelbontással, adatszeparációval vagy utófeldolgozással értékelik. Két publikált metrika közvetlen összevetése ezért csak akkor indokolt, ha a tesztadatok, az annotációk és az értékelési szabályok megfelelően összevethetők.

Reprodukálhatóság és integrálhatóság. Egy módszer gyakorlati értékét a publikált pontosság mellett az is meghatározza, hogy rendelkezésre áll-e a forráskód, a tanított modell, a pontos konfiguráció, az elő- és utófeldolgozás leírása és az alkalmazott adatfelosztás. A hiányzó komponensek miatt egy publikált pipeline teljes reprodukciója gyakran nehézkes lehet.

A felsorolt nehézségek alapján megállapítható, hogy a sejtmag-szegmentáció teljesítménye nem kizárólag az alkalmazott modellarchitektúrától függ. A képfelbontás, az adathalmaz, az annotációs szabályok, az előfeldolgozás, az utófeldolgozás és az értékelési protokoll egyaránt befolyásolják a végeredményt. Különösen az egymással érintkező sejtmagok elkülönítése igényel olyan megoldásokat, amelyek a bináris szemantikus maszkon túl további geometriai vagy objektumszintű információt is felhasználhatnak. Emiatt a szakirodalomban több eltérő módszertani irány alakult ki, az egyszerű szemantikus szegmentációtól az explicit instance-reprezentációkig.

## A sejtmag-szegmentáció módszertani irányai

A sejtmag-szegmentáció szakirodalmában számos, eltérő feladatmegfogalmazásra és objektumreprezentációra épülő megközelítés található. Egyes módszerek bináris szemantikus maszk előállítására törekednek, míg más eljárások közvetlenül vagy kiegészítő geometriai információ segítségével különálló sejtmag-instance-okat állítanak elő. További megközelítések a szegmentációt sejttípus-osztályozással is összekapcsolják.

A módszerek összehasonlításakor ezért nem elegendő kizárólag a neurális hálózat architektúráját vizsgálni. A teljes pipeline teljesítményét az adat-előkészítés, a színnormalizálás, az adatbővítés, a modell, a veszteségfüggvény, az utófeldolgozás és az értékelési protokoll együttesen határozza meg. Ugyanazon modell eltérő előfeldolgozással vagy eltérő adathalmazon jelentősen eltérő eredményt adhat [4].

A következő alfejezetek ezért nem pusztán modellek felsorolására törekednek, hanem a fontosabb tervezési paradigmákat mutatják be: a klasszikus képfeldolgozási eljárásokat, a U-Net-alapú szemantikus megközelítéseket, a tanult instance-reprezentációkat, valamint a transzformer- és foundation model-alapú módszereket. Külön figyelmet kapnak az elő- és utófeldolgozási eljárások, a nyilvánosan hozzáférhető benchmark adathalmazok és az alkalmazható értékelési metrikák.

## Klasszikus képfeldolgozási módszerek

A mélytanulási módszerek elterjedése előtt a sejtmagok automatikus elkülönítésére jellemzően kézzel tervezett képfeldolgozási műveleteket alkalmaztak. Ezek a módszerek általában a sejtmagok és a környezet közötti szín-, intenzitás- vagy textúrabeli különbségekre támaszkodtak [12].

A legegyszerűbb megközelítés az intenzitás- vagy színalapú küszöbölés. H&E-festett képeken a hematoxilin által megfestett sejtmagok rendszerint sötétebb, kékes-lilás tartományba esnek, ezért megfelelő színtérben vagy a hematoxilinkomponens elkülönítése után küszöbérték segítségével létrehozható egy kezdeti bináris maszk. A módszer előnye a kis számítási igény, az átláthatóság és az egyszerű implementálhatóság. Hátránya ugyanakkor, hogy a festési és szkennelési különbségekre érzékeny, ezért különböző laboratóriumokból származó képeken a fix küszöbértékek gyakran nem használhatók megbízhatóan.

A globális küszöbölés helyett adaptív megközelítések is alkalmazhatók, amelyek lokálisan határozzák meg a megfelelő intenzitáshatárt. Ezek jobban kezelhetik az egyenetlen megvilágítást vagy regionális festési eltéréseket, de sűrű, összetett szövettani mintákon továbbra is nehézséget jelent a sejtmagok és hasonló intenzitású struktúrák elkülönítése.

A klaszterezési eljárások közül a k-means az egyik legegyszerűbb és leggyakrabban alkalmazott módszer. Az algoritmus a képpontokat egy kiválasztott jellemzőtérben, például RGB-, HSV- vagy Lab-színtérben csoportosítja. Megfelelő számú klaszter esetén az egyik csoport a sejtmagokhoz, más csoportok a citoplazmához, extracelluláris állományhoz vagy háttérhez rendelhetők. A k-means előnye, hogy nincs szükség címkézett tanítóadatra, ugyanakkor a klaszterek száma, inicializálása és a színtér megválasztása jelentősen befolyásolja az eredményt.

A klasszikus megközelítésekben gyakoriak a morfológiai műveletek is. Erodálás, dilatáció, nyitás és zárás segítségével eltávolíthatók kisebb zajos régiók, kitölthetők lyukak, illetve kisimíthatók az objektumhatárok. Ezek önállóan ritkán elegendők a szegmentációhoz, de más eljárásokkal kombinálva hatékony utófeldolgozási eszközök.

Különösen fontos a watershed transzformáció, amely a képet egy topográfiai felszínként értelmezi, és lokális minimumokból kiindulva választja szét az egymással érintkező objektumokat. Sejtmag-szegmentációban gyakran távolságtérképen alkalmazzák: az objektumok belsejében található lokális maximumokból markerpontok képezhetők, amelyekből kiindulva az összefüggő régiók különálló sejtmagokra bonthatók. A módszer sikeressége azonban nagyban függ a markerpontok minőségétől.

A klasszikus módszerek legnagyobb előnye az egyszerűség és az interpretálhatóság. Sok esetben pontosan megmondható, hogy egy adott objektum miért került a maszkba vagy miért választódott szét. Emellett a számítási igényük is alacsonyabb lehet a neurális hálózatokénál.

A fő korlátozás az, hogy ezek a módszerek jellemzően kézzel definiált feltételezésekre épülnek. Ha a sejtmagok mérete, alakja, festődése vagy sűrűsége eltér az algoritmus tervezésekor feltételezett tartománytól, a teljesítmény gyorsan romolhat. Emiatt a klasszikus eljárások önmagukban ritkán érik el a modern mélytanulási módszerek robusztusságát, ugyanakkor egyszerű baseline-ként vagy neurális hálózatok elő- és utófeldolgozásának részeként továbbra is relevánsak.

## A mélytanulás megjelenése a sejtmag-szegmentációban

A konvolúciós neurális hálózatok elterjedése alapvetően átalakította az orvosi képszegmentációt. A kézzel definiált szín- és textúrajellemzők helyett a modellek a tanítóadatokból automatikusan tanulnak olyan reprezentációkat, amelyek alkalmasak a célobjektumok felismerésére.

A korai mélytanulási módszerek gyakran képkivágásonként vagy képpontonként végeztek osztályozást. Egy adott képpont környezetéből kivágott régió alapján a hálózat eldöntötte, hogy a középpont sejtmaghoz vagy háttérhez tartozik-e. Ez a megközelítés működőképes volt, de rendkívül számításigényes, mivel egymást átfedő kivágásokat kellett ismételten feldolgozni.

A teljesen konvolúciós hálózatok megjelenésével lehetővé vált egy teljes képrégió egyszerre történő szegmentálása. A modell minden bemeneti képponthoz közvetlenül kimeneti osztályvalószínűséget rendel, így a feldolgozás hatékonyabbá válik.

Az orvosi képszegmentáció egyik legmeghatározóbb architektúrája a U-Net [9]. Eredetileg biomedicinális képek szegmentálására fejlesztették, és alapötlete számos későbbi módszerben megjelent.

## U-Net-alapú szemantikus szegmentáció

A U-Net encoder–decoder felépítésű konvolúciós neurális hálózat [9]. Az encoder fokozatosan csökkenti a térbeli felbontást és egyre magasabb szintű jellemzőket tanul, míg a decoder ezeket a reprezentációkat visszaalakítja az eredeti felbontáshoz közeli szegmentációs térképpé.

Az architektúra egyik legfontosabb eleme a skip connection, amely az encoder megfelelő felbontású jellemzőtérképeit közvetlenül összekapcsolja a decoder megfelelő szintjeivel. Ennek köszönhetően a hálózat egyszerre használhat magas szintű szemantikai információt és finom térbeli részleteket.

A U-Net különösen elterjedt az orvosi képfeldolgozásban, ahol a pontos annotációk előállítása költséges és időigényes. Emiatt számos sejtmag-szegmentációs rendszer alapját U-Net vagy annak valamely módosított változata képezi.

Egyszerű bináris megfogalmazás esetén a modell minden képponthoz egy sejtmag-valószínűséget rendel. A valószínűségi térkép küszöbölésével bináris maszk állítható elő. A tanítás során tipikusan bináris keresztentrópiát, Dice-veszteséget vagy ezek kombinációját alkalmazzák.

A klasszikus U-Net egyik korlátozása, hogy a közvetlen bináris maszkból nem következik automatikusan az egymással érintkező sejtmagok megfelelő elkülönítése. Ha két vagy több mag összeér, a szemantikus kimenet egyetlen összefüggő régiót tartalmazhat. Az instance-ok utólag geometriai módszerekkel, például connected components elemzéssel, távolságtranszformációval vagy watershed algoritmussal alakíthatók ki, azonban ezek eredményessége függ a bináris maszk minőségétől és az objektumok geometriájától.

A probléma egyik lehetséges megoldása, ha a hálózat a bináris szegmentáció mellett további geometriai reprezentációt is becsül. Ilyen lehet például egy távolságtérkép, amely az objektum belső struktúrájáról szolgáltat folytonos információt. A prediktált távolságtérképből lokális maximumok vagy markerpontok határozhatók meg, amelyek watershed algoritmussal különálló instance-ok kialakítására használhatók.

Ez a megközelítés köztes megoldást jelent a tisztán szemantikus és a komplexebb instance szegmentációs modellek között. A modell továbbra is U-Net-alapú, ugyanakkor a szegmentáció mellett olyan strukturális információt tanul, amely explicit módon támogatja az érintkező sejtmagok szétválasztását.

A dolgozatban ezért a klasszikus bináris U-Net mellett egy distance-map predikcióval kiegészített U-Net-változat vizsgálata is indokolt. A két megoldás összehasonlítása lehetővé teszi annak elemzését, hogy a tanult geometriai információ mekkora előnyt biztosít a kizárólag szemantikus maszkot előállító baseline-hoz képest.

## Instance szegmentációs megközelítések

A sejtmagok egyedi objektumként történő elkülönítése jóval összetettebb feladat, mint egy bináris maszk létrehozása. Különösen sűrű szöveti területeken fordul elő, hogy két vagy több sejtmag közvetlenül érintkezik. Ha a modell csak azt jósolja meg, hogy egy adott pixel sejtmaghoz tartozik-e, az összefüggő objektumok gyakran összeolvadnak.

Az instance szegmentációs módszerek ezért valamilyen kiegészítő reprezentációt használnak annak meghatározására, hogy mely pixelek tartoznak ugyanahhoz az objektumhoz. Ezek a megközelítések több fő kategóriába sorolhatók.

Az egyik csoport először objektumdetektálást hajt végre, majd minden detektált objektumhoz külön maszkot becsül. Az általános számítógépes látásban ennek legismertebb példája a Mask R-CNN [19]. A módszer a Faster R-CNN detektálási keretrendszert egészíti ki egy párhuzamos maszkelőállító ággal, így minden detektált objektumhoz önálló szegmentációs maszk tartozik.

A Mask R-CNN sejtmag-szegmentációban is alkalmazható, és előnye, hogy az instance szegmentációt közvetlenül kezeli. Ugyanakkor a nagyon kisméretű, nagy sűrűségben elhelyezkedő objektumok speciális nehézséget jelentenek számára. Histológiai felhasználásban ezért gyakran módosítják az anchorokat, a feature pyramid felépítését vagy az objektumjavaslatok kezelését [20].

Egy másik megközelítés a sejtmagok geometriai tulajdonságait modellezi. Ide tartozik a StarDist [6].

### StarDist

A StarDist abból a feltételezésből indul ki, hogy számos sejtszerű objektum közelíthető csillagkonvex sokszöggel [6]. Egy objektum belsejében elhelyezkedő pontból több előre definiált irányban sugárirányú távolságokat becsül a sejtmag határáig. Ezekből a távolságokból polygonális objektumrekonstrukció állítható elő.

A hálózat minden releváns képponthoz megbecsüli egyrészt annak valószínűségét, hogy az egy objektum belsejéhez tartozik, másrészt a különböző irányokhoz tartozó sugarak hosszát. A lehetséges objektumok közül non-maximum suppression segítségével választja ki a végső példányokat.

A StarDist egyik fő előnye, hogy kifejezetten jól illeszkedik nagyjából konvex vagy csillagkonvex biológiai objektumokhoz, például sejtmagokhoz. Az instance szegmentáció közvetlenül előállítható, és az objektumok szétválasztása nem igényel klasszikus watershed-alapú utófeldolgozást.

Hátránya, hogy a csillagkonvexitási feltételezés erősen szabálytalan vagy összetett alakú objektumoknál korlátozó lehet. Sejtmagok esetében ez általában elfogadható kompromisszum, de kórosan deformált magoknál teljesítményromlás jelentkezhet.

### HoVer-Net

A HoVer-Net kifejezetten H&E-festett több-szövetes hisztológiai képek sejtmagjainak egyidejű szegmentációjára és osztályozására készült [5]. A modell egyik kulcsötlete, hogy a szegmentációs maszk mellett két további térképet becsül: a sejtmag pixeleinek horizontális és vertikális relatív távolságát a hozzájuk tartozó objektum középpontjától.

Ezeket horizontal–vertical, röviden HoVer térképeknek nevezik. Az egymással érintkező sejtmagok határán a távolságreprezentáció hirtelen változik, ezért a rendszer olyan információt kap, amely segíti a szomszédos példányok szétválasztását.

A HoVer-Net több kimeneti ággal rendelkezik. Egy ág a sejtmag jelenlétét becsli, egy másik a HoVer-térképeket, míg egy harmadik a sejtmag típusát képes meghatározni. Emiatt a modell egyszerre képes instance szegmentációra és sejtmag-osztályozásra.

A módszer erőssége, hogy kifejezetten a hisztopatológiai sejtmagok problémájára tervezték, és nagy sűrűségű területeken is képes az objektumhatárok szétválasztására. A modell ugyanakkor összetettebb, mint egy egyszerű U-Net, és a végső instance maszk létrehozásához specifikus utófeldolgozás szükséges.

A HoVer-Net azért különösen releváns a dolgozat számára, mert jól demonstrálja, hogy a szegmentációs teljesítmény nem kizárólag a neurális hálózat fő encoder–decoder architektúrájától függ. A geometriai reprezentáció és az utófeldolgozás együtt alkotja a módszer lényegét.

### Cellpose

A Cellpose általános sejtszegmentációs módszer, amely a bináris előtér mellett kétdimenziós iránymezőt tanul [7]. A tanítási célmező az annotált objektumokból képzett diffúziós reprezentációhoz kapcsolódik. A predikció során az előtér képpontjai a becsült mezőt követve mozognak; a hasonló végpontokhoz tartozó képpontokból egyedi objektumok képezhetők. Az instance-rekonstrukció ezért a módszer szerves része, és eltér a StarDist sokszög-alapú eljárásától.

A reprezentáció előnye, hogy nem rögzített számú sugárral írja le az objektumhatárt. A rekonstrukció ugyanakkor a mező konzisztenciájától, az objektumok skálájától és a szűrési feltételektől is függ. A generalista módszertani cél nem bizonyít automatikus általánosíthatóságot minden H&E-adathalmazra; ezt külön méréssel kell vizsgálni.

A dolgozat a dokumentált Cellpose v3-integrációt használja. Az eredeti publikáció a reprezentáció szakirodalmi alapja, míg a konkrét implementációs változatot és eltéréseit a verziózott konfiguráció és a modellintegráció leírása rögzíti. A család későbbi kiadásainak tulajdonságai nem tulajdoníthatók automatikusan ennek a változatnak.

## Detektálás és szegmentáció együttes kezelése

Az instance szegmentáció egyik alternatív iránya, amikor a rendszer először a sejtmagok középpontját vagy befoglaló régióját detektálja, és ezt követően végzi el a pontos szegmentációt.

Ez a megközelítés különösen előnyös lehet nagy sejtsűrűség esetén, mivel a detektálási feladat közvetlen információt biztosít az egyedi objektumok számáról. Ha két sejtmag összeér, de két külön középpont detektálható, a szegmentáció számára rendelkezésre állhat olyan kezdőinformáció, amely segíti a kettéválasztást.

A kétlépcsős módszerek hátránya a nagyobb rendszerkomplexitás. A detektálási hibák továbbterjedhetnek a szegmentációba: ha a rendszer egy sejtmagot nem detektál, annak pontos kontúrját később sem tudja előállítani. Ezzel szemben a közvetlen szegmentációs megközelítések minden pixelt egyszerre értékelnek.

A gyakorlatban ezért nincs egyértelműen minden esetben optimális stratégia. Az eredmény függ a sejtsűrűségtől, az objektumok méretétől, a rendelkezésre álló annotációtól és a választott mérőszámoktól.

## Transzformer-alapú és újabb megközelítések

A konvolúciós neurális hálózatok sokáig dominálták a képszegmentációt, de a vision transformer architektúrák megjelenésével új megközelítések váltak elérhetővé. A transzformerek egyik fő előnye, hogy a self-attention mechanizmus segítségével távoli képi régiók közötti kapcsolatokat is képesek közvetlenül modellezni.

Ez potenciálisan előnyös lehet hisztopatológiai képeken, ahol a sejtek lokális megjelenése mellett a környező szöveti kontextus is informatív lehet.

Az egyik ilyen irány a CellViT, amely transzformer-alapú reprezentációt használ sejtmagok instance szegmentációjára és osztályozására [21]. A módszer azt mutatja, hogy a nagy előtanított vizuális modellekből származó reprezentációk a sejtszintű hisztopatológiai elemzésben is felhasználhatók.

A transzformer-modellek potenciális előnye a nagyobb receptív mező és a globálisabb kontextus. Ugyanakkor gyakran nagyobb memória- és számítási igénnyel rendelkeznek, és a teljesítményük erősebben függhet az előtanítástól.

Ezeket a módszereket ezért nem feltétlenül célszerű kizárólag pontosság alapján összehasonlítani a kisebb CNN-modellekkel. Egy diplomamunka szempontjából különösen érdekes lehet annak elemzése, hogy a teljesítménynyereség arányban áll-e a megnövekedett számítási költséggel.

## Foundation modellek és általános szegmentációs modellek

Az utóbbi években egyre nagyobb figyelmet kaptak a nagy mennyiségű és változatos adaton előtanított foundation modellek. Ezek célja, hogy egyetlen specifikus feladat helyett általános vizuális reprezentációt vagy szegmentációs képességet tanuljanak.

A Segment Anything Model, röviden SAM, egy nagyméretű általános képszegmentációs modell, amely pont-, doboz- vagy maszkalapú prompt segítségével képes objektumokat szegmentálni [22]. Bár eredetileg természetes képekre készült, több kutatás vizsgálta orvosi és mikroszkópos feladatokra történő adaptálását.

Hisztopatológiai képeken azonban az általános modellek közvetlen zero-shot alkalmazása nem feltétlenül optimális. A sejtmagok mérete, száma és vizuális sűrűsége jelentősen eltér a természetes képek tipikus objektumaitól, ezért gyakran szükséges finomhangolás vagy specializált adaptáció.

A foundation modellek fő előnye az lehet, hogy csökkentik az adott feladathoz szükséges nagymennyiségű annotált adat iránti igényt, illetve könnyebben adaptálhatók új szövettípusokra. Ugyanakkor az erőforrásigényük és a rendszerkomplexitásuk nagyobb lehet.

A dolgozat gyakorlati részében ezért egy foundation model bevonása akkor lehet indokolt, ha jól definiálható benchmark és reprodukálható implementáció áll rendelkezésre. Ellenkező esetben a klasszikusabb modellekkel való korrekt összehasonlítás nehézkessé válhat.

## Előfeldolgozás és színnormalizálás

A neurális hálózatok teljesítményét jelentősen befolyásolja a bemeneti adatok előkészítése. H&E-festett képeknél az egyik legfontosabb tényező a színváltozékonyság.

A Macenko-féle színnormalizálás [16] a legelterjedtebb módszerek közé tartozik. A képeket optikai sűrűségi térbe alakítja, majd a domináns festékirányok becslésével igyekszik a különböző minták festési karakterisztikáját közös referenciához igazítani.

A normalizálás célja a tanító- és tesztadatok közötti színbeli különbségek csökkentése. Elméletileg ez segítheti a modell általánosíthatóságát, a gyakorlatban azonban hatása nem minden esetben pozitív.

Tellez és munkatársai vizsgálata szerint a színnormalizálás és az adataugmentáció hatása erősen függ a konkrét feladattól és tanítási stratégiától [4]. Bizonyos esetekben a megfelelő színaugmentáció nagyobb robusztusságot biztosíthat, mint a szigorú normalizálás.

A diplomamunka szempontjából ezért célszerű elkerülni azt a feltételezést, hogy egy meghatározott normalizálási módszer automatikusan javítja minden modell teljesítményét. Ehelyett a színnormalizálást vizsgálható pipeline-komponensként kell kezelni.

Egy kontrollált kísérlet például összehasonlíthatja ugyanazt a modellt:

nyers RGB képeken,

Macenko-normalizálás után,

színaugmentációval,

normalizálás és augmentáció kombinációjával.

Ez közvetlenül megmutathatja, hogy a preprocessing mennyiben járul hozzá a végső teljesítményhez.

## Adatbővítés

Az adataugmentáció mesterségesen növeli a tanítóadatok változatosságát. Hisztopatológiai képeken többféle geometriai és színbeli transzformáció alkalmazható.

A geometriai augmentációk közé tartozik a forgatás, tükrözés, véletlenszerű kivágás, skálázás és esetenként rugalmas deformáció. Ezek különösen jól indokolhatók sejtmagok esetén, mivel a sejtek orientációja általában nem hordoz olyan jelentést, mint például természetes képek objektumainál.

A színbeli augmentáció során módosítható a fényerő, kontraszt, telítettség vagy a H&E komponensek intenzitása. A cél az, hogy a modell ne egy adott laboratórium festési profilját tanulja meg, hanem robusztusabb vizuális jellemzőket használjon.

Az adatbővítés azonban túlzott mértékben alkalmazva olyan képeket is létrehozhat, amelyek már nem felelnek meg reális szövettani mintának. Ezért az augmentáció paramétereit biológiailag és vizuálisan is indokolható tartományban kell tartani.

## Utófeldolgozás

Az utófeldolgozás célja a modell nyers kimenetének végleges szegmentációs eredménnyé alakítása. A szükséges műveletek típusa jelentősen függ attól, hogy a modell szemantikus vagy instance-orientált kimenetet állít elő.

Egy egyszerű bináris modell esetében a nyers valószínűségi kimenetet általában küszöbérték segítségével bináris maszkká alakítják. Ezt követően kis objektumok eltávolítása, lyukak kitöltése, morfológiai simítás vagy connected components alapú objektumképzés alkalmazható.

Ha a bináris maszk több egymással érintkező sejtmagot egyetlen régióként tartalmaz, geometriai szétválasztásra lehet szükség. Ennek egyik gyakori megoldása a távolságtranszformáció és a watershed algoritmus kombinációja. A távolságtérképen az objektumok belső régióihoz lokális maximumok rendelhetők, amelyek markerpontként használhatók a watershed számára.

Fontos különbséget tenni a kizárólag a bináris maszkból számított geometriai utófeldolgozás és a modell által tanult geometriai reprezentáció felhasználása között. Az első esetben az objektumok szétválasztásához szükséges információt kizárólag a végső maszk geometriájából kell visszakövetkeztetni. A második esetben a modell már a tanítás során olyan strukturális információt becsülhet, például távolság-, irány- vagy határtérképet, amely közvetlenül támogatja az instance-ok elkülönítését.

A HoVer-Net például prediktált horizontális és vertikális térképekből képez az objektumhatárok szétválasztását segítő információt [5]. A StarDist esetében a hálózat által generált polygon-javaslatok közül non-maximum suppression választja ki a végső objektumokat [6]. A Cellpose tanult vektormező segítségével csoportosítja az egy objektumhoz tartozó pixeleket [7].

A dolgozat szempontjából különösen fontos a bináris U-Net és a distance-map kimenettel kiegészített U-Net utófeldolgozásának elkülönítése. A bináris U-Net esetében az instance-ok egyszerű connected components alapú megközelítéssel képezhetők, míg a distance-map-alapú modell esetében a tanult geometriai információ watershed algoritmussal használható fel az érintkező objektumok szétválasztására.

Az utófeldolgozás a teljes pipeline önálló komponensének tekintendő, mivel azonos modell eltérő postprocessing mellett jelentősen eltérő instance eredményt adhat. Emiatt a modell és a teljes pipeline fogalmát az összehasonlítás során egyértelműen el kell különíteni.

## Nyilvánosan hozzáférhető sejtmag-szegmentációs adathalmazok

A sejtmag-szegmentációs módszerek korrekt összehasonlításának egyik alapvető feltétele a megfelelő benchmark adathalmaz kiválasztása. A szakirodalomban több olyan nyilvánosan hozzáférhető H&E-festett histopatológiai adathalmaz található, amely pixel- vagy instance-szintű sejtmag-annotációkat biztosít.

Az adathalmazok jelentősen eltérnek méretükben, a reprezentált szövettípusok számában, az annotáció formátumában, a sejttípus-címkék meglétében, valamint a hivatalos train/validation/test felosztásban. Emiatt az adathalmaz kiválasztása nem pusztán technikai kérdés, hanem közvetlenül befolyásolja a modellek taníthatóságát és az eredmények értelmezhetőségét.

### MoNuSeg

A Multi-Organ Nuclei Segmentation, vagyis MoNuSeg adathalmaz különböző szervekből származó H&E-festett képrégiókat és részletes sejtmag-annotációkat tartalmaz [10].

Az adathalmaz jelentősége, hogy több szövettípust reprezentál, ezért alkalmas a több szervből származó mintákon történő sejtmag-szegmentáció vizsgálatára. Instance annotációkat biztosít, így objektumszintű metrikák alkalmazására is alkalmas.

Méretét tekintve ugyanakkor lényegesen kisebb több későbbi adathalmaznál, ezért nagyobb modellek tanítására vagy széles körű általánosíthatósági vizsgálatokra önmagában korlátozott lehet.

### PanNuke

A PanNuke egy nagyméretű, több szervtípust tartalmazó pan-cancer histológiai adathalmaz [23]. Az adathalmaz 19 különböző szövettípusból tartalmaz képrégiókat és több százezer annotált sejtmagot.

A PanNuke nemcsak instance szegmentációs maszkokat, hanem sejttípus-címkéket is biztosít. Ez lehetővé teszi a szegmentáció és a sejtmagklasszifikáció együttes vizsgálatát.

A szövettípusok és sejtkategóriák nagyobb változatossága miatt a PanNuke alkalmas általánosabb nuclei segmentation modellek tanítására és értékelésére. Ugyanakkor ez a változatosság összetettebb tanulási problémát is jelent.

### CoNSeP

A CoNSeP adathalmaz colorectalis histológiai képeket tartalmaz, és a sejtmagok instance szegmentációja mellett sejttípus-információt is biztosít [5].

Az adathalmaz a HoVer-Net fejlesztése kapcsán vált széles körben alkalmazott benchmarkká. Előnye a részletes instance annotáció és a sejttípus-címkézés, ugyanakkor egyetlen szövettípusra koncentrál, ezért önmagában nem alkalmas pan-organ általánosíthatóság vizsgálatára.

### Lizard

A Lizard egy nagyméretű colorectalis histológiai adathalmaz, amely közel félmillió annotált sejtmagot tartalmaz [24].

Az adathalmaz kifejezetten alkalmas nagy léptékű instance szegmentációs és sejtmagklasszifikációs kísérletekre. A nagyszámú annotáció lehetővé teszi összetettebb modellek tanítását, de a teljesítménykülönbségek megbízhatóságát a minták függetlensége és az adatfelosztás is befolyásolja.

A Lizard ugyanakkor elsősorban colorectalis szövetre koncentrál, ezért más szervtípusokon történő generalizáció vizsgálatához további adathalmazok bevonása szükséges. A sok annotált objektum nem jelent ugyanennyi független betegmintát; a statisztikai bizonyosságot az adatok csoportos szerkezete is korlátozza.

### MoNuSAC

A MoNuSAC több szervből származó H&E-festett histológiai képeken biztosít sejtmag-szintű szegmentációs és klasszifikációs annotációkat. Az adathalmaz a MoNuSAC2020 challenge keretében vált széles körben használt benchmarkká [31].

A dataset több sejttípust és több szervet reprezentál, ezért alkalmas a nuclei segmentation és classification módszerek multi-organ környezetben történő vizsgálatára. A több szövettípus miatt különösen hasznos lehet az általánosíthatósági és cross-dataset kísérletekben.

A MoNuSAC fájlstruktúrája beteg- vagy slide-azonosítók szerint szervezhető, ezért az adatszeparáció során fontos, hogy az ugyanazon mintából származó képrégiók ne kerüljenek különböző train és evaluation csoportokba.

### CPM17

A CPM17 a MICCAI 2017 Digital Pathology challenge sejtmag-szegmentációs feladatához kapcsolódó H&E-festett képi adathalmaz. A kihívás közös adatokkal és értékelési kerettel vizsgálta a digitális mikroszkópos képek szegmentációját és osztályozását [32].

Méretét tekintve kisebb a PanNuke vagy Lizard adathalmaznál, ugyanakkor eltérő adatforrásként értékes lehet reprodukciós és általánosíthatósági vizsgálatokban. A dolgozatban a CPM17 elsősorban azért releváns, mert növeli a támogatott adatforrások változatosságát, és lehetővé teszi annak vizsgálatát, hogy azonos pipeline eltérő szövettani adatbázisokon mennyire stabilan működik.


### NuCLS

A NuCLS emlőrákos histológiai képek sejtmag-szintű detektálásához, klasszifikációjához és részben szegmentációjához biztosít nagymennyiségű annotációt [25].

Az adathalmaz egyik fontos hozzájárulása az annotációs folyamat skálázhatóságának vizsgálata, mivel szakértői és crowdsourcing jellegű címkézési megközelítéseket is alkalmaz.

A NuCLS ebben a dolgozatban szakirodalmi példa, és nem része a jelenlegi hét adathalmazból álló kötelező benchmarkkészletnek. Bemutatása nem jelent megvalósított parser- vagy benchmarktámogatást.

### NuInsSeg

A NuInsSeg több különböző szövettípuson biztosít teljes instance szintű sejtmag-annotációkat, és kifejezetten a nuclei instance segmentation modellek tanítását és értékelését támogatja [26].

A több szövettípust tartalmazó felépítés miatt alkalmas lehet generalizációs vizsgálatokra, és jól kiegészíti az egyetlen szervre koncentráló adathalmazokat.

A dolgozat gyakorlati részében a felsorolt nyilvános adatforrások közül több dataset egységes feldolgozási keretrendszerbe kerül. A különböző adathalmazok együttes felhasználására létrehozott saját kompozit AllDatasets azonban nem önálló nyilvános benchmark, hanem a megvalósított rendszer része, ezért annak részletes bemutatása a módszertani és megvalósítási fejezetben történik.

## Értékelési metrikák

A szegmentációs módszerek összehasonlításának egyik legfontosabb kérdése, hogy milyen mérőszámok alapján történik az értékelés. A szemantikus és instance szegmentáció eltérő hibákat reprezentál, ezért egyetlen metrika nem elegendő a teljesítmény megfelelő jellemzésére.

Dice-együttható

A Dice-együttható két halmaz átfedését méri:

Dice = 2|P ∩ G| / (|P| + |G|).

Itt P a prediktált, G pedig a referencia-előtér képponthalmaza.

A Dice értéke 0 és 1 között változik, ahol az 1 tökéletes egyezést jelent. Pixelalapú bináris szegmentáció esetén jól használható, ugyanakkor nem különbözteti meg, hogy több sejtmag egyetlen objektummá olvadt-e össze.

Intersection over Union

Az Intersection over Union, vagy Jaccard-index:

IoU = |P ∩ G| / |P ∪ G|.

A Dice-hoz hasonlóan területi átfedést mér, de eltérő skálán. Szemantikus szegmentáció esetén jól használható, ugyanakkor az instance-szétválasztási hibákra önmagában nem érzékeny.

Aggregated Jaccard Index

Az Aggregated Jaccard Index, röviden AJI, kifejezetten instance szegmentáció értékelésére használható [10].

A referenciaobjektumokat és a prediktált objektumokat párosítja, majd az összes objektumra aggregált metszet-unió arányt számít. Emiatt érzékenyebb az összeolvadási és túlszegmentálási hibákra, mint a klasszikus pixelalapú IoU.

Panoptic Quality

A Panoptic Quality, röviden PQ, egyesíti az objektumdetektálás és a szegmentáció minőségét [18]:

PQ = DQ · SQ.

Itt DQ a Detection Quality, SQ pedig a Segmentation Quality. A szorzat egyazon értékelt mintára és párosításra érvényes; külön átlagolt komponensekre általában nem vihető át.

A Segmentation Quality (SQ) az egymáshoz rendelt referencia- és prediktált instance-ok maszkminőségét jellemzi. A Detection Quality (DQ) azt méri, hogy a rendszer milyen megbízhatóan találja meg az egyedi objektumokat.

A DQ értékeléséhez a predikált és referenciaobjektumok egymáshoz rendelése alapján meghatározható:

TP (True Positive): helyesen detektált objektum;

FP (False Positive): tévesen detektált objektum;

FN (False Negative): kihagyott referenciaobjektum.

A PQ komponensekre bontása különösen fontos, mert lehetővé teszi annak megállapítását, hogy egy pipeline gyengébb teljesítményét elsősorban pontatlan objektumhatárok vagy inkább hibás objektumdetektálás okozza.

Precision, Recall és F1

Az objektumszintű TP, FP és FN értékekből precision és recall számítható:

Precision = TP / (TP + FP), recall = TP / (TP + FN).

Az F1-score ezek harmonikus átlaga:

F1 = 2 · precision · recall / (precision + recall).

Ezek a mérőszámok az instance detektálási teljesítmény értelmezését támogatják. A nulla nevezőjű esetek kezelését, az objektumpárosítás szabályát és az összesítés módját külön rögzíteni kell. A jelenlegi rendszerben a precision, recall és F1 képezhető származtatott mutató, nem mindhárom automatikusan mentett alapmetrika.

Küszöbérték kiválasztása

A valószínűségi kimenetet előállító szegmentációs modellek esetében a végső bináris maszk egy küszöbérték alkalmazásával áll elő. Gyakori alapérték a 0,5, ugyanakkor különböző modellek kimeneti valószínűségei eltérően kalibráltak lehetnek.

Emiatt a küszöbérték maga is a pipeline egyik paraméterének tekintendő. A korrekt összehasonlításhoz a threshold kiválasztását azonos szabály szerint kell elvégezni, és a teszthalmazt nem szabad felhasználni a küszöb optimalizálására.

A megvalósított rendszer adaptív threshold search eljárást alkalmaz, amely egy előre meghatározott értékelési célfüggvény alapján választja ki a megfelelő küszöböt, majd ezzel számítja ki a végső metrikákat. A jelenlegi implementációban a kiválasztás mean Dice alapján történik.

Pontosságon túli mérőszámok

A szegmentációs pontosság mellett a pipeline gyakorlati használhatósága szempontjából további jellemzők is mérhetők:

inferenciaidő;

teljes dataset feldolgozási ideje;

GPU-memória csúcshasználata;

modellparaméterek száma;

modellfájl mérete;

preprocessing és postprocessing futási ideje.

Ezek lehetővé teszik, hogy a modellek összehasonlítása ne kizárólag a pontosság alapján történjen, hanem a számítási költséget is figyelembe vegye.

## A módszerek közvetlen összehasonlíthatóságának problémája

A szakirodalomban közölt eredmények közvetlen összevetése gyakran félrevezető.

Két modell ugyanazt a metrikát közölheti, de eltérő:

teszthalmazt,

adatszeparációt,

képfelbontást,

színnormalizálást,

augmentációt,

előtanítást,

postprocessinget,

vagy objektumillesztési szabályt alkalmazhat.

Emiatt az egyik publikációban közölt 0,85-ös Dice és egy másikban közölt 0,87-es Dice nem feltétlenül jelenti azt, hogy a második módszer jobb.

Még azonos adathalmaz használata esetén is előfordulhat, hogy eltérő train–validation–test felosztás vagy eltérő patch-generálási stratégia miatt a mérési eredmények nem teljesen összehasonlíthatók.

A reprodukálhatóság szempontjából az is fontos, hogy rendelkezésre áll-e:

a forráskód;

a pontos konfiguráció;

a tanított súlyok;

a preprocessing implementációja;

a postprocessing paraméterei;

a használt adatfelosztás.

A korábbi vizsgálatok rámutattak arra, hogy a digitális patológiai algoritmusok reprodukálhatósága jelentősen függ a teljes futtatási környezet dokumentálásától [8].

Ez közvetlenül indokolja egy közös összehasonlító keretrendszer kialakítását.

## Reprezentatív pipeline-ok összehasonlítása

A szakirodalmi áttekintés alapján nem célszerű kizárólag egymáshoz nagyon hasonló architektúrákat összehasonlítani. Informatívabb olyan baseline pipeline-ok kiválasztása, amelyek eltérő szegmentációs és objektumreprezentációs megközelítéseket képviselnek.

A gyakorlati vizsgálat kiindulási pontját egy klasszikus bináris U-Net és annak distance-map predikcióval kiegészített változata alkotja. Az első pipeline szemantikus sejtmagmaszkot állít elő, amelyből egyszerű connected components eljárással képezhetők egyedi objektumok. Ez a megoldás jól reprodukálható baseline-t biztosít, ugyanakkor az egymással érintkező sejtmagok esetén alulszegmentálás fordulhat elő.

A második pipeline ugyanazon U-Net-alapú szemléletet egészíti ki távolságtérkép-becsléssel. A tanult distance mapből markerpontok határozhatók meg, amelyek watershed algoritmussal használhatók instance maszk kialakítására. A két U-Net pipeline összehasonlítása így közvetlenül vizsgálhatóvá teszi, hogy az explicit módon tanult geometriai információ milyen előnyt biztosít a kizárólag bináris szemantikus kimenethez képest.

A további benchmarkban olyan eltérő megközelítések bevonása indokolt, mint a StarDist [6], a HoVer-Net [5], a Cellpose [7] és a CellViT [21]. Ezek eltérő módon kezelik az egyedi objektumok reprezentációját.

| Pipeline | Feladattípus | Fő elv |
| --- | --- | --- |
| U-Net | semantic | bináris encoder–decoder szegmentáció |
| DistanceMapUNet | semantic + instance | bináris maszk + tanult distance map + watershed |
| StarDist | instance | csillagkonvex objektumreprezentáció |
| HoVer-Net | instance + classification | horizontális és vertikális távolságtérképek |
| Cellpose | instance | tanult flow/vector field |
| CellViT | instance + classification | transzformer-alapú sejtmag-reprezentáció |

A hat pipeline együttes vizsgálata lehetővé teszi a szemantikus, tanult geometriai, polygon-alapú, vektormező-alapú és transzformer-alapú megközelítések összevetését.

A benchmark célja nem pusztán annak meghatározása, hogy melyik modell éri el a legmagasabb pontossági értéket. A teljesítményt az instance-szétválasztási képesség, a futási idő, az erőforrásigény és a különböző adathalmazokon mutatott stabilitás együttesen kell értelmezni.

## A szakirodalomból azonosítható kutatási rés

A jelenlegi szakirodalom alapján nem az látszik elsődleges problémának, hogy ne állna rendelkezésre elegendő sejtmag-szegmentációs módszer. Éppen ellenkezőleg: számos modell, objektumreprezentáció, adathalmaz, preprocessing stratégia és utófeldolgozási eljárás létezik.

A nehézség inkább az, hogy a publikált módszerek eredményei gyakran nem közvetlenül összehasonlíthatók.

A különbségeket többek között okozhatja:

az eltérő adatforrás;

az eltérő annotáció;

a különböző train/validation/test felosztás;

a képfelbontás;

a patch-generálási stratégia;

a preprocessing;

a postprocessing;

az eltérő metrikakészlet;

az eltérő threshold-stratégia;

a különböző számítási környezet.

Még azonos modellarchitektúra esetén is eltérő eredmények születhetnek, ha a pipeline más adat-előkészítést, veszteségfüggvényt vagy utófeldolgozást alkalmaz. Ez különösen problémás akkor, ha a publikált eredményeket közvetlenül rangsoroljuk anélkül, hogy a kísérleti protokoll különbségeit figyelembe vennénk.

A szakirodalomból azonosított összehasonlíthatósági probléma közvetlenül motiválta egy moduláris benchmark-keretrendszer kialakítását. A megvalósított rendszerben az adathalmaz-kezelés, az előfeldolgozás, a tanítás, a modell, az utófeldolgozás, az értékelés és az inferencia külön komponensként jelenik meg.

A konfigurációk és preprocesselt adathalmazok állapotának nyomon követésére manifest-alapú megoldás szolgál. Ez lehetővé teszi annak rögzítését, hogy egy adott kísérlet milyen forrásadatokon, milyen split, tiling és konfiguráció mellett készült. A futásokhoz tartozó konfigurációk és eredmények automatikusan mentésre kerülnek, így az összehasonlítás nem egymástól független implementációk, hanem közös mérési környezetben futtatott pipeline-ok között történhet.

A módszerek két szinten vizsgálhatók. Az első szint a teljes pipeline-ok összehasonlítása, amelyben minden rendszer a saját működéséhez szükséges preprocessing, modell és postprocessing kombinációval fut, de az értékelés közös szabályok alapján történik.

A második szint a komponensszintű, ablation jellegű összehasonlítás. Ebben egyes elemek kontrolláltan változtathatók, például:

preprocessing A kontra B;

normalizált kontra nem normalizált bemenet;

ugyanazon modell eltérő postprocessinggel;

bináris kimenet kontra distance-map kiegészítés;

különböző threshold-stratégiák;

eltérő loss függvények;

eltérő tiling beállítások.

Ez a megközelítés lehetővé teszi annak vizsgálatát, hogy a teljesítménykülönbség mely pipeline-komponensekből származik.

A dolgozat kutatási hozzájárulása ezért nem kizárólag egy új modell létrehozásában értelmezhető. A fő cél egy olyan reprodukálható mérési környezet kialakítása, amelyben különböző nuclei segmentation paradigmák egységesen vizsgálhatók, és amely alkalmas saját pipeline-változatok kontrollált értékelésére is.

## A fejezet összegzése

A sejtmag-szegmentáció fejlődése a klasszikus szín- és morfológiai módszerektől a mélytanulási szemantikus szegmentáción keresztül az instance szegmentáció és foundation modellek irányába haladt.

A klasszikus megközelítések előnye az egyszerűség és az alacsony számítási igény, de robusztusságuk általában korlátozott.

A U-Net és változatai stabil és jól reprodukálható baseline-t biztosítanak, ugyanakkor az érintkező sejtmagok elkülönítése külön kezelést igényel [9].

A StarDist geometriai reprezentációval [6], a HoVer-Net horizontális és vertikális távolságtérképekkel [5], a Cellpose pedig tanult vektormezőkkel [7] közelíti meg az instance szegmentáció problémáját.

Az újabb transzformer- és foundation modellek nagyobb általánosíthatóságot és előtanított reprezentációkat kínálhatnak, de ezek előnyeit a megnövekedett számítási igénnyel és rendszerkomplexitással együtt kell értékelni.

A szakirodalom alapján a különböző pipeline-ok összehasonlítása önmagában nem triviális. Az azonos modell eltérő preprocessing, postprocessing vagy adatkészlet mellett jelentősen eltérő teljesítményt mutathat.

Ezért a dolgozat következő fejezetének feladata egy olyan kísérleti módszertan meghatározása, amely világosan elkülöníti a rögzített és változó komponenseket, egységes tesztkörnyezetet alkalmaz, és nemcsak a szegmentáció pontosságát, hanem a számítási hatékonyságot és a reprodukálhatóságot is vizsgálja.

## Szerkesztési jegyzetek és aktualizálási terv

Az alábbi rész az import előtt létrehozott, új NucleoBench-irányhoz igazított szerkesztési terv. A fenti kéziratszöveg átdolgozásakor ezt kell felhasználni; nem része automatikusan a végleges dolgozati törzsszövegnek.

Ez a fájl a jelenlegi második fejezet alcímeit és azok elvárt érvelési szerepét rögzíti. A végleges szövegben minden történeti, orvosi és módszertani állításhoz elsődleges vagy megfelelő minőségű szakirodalmi forrás szükséges.

### Digitális patológia és whole-slide imaging

- Digitalizálási folyamat, WSI-méret és többszintű reprezentáció.
- Patch-alapú feldolgozás szükségessége.
- Klinikai és kutatási felhasználási környezet.

### A H&E-festés működése és képi jellemzői

- Hematoxilin és eozin szerepe.
- A sejtmagok megjelenése és a festési variabilitás.

### A sejtmagok morfológiai és diagnosztikai jelentősége

- Méret, alak, sűrűség és térbeli kapcsolatok.
- A szegmentáció mint későbbi mérési és klasszifikációs lépések alapja.

### A patológiai képek változékonyságának forrásai

- Labor, festés, scanner, fókusz, artefaktum, szövettípus és MPP.
- Domain shift és általánosíthatóság.

### A szegmentáció feladattípusai

- Bináris szemantikus szegmentáció.
- Instance szegmentáció.
- Detektálás és class-aware instance szegmentáció.
- A szükséges kimenetet a downstream feladat határozza meg.

### A sejtmag-szegmentáció fő mérnöki nehézségei

- Kis objektumok, érintkezés, osztályegyensúly, határbizonytalanság.
- Nagy képek, memóriaigény, tiling és border effect.
- Annotációs bizonytalanság.

### A sejtmag-szegmentáció módszertani irányai

A módszereket ne pusztán kronológiai listaként, hanem a használt objektumreprezentáció alapján rendezze a fejezet.

### Klasszikus képfeldolgozási módszerek

- Küszöbölés, morfológia, distance transform és watershed.
- Előnyök: értelmezhetőség, alacsony költség.
- Korlátok: festési és morfológiai variabilitás.

### A mélytanulás megjelenése a sejtmag-szegmentációban

- Reprezentációtanulás és end-to-end optimalizáció.
- Annotált adatok és compute igénye.

### U-Net-alapú szemantikus szegmentáció

- Encoder-decoder felépítés és skip connectionök.
- Szemantikus baseline szerepe.
- Érintkező objektumok instance-képzésének korlátja.

### Instance szegmentációs megközelítések

#### StarDist

- Csillagkonvex radial representation, object probability, polygon NMS.
- Alakfeltételezés és dekódolási költség.

#### HoVer-Net

- Nukleusz- és HV-ág, opcionális típuskimenet.
- Érintkező magok szétválasztása.

#### Cellpose

- Flow/vector-field reprezentáció és dynamics-alapú rekonstrukció.
- Generalista modellként való értelmezés.

### Detektálás és szegmentáció együttes kezelése

- Kétlépcsős és proposal-alapú módszerek.
- Detektálási hibák továbbterjedése és sűrű objektumok problémája.

### Transzformer-alapú és újabb megközelítések

- Vision transformer és hosszú távú kontextus.
- CellViT mint patológiai példa.
- Pontosság és erőforrásigény együttes értelmezése.

### Foundation modellek és általános szegmentációs modellek

- Előtanítás, promptolás és adaptáció.
- A természetes képek és a sűrű mikroszkópos objektumok eltérése.

### Előfeldolgozás és színnormalizálás

- RGB-normalizáció, stain normalization és MPP-kezelés.
- A normalizálás kontrollált komponens, nem automatikusan előnyös lépés.

### Adatbővítés

- Geometriai és színaugmentáció.
- Biológiailag reális paramétertartomány.

### Utófeldolgozás

- Threshold, kis objektumok eltávolítása, connected components és watershed.
- Modellnatív decoderek: StarDist polygon NMS, HV- és flow-alapú rekonstrukció.
- Az utófeldolgozás az értékelt pipeline része.

### Nyilvánosan hozzáférhető sejtmag-szegmentációs adathalmazok

Minden adathalmaznál rögzítendő: képszám, szövettípus, annotáció, split, MPP, képméret, osztályok és licenc.

#### MoNuSeg

#### PanNuke

#### CoNSeP

#### Lizard

#### MoNuSAC

#### CPM17

#### NuCLS

A NuCLS kizárólag szakirodalmi összehasonlításként szerepel; nem része a jelenlegi kötelező benchmarkkészletnek.

#### NuInsSeg

### Értékelési metrikák

- Dice és IoU szemantikus kimenetre.
- AJI, PQ, DQ és SQ instance eredményre.
- Precision, recall és F1 objektumdetektálási nézetben.
- Futásidő, throughput, VRAM, paraméterszám és modellméret.
- Metrikadefiníciók és matching policy pontos rögzítése.

### A módszerek közvetlen összehasonlíthatóságának problémája

- Eltérő dataset, split, preprocessing, framework és metrika.
- A publikált számok közvetlen rangsorolásának veszélye.
- A közös benchmark indoklása.

### Reprezentatív pipeline-ok összehasonlítása

A hat modellcsalád eltérő paradigmákat képvisel; a fejezet itt vezesse át az olvasót a NucleoBench modellközpontú benchmarkjához.

### A szakirodalomból azonosítható kutatási rés

A kutatási rés az eltérő reprezentációk ellenőrzött, közös protokollú összehasonlítása, valamint a mérési eredmények feladatspecifikus pipeline-választássá és reprodukálható release-szé alakítása.

### A fejezet összegzése

Foglalja össze, miért szükséges többféle modellnatív pipeline, közös artifact- és mérési szerződés, valamint többdimenziós értékelés.

### Kapcsolódó belső források

- [StarDist integrációs jegyzet](../research/stardist_notes.md)
- [CellViT integrációs jegyzet](../research/cellvit_notes.md)
