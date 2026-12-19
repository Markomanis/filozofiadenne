# -*- coding: utf-8 -*-
"""
Ťahák k prednáške „Existencializmus: Všetko na jednom mieste“.

HTML -> PDF cez headless Edge (rovnaký postup ako pri ťahákoch Stoicizmus a Denník).
Spustenie (z koreňa projektu):
    python tahaky-zdroj/build_existencializmus.py

Potrebuje: Python 3, balík `qrcode` (QR kód na poslednej strane), Microsoft Edge.
Ak chceš zmeniť odkaz na video, uprav VIDEO_URL nižšie a spusti skript znova.
"""
import html
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_HTML = os.path.join(os.path.dirname(__file__), "tahak-existencializmus.html")
OUT_PDF = os.path.join(ROOT, "pdf", "FilozofiaDenne_Prednaska_Existencializmus.pdf")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# Odkaz na YouTube video prednášky. Kým nie je známy, ťahák odkazuje na stránku Prednášky.
VIDEO_URL = "youtube.com/watch?v=oAW5NjxevIA"
VIDEO_SHOWN = VIDEO_URL or "filozofiadenne.sk/prednasky.html"
VIDEO_HREF = ("https://www." + VIDEO_URL) if VIDEO_URL else "https://filozofiadenne.sk/prednasky.html"

SHORT = "Existencializmus"
FULL = "Existencializmus: Všetko na jednom mieste"
PIGEON = "../images/holub-kruh.png"
STAR = '<span class="star">★</span>'


def e(s):
    return html.escape(s, quote=False)


# ---------------------------------------------------------------- QR kód
def qr_svg(data):
    try:
        import qrcode
    except ImportError:
        sys.path.insert(0, os.environ.get("QR_LIB", ""))
        import qrcode
    q = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(data)
    q.make(fit=True)
    m = q.get_matrix()
    n = len(m)
    parts = []
    for y, row in enumerate(m):
        for x, v in enumerate(row):
            if v:
                parts.append(f"M{x} {y}h1v1h-1z")
    return (f'<svg viewBox="0 0 {n} {n}" xmlns="http://www.w3.org/2000/svg" shape-rendering="crispEdges">'
            f'<path d="{"".join(parts)}" fill="#111"/></svg>')


# ---------------------------------------------------------------- jazubaty okraj hlavičky
def edge_svg():
    import random
    rnd = random.Random(7)
    w, h = 210, 9
    x = 0.0
    pts = [f"M0 0 L0 {h*0.55:.2f}"]
    while x < w:
        step = rnd.uniform(9, 17)
        peak = rnd.uniform(0.15, 0.95) * h
        x2 = min(w, x + step)
        pts.append(f"L{x + step*0.5:.2f} {peak:.2f}")
        pts.append(f"L{x2:.2f} {rnd.uniform(0.45, 0.8)*h:.2f}")
        x = x2
    pts.append(f"L{w} 0 Z")
    return (f'<svg class="edge" viewBox="0 0 {w} {h}" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">'
            f'<path d="{" ".join(pts)}" fill="#161616"/></svg>')


EDGE_SVG = edge_svg()


# ---------------------------------------------------------------- stavebné kocky
def table(headers, rows, cls="", widths=None):
    out = [f'<table class="t {cls}">']
    if widths:
        out.append("<colgroup>" + "".join(f'<col style="width:{w}">' for w in widths) + "</colgroup>")
    out.append("<thead><tr>" + "".join(f"<th>{h}</th>" for h in headers) + "</tr></thead><tbody>")
    z = 0
    for r in rows:
        if isinstance(r, str):
            out.append(f'<tr class="grp"><td colspan="{len(headers)}">{r}</td></tr>')
            z = 0
            continue
        z += 1
        cells = []
        for i, c in enumerate(r):
            cells.append(f"<td>{c}</td>")
        out.append(f'<tr class="{"z" if z % 2 == 0 else ""}">' + "".join(cells) + "</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def lit(title, sub, desc):
    return (f'<div class="lit"><div class="lt"><b>{title}</b>{(" " + sub) if sub else ""}</div>'
            f'<div class="ld">{desc}</div></div>')


PAGES = []


def page(label, title, body):
    PAGES.append(("inner", label, title, body))


def cover():
    return f"""
<section class="page cover">
  <div class="c-pigeon"><img src="{PIGEON}" alt=""></div>
  <div class="c-logo">FilozofiaDenne</div>
  <div class="c-main">
    <div class="c-title">Existencializmus</div>
    <div class="c-sub">Všetko na jednom mieste</div>
    <div class="c-rule"></div>
    <p class="c-desc">Ťahák a študijný sprievodca k prednáške: slovníček pojmov, osoby a časová os,
    hlavné hlasy, príklady z prednášky, odporúčaná literatúra a otázky na zamyslenie.</p>
    <div class="c-vl">V I D E O&nbsp;&nbsp;&nbsp;P R E D N Á Š K A</div>
    <div class="c-link"><a href="{VIDEO_HREF}">{VIDEO_SHOWN}</a></div>
  </div>
  <div class="c-sign">Marko Marciano</div>
  <div class="c-role">F I L O Z O F &nbsp;·&nbsp; F I L O Z O F I A D E N N E</div>
  <div class="c-url">www.filozofiadenne.sk</div>
  <div class="c-bar"></div>
</section>"""


def closing():
    return f"""
<section class="page closing">
  <div class="e-pigeon"><img src="{PIGEON}" alt=""></div>
  <div class="e-logo">FilozofiaDenne</div>
  <div class="e-tag">N E Z Á V I S L Ý &nbsp; F I L O Z O F I C K Ý &nbsp; P R O J E K T &nbsp; N A &nbsp; S L O V E N S K U</div>
  <div class="e-body">
    <p>Pravidelné videá, články a príspevky.<br>
    Každý mesiac <b>Filozofický mesačník</b> s ručnými ilustráciami na <b>www.filozofiadenne.sk</b>.<br>
    Všetko je navždy zadarmo, bez reklám, poplatkov a spoluprác.</p>
    <p>Ak sa ti projekt páči, môžeš ho dobrovoľne podporiť ľubovoľnou sumou na náš bankový účet<br>
    alebo vstupom do <b>Filozofického zväzu</b> symbolickou sumou 5&nbsp;€ mesačne.</p>
  </div>
  <div class="e-qr">{qr_svg("https://www.filozofiadenne.sk/zvaz")}</div>
  <div class="e-qrcap"><b>Filozofický zväz</b><br>www.filozofiadenne.sk/zvaz</div>
  <div class="e-sign">Marko Marciano</div>
  <div class="e-role">F I L O Z O F &nbsp;·&nbsp; A U T O R &nbsp; P R O J E K T U &nbsp; F I L O Z O F I A D E N N E</div>
  <div class="e-note">Ťahák je študijná pomôcka k prednáške <i>{FULL}</i> a nenahrádza primárne texty. Dátumy sú približné.<br>
  Video prednáška: <a href="{VIDEO_HREF}">{VIDEO_SHOWN}</a><br>
  Vedomostiam a kritickému vzťahu k pravde, zdar.</div>
  <div class="c-bar"></div>
</section>"""


# =====================================================================  OBSAH
# ---- 2. Existencializmus na jednej strane
page(f"ŤAHÁK · {SHORT.upper()}", "Existencializmus na jednej strane", f"""
<p class="lead">Existencializmus nie je jedna škola s jednotným učením. V <b>užšom zmysle</b> je to filozofické a
literárne hnutie, ktoré sa dostalo do centra pozornosti vo Francúzsku v štyridsiatych a päťdesiatych rokoch
20. storočia (Jean-Paul Sartre, Simone de Beauvoir). V <b>širšom zmysle</b> týmto slovom spätne označujeme príbuzné
spôsoby uvažovania o ľudskej existencii, od Kierkegaarda po Dostojevského a Nietzscheho. Spája ich otázka, čo pre
konkrétneho človeka znamená žiť vlastný život, keď sa musí rozhodnúť, nemá istotu, ako to dopadne, a svojím
rozhodnutím sa sám mení.</p>

<div class="callout red">
<b>Tento ťahák patrí k video prednáške <i>{FULL}</i>.</b><br>
Pozri ju na YouTube: <a href="{VIDEO_HREF}">{VIDEO_SHOWN}</a>. Ťahák ti poslúži počas prednášky aj po nej,
pri samostatnom čítaní existencialistov.
</div>

<h2>Štyri otázky, okolo ktorých sa všetko točí <small>(autori sa v odpovediach rozchádzajú)</small></h2>
<div class="cards c2">
  <div class="card"><div class="k">DANÉ</div><div class="h">Fakticita</div>
    <div class="d">Kde, kedy a ako sme sa narodili, nevolíme. Sme „vrhnutí“ do sveta. <i>(Heidegger)</i></div></div>
  <div class="card"><div class="k">VOĽBA</div><div class="h">Sloboda a projekt</div>
    <div class="d">V rámci toho, čo je dané, si sami určujeme, čo budeme robiť a kým budeme. <i>(Sartre)</i></div></div>
  <div class="card"><div class="k">SVET MLČÍ</div><div class="h">Absurdno</div>
    <div class="d">Túžba po zmysle naráža na ticho sveta. Čo robiť potom? <i>(Camus)</i></div></div>
  <div class="card dark"><div class="k">DRUHÍ</div><div class="h">Dvojznačnosť</div>
    <div class="d">Chcieť vlastnú slobodu znamená chcieť aj slobodu druhých. <i>(Beauvoir)</i></div></div>
</div>

<h2>Päť téz, ktoré treba vedieť</h2>
<ol class="theses">
<li><b>Existencia predchádza esenciu.</b> Človek nemá vopred danú podstatu ani funkciu (na rozdiel od Aristotela).
Čím bude, určuje svojimi voľbami.</li>
<li><b>Sloboda je radikálna a nesie zodpovednosť.</b> „Človek je odsúdený na slobodu“ (Sartre). Ani rozhodnutie
nerozhodnúť sa nie je únikom.</li>
<li><b>Sme vrhnutí do sveta.</b> Miesto, čas a okolnosti narodenia nevolíme (fakticita). Sloboda sa odohráva
v týchto hraniciach.</li>
<li><b>Svet mlčí.</b> Z napätia medzi túžbou po zmysle a mlčaním sveta vzniká absurdno (Camus). Zmysel nie je daný,
dávame ho my.</li>
<li><b>Sloboda nie je súkromná vec.</b> Naše možnosti závisia od materiálnych a spoločenských podmienok a naše
voľby druhým možnosti otvárajú alebo uzatvárajú (Beauvoir).</li>
</ol>

<div class="callout red">
<b>Pozor na nálepku.</b> Camus v rozhovore z 15. novembra 1945 (<i>Les Nouvelles littéraires</i>) odpovedal:
„Nie, nie som existencialista.“ Heidegger sa v <i>Liste o humanizme</i> od Sartrovej podoby existencializmu výslovne
dištancoval. Slovo „existencialista“ preto používaj opatrne.
</div>

<div class="callout ink">
<b>Napätie, o ktorom stojí za to premýšľať:</b> ak mi nič zvonka nehovorí, kým mám byť, odkiaľ beriem meradlo svojich
rozhodnutí? A ak ho nemám, čo mi bráni robiť čokoľvek? („Ak Boh neexistuje, všetko je dovolené,“ hovorí Ivan
Karamazov.)
</div>
""")

# ---- 3. Osoby a časová os
page(f"ŤAHÁK · {SHORT.upper()}", "Osoby a časová os", f"""
<p class="note">Slovo „existencializmus“ vzniká až spätne. Kierkegaard, Dostojevskij aj Nietzsche zomreli skôr, než sa
hnutie sformovalo, preto ich v prednáške voláme <b>predchodcami</b>: otvorili dvere, ale cez prah neprešli.</p>
{table(["OSOBA", "ROKY", "PREČO JE DÔLEŽITÁ"], [
"PREDCHODCOVIA",
["<b>Søren Kierkegaard</b>", "1813–1855", "Pýta sa, čo znamená stať sa sebou samým. Môžeš bezchybne vysvetliť kresťanské učenie, ale si ochotný aj podľa neho žiť? Vzťah jednotlivca k Bohu je pre neho zásadný. Nie je ateista ako Sartre."],
["<b>Fiodor M. Dostojevskij</b>", "1821–1881", "<i>Zápisky z podzemia</i> (1864): človek koná proti vlastnému záujmu, aby si dokázal, že rozhoduje sám, a stane sa zajatcom svojho vzdoru. V <i>Bratoch Karamazovovcoch</i> zaznie: „Ak Boh neexistuje, všetko je dovolené.“"],
["<b>Friedrich Nietzsche</b>", "1844–1900", "Smrť Boha otvára otázku, odkiaľ majú hodnoty záväznosť. Cez dvere existencializmu podľa prednášky celkom neprešiel: otvorené zostáva, či k človeku patrí nejaká podstata."],
"MOST",
["<b>Martin Heidegger</b>", "1889–1976", "<i>Bytie a čas</i> (1927): sme vrhnutí do sveta, žijeme s druhými a vieme o svojej konečnosti. Odtiaľ pochádza veľká časť Sartrovho slovníka. Od Sartra sa dištancoval. Podporoval nacizmus."],
"FRANCÚZSKE HNUTIE",
["<b>Jean-Paul Sartre</b>", "1905–1980", "„Existencia predchádza esenciu.“ Radikálna sloboda, projekt, zlá viera. Prednáška <i>Existencializmus je humanizmus</i> (1945)."],
["<b>Simone de Beauvoir</b>", "1908–1986", "<i>Etika dvojznačnosti</i> (1947), <i>Druhé pohlavie</i> (1949). Sloboda v konkrétnych materiálnych a spoločenských podmienkach, sloboda svoja aj druhých."],
["<b>Albert Camus</b>", "1913–1960", "<i>Cudzinec</i> a <i>Mýtus o Sizyfovi</i> (1942), <i>Človek revoltujúci</i> (1951). Absurdno, vzbura, život bez odvolania. Nobelova cena za literatúru 1957. Označenie existencialista odmietal."],
"ĎALŠIE MENÁ Z PREDNÁŠKY",
["<b>Aristoteles</b>", "384–322 pred n. l.", "Protipól: človek má funkciu (rozumová činnosť) a podľa toho, ako ju plní, sa meria jeho znamenitosť."],
["<b>Karl Popper</b>", "1902–1994", "V <i>Otvorenej spoločnosti a jej nepriateľoch</i> (1945) kritizuje nejasné písanie, vrátane Heideggera. Jasnosť je podľa neho morálna povinnosť intelektuálov."],
["<b>Saul Bellow</b>", "1915–2005", "Americký spisovateľ, Nobelova cena 1976. Novela <i>Seize the Day</i> (1956). Nie je existencialista, ale rieši príbuzné otázky."],
["<b>Charles Taylor</b>", "nar. 1931", "Kanadský filozof: človek je bytosť, ktorá interpretuje samu seba."],
], widths=["27%", "17%", "56%"])}
""")

# ---- 4. Slovník I
page(f"ŤAHÁK · {SHORT.upper()}", "Slovníček pojmov I.: Sartre a Heidegger", f"""
<p class="note">{STAR} = pojem alebo výklad navyše, ktorý v prednáške nezaznel alebo zaznel bez vysvetlenia.
Originály sú francúzske (Sartre, Camus, Beauvoir) a nemecké (Heidegger).</p>
{table(["POJEM", "ORIGINÁL", "VYSVETLENIE"], [
"ZÁKLADNÁ DVOJICA",
["<b>existencia a esencia</b>", "<i>lat. existentia, essentia</i>", "Existencia: že človek jestvuje, že sa ocitol vo svete. Esencia: čo človek je, jeho podstata a funkcia. Podľa Aristotela esencia (rozum) určuje, ako žiť dobre."],
["<b>existencia predchádza esenciu</b>", "<i>l’existence précède l’essence</i>", "Sartrovo heslo. Nemáme vopred danú podstatu ani funkciu. Biologické vlastnosti máme, ale pre to, kým budeme, nie sú podstatné."],
["<b>bytie osebe a bytie pre seba</b> " + STAR, "<i>être-en-soi, être-pour-soi</i>", "Rozlíšenie, ktorým Sartre vyjadruje slobodu. Bytie vecí je hotové. Bytie vedomia hotové nie je: vzťahuje sa k sebe a môže sa prekračovať."],
"SLOBODA A ZODPOVEDNOSŤ",
["<b>sloboda</b>", "<i>liberté</i>", "Radikálna: nič mimo mňa ani vo mne mi nepredpisuje, čo mám robiť. Neznamená, že môžem čokoľvek, hranice jej kladie fakticita."],
["<b>odsúdený na slobodu</b>", "<i>condamné à être libre</i>", "Sartre, <i>Existencializmus je humanizmus</i> (1945). Slobody sa nezbavím a za rozhodnutia nesiem zodpovednosť, aj keď sa rozhodnem nerozhodnúť."],
["<b>projekt</b>", "<i>projet</i>", "Cieľ, do ktorého sa púšťam (titul, práca, kariéra). Čo mám robiť, vyplýva z projektu, ale projekt som si zvolil ja."],
["<b>zlá viera, sebaklam</b>", "<i>mauvaise foi</i>", "Zakrývanie vlastnej slobody pred sebou samým: „Nemal som inú možnosť. Som zamestnanec, vojak, úradník, iba plním svoju úlohu.“"],
["<b>úzkosť</b>", "<i>angoisse, nem. Angst</i>", "Skúsenosť slobody a neistoty rozhodnutia. Hovorí o nej už Kierkegaard."],
"HEIDEGGER A JEHO DEDIČSTVO",
["<b>Dasein</b> " + STAR, "<i>Dasein</i>", "Heideggerov názov pre ľudskú existenciu. Doslova „tu-bytie“: bytosť, ktorej ide o jej vlastné bytie."],
["<b>vrhnutosť</b>", "<i>Geworfenheit</i>", "Som vrhnutý do sveta: miesto, čas a okolnosti narodenia nemám vo svojej moci (ani to, že žijem v 21. storočí a som Slovák, či Talian)."],
["<b>fakticita</b>", "<i>Faktizität, facticité</i>", "To, čo je dané a nezmeniteľné: minulosť, okolnosti, fyzické predmety vo svete. Samotným želaním ich nezmením."],
["<b>prekračovanie</b> " + STAR, "<i>dépassement, transcendencia</i>", "Schopnosť presiahnuť súčasný stav vlastnými možnosťami a rozhodnutiami. Napätie fakticita a prekračovanie je jadrom Sartrovej slobody."],
["<b>odcudzenie</b>", "<i>–</i>", "Pocit, že som svetu cudzí, že som v ňom cudzinec. Nie je to marxistické odcudzenie práce, ide o odcudzenie svetu ako celku."],
["<b>človek interpretuje seba</b>", "<i>self-interpreting animal</i> (Ch. Taylor)", "Dvaja tridsiatnici bez partnera a bývania: pre jedného zlyhanie, pre druhého sloboda. Interpretácia spoluvytvára to, kým som."],
], widths=["25%", "22%", "53%"])}
""")

# ---- 5. Slovník II
page(f"ŤAHÁK · {SHORT.upper()}", "Slovníček pojmov II.: Camus a Beauvoir", f"""
{table(["POJEM", "ORIGINÁL", "VYSVETLENIE"], [
"CAMUS: ABSURDNO A JEHO TRI DÔSLEDKY",
["<b>absurdno</b>", "<i>l’absurde</i>", "Napätie medzi ľudskou túžbou po zmysle a mlčaním sveta. Nie je len vo svete ani len v človeku, ale v ich stretnutí. Neznamená, že nič nemá hodnotu."],
["<b>múry absurdna</b>", "<i>–</i>", "Situácie, v ktorých absurdno zažívame: unavená rutina („Prečo to robím?“), vec vytrhnutá z kontextu, neschopnosť porozumieť."],
["<b>vzbura</b>", "<i>la révolte</i>", "Prvý dôsledok. Žiť ďalej napriek vedomiu absurdna: bez rezignácie a bez útechy z metafyziky či náboženstva."],
["<b>sloboda</b>", "<i>la liberté</i>", "Druhý dôsledok. Prestať podriaďovať prítomnosť hypotetickej budúcnosti („začnem skutočne žiť, keď…“)."],
["<b>vášeň</b>", "<i>la passion</i>", "Tretí dôsledok. Žiť s čo najväčším vedomím toho, že žijem: intenzita a množstvo prežívaných skúseností."],
"CAMUS: ĎALŠIE POJMY",
["<b>žiť bez odvolania</b>", "<i>vivre sans appel</i>", "Žiť bez prísľubu, že utrpenie bude raz odmenené vyšším plánom. Dá sa milovať, tvoriť a pracovať aj tak?"],
["<b>filozofická samovražda</b>", "<i>le suicide philosophique</i>", "Myslenie, ktoré najprv dôsledne odhalí hranice rozumu a potom ich prekročí vierou alebo metafyzikou (Camusova výhrada voči Kierkegaardovi). Camus zostáva pri skúsenosti a rozume."],
["<b>Sizyfos</b>", "<i>gr. Σίσυφος</i>", "Odsúdený valiť balvan, ktorý sa vždy skotúľa späť. „Musíme si predstaviť Sizyfa šťastného.“ Rozhodujúci je okamih zostupu, keď si je vedomý svojho osudu."],
["<b>nežná ľahostajnosť sveta</b>", "<i>la tendre indifférence du monde</i>", "Záver <i>Cudzinca</i>. Vesmír je k nám ľahostajný, no práve preto sa nám nesnaží ublížiť ani nás trestať. Otvára možnosť zmierenia a šťastia."],
"BEAUVOIR",
["<b>dvojznačnosť</b>", "<i>ambiguïté</i>", "<i>Etika dvojznačnosti</i> (1947): človek je slobodný subjekt, ale zároveň telesný, zraniteľný, konečný a závislý od druhých."],
["<b>chcieť slobodu druhých</b>", "<i>–</i>", "Nemôžem dôsledne chcieť vlastnú slobodu a súčasne vedome potláčať slobodu iných."],
["<b>podmienky slobody</b>", "<i>–</i>", "<i>Druhé pohlavie</i> (1949): výchova, práca, ekonomická závislosť a očakávania spoločnosti formujú možnosti, ktoré sa človeku skutočne otvárajú."],
"ĎALŠIE POJMY Z PREDNÁŠKY",
["<b>smrť Boha</b>", "<i>nem. Gott ist tot</i>", "Nietzsche. Nie je to doslovné tvrdenie: otvára otázku, kde majú hodnoty záväznosť, ak sa otriasla dôvera v ich základy."],
["<b>učitelia reality</b>", "<i>–</i>", "Bellow. Ľudia presvedčení, že pochopili svet aj ľudskú prirodzenosť a vedia, ako máš žiť (v novele doktor Tamkin). Prirovnáva ich k človeku, ktorý opravuje zrkadlá kladivom."],
["<b>carpe diem</b>", "<i>lat.</i>", "Horácius: „Carpe diem, quam minimum credula postero“, teda využi dnešný deň a čo najmenej sa spoliehaj na zajtrajšok. Odtiaľ názov Bellowovej novely."],
], widths=["25%", "22%", "53%"])}
""")

# ---- 6. Hlavné hlasy
page(f"ŤAHÁK · {SHORT.upper()}", "Hlavné hlasy: kto čo hovorí", f"""
<p class="note">Tabuľka zjednodušuje. Slúži na orientáciu, nie ako náhrada za texty. Pri Heideggerovi ide o širšiu
otázku zmyslu bytia, nie o návod na život.</p>
{table(["", "SARTRE", "CAMUS", "HEIDEGGER", "BEAUVOIR"], [
["<b>Základná otázka</b>", "Čo urobím so slobodou, ktorú mám?", "Má život zmysel, keď svet mlčí?", "Čo znamená byť a vedieť o svojej konečnosti?", "Ako chcieť vlastnú slobodu aj slobodu druhých?"],
["<b>Podstata človeka</b>", "Žiadna daná. Existencia predchádza esenciu.", "Svet nemá zmysel sám osebe. Zmysel mu dávame my.", "Podstata nehrá rolu. Sme vrhnutí do sveta.", "Sloboda aj telesnosť a závislosť: dvojznačnosť."],
["<b>Sloboda</b>", "Radikálna. Sme na ňu odsúdení.", "Plynie z vedomia konečnosti: neodkladať život na „potom“.", "Má hranice v tom, že sme vrhnutí do sveta.", "Viazaná na materiálne a spoločenské podmienky."],
["<b>Odpoveď</b>", "Zmysel si tvorím projektmi a nesiem za ne zodpovednosť.", "Vzbura, sloboda, vášeň. Žiť bez odvolania.", "Nie je návodom. Otvára otázku zmyslu bytia.", "Pýtať sa, čo svojimi rozhodnutiami druhým umožňujem a čo im znemožňujem."],
["<b>Nálepka „existencialista“</b>", "Prijíma, hnutie vedie.", "„Nie, nie som existencialista.“ (1945)", "V Liste o humanizme sa dištancuje.", "Patrí k hlavným predstaviteľom."],
["<b>Kde začať</b>", "<i>Existencializmus je humanizmus</i>", "<i>Mýtus o Sizyfovi</i>, <i>Cudzinec</i>", "<i>Bytie a čas</i> (náročné)", "<i>Etika dvojznačnosti</i>"],
], cls="cmp", widths=["14%", "21.5%", "21.5%", "21.5%", "21.5%"])}

<h2>Aristoteles a Sartre: stručný protiklad <small>(nad rámec prednášky)</small></h2>
{table(["", "ARISTOTELES", "SARTRE"], [
["<b>Čo je človek</b>", "Bytosť s funkciou: rozumová činnosť, dlhodobé plánovanie.", "Bytosť bez vopred danej funkcie."],
["<b>Dobrý život</b>", "Dobre plniť svoju funkciu, rozvíjať svoju znamenitosť.", "Určujem si ho sám svojimi projektmi."],
["<b>Meradlo správania</b>", "V ľudskej podstate, nezávisle od náboženstva.", "Mimo mňa žiadne. Zodpovednosť nesiem ja."],
], cls="cmp", widths=["18%", "41%", "41%"])}

<div class="callout red">
<b>Kierkegaard a Camus.</b> Kierkegaard dôsledne odhalí hranice ľudského rozumu a paradoxy existencie a potom pre
ne nájde miesto vo viere. Camus takýto krok odmieta a nazýva ho „filozofickou samovraždou“. Rozchádzajú sa v tom,
o čo sa môžeme pri voľbe oprieť, nie v otázke samotnej.
</div>
""")

# ---- 7. Camus: absurdno, vzbura, Sizyfos
page(f"ŤAHÁK · {SHORT.upper()}", "Camus: absurdno, vzbura a Sizyfos", f"""
<h2>Ako vzniká absurdno</h2>
<div class="eq">
  <div class="eqb"><div class="k">ČLOVEK</div><b>túži po zmysle</b><span>poriadku, zrozumiteľnosti, odpovediach</span></div>
  <div class="eqo">+</div>
  <div class="eqb"><div class="k">SVET</div><b>mlčí</b><span>na naše otázky neodpovedá</span></div>
  <div class="eqo">=</div>
  <div class="eqb dk"><div class="k">ABSURDNO</div><b>napätie medzi nimi</b><span>nie nezmyselnosť všetkého</span></div>
</div>

<h2>Tri odpovede na absurdno</h2>
{table(["ODPOVEĎ", "AKO VYZERÁ", "CAMUSOV POSTOJ"], [
["<b>Rezignácia</b>", "Vzdať sa a neodpovedať na priepasť medzi túžbou po zmysle a mlčaním sveta.", "Odmieta."],
["<b>Skok</b>", "Preklenúť priepasť metafyzickou alebo náboženskou istotou (Kierkegaard).", "Odmieta: „filozofická samovražda“."],
["<b>Vzbura</b>", "Žiť ďalej, vedome, každý deň znova vstupovať do konfrontácie so svetom a nenahovárať si, že ju raz vyriešime.", "Jeho odpoveď."],
], widths=["17%", "58%", "25%"])}

<h2>Tri dôsledky absurdna</h2>
<div class="cards c3">
  <div class="card"><div class="k">1 · VZBURA</div><div class="h">la révolte</div>
    <div class="d">Žiť napriek vedomiu absurdna. Bez rezignácie, bez útechy.</div></div>
  <div class="card"><div class="k">2 · SLOBODA</div><div class="h">la liberté</div>
    <div class="d">Neodkladať život na „potom“. Čo ak sa toho okamihu nedožijeme?</div></div>
  <div class="card dark"><div class="k">3 · VÁŠEŇ</div><div class="h">la passion</div>
    <div class="d">Žiť s čo najväčším vedomím toho, že žijem.</div></div>
</div>

<h2>Prečo si máme predstaviť Sizyfa šťastného</h2>
<p>Čo je na treste najhoršie? Nie fyzická námaha. Keby Sizyfos každý deň vytlačil na kopec jeden balvan a po rokoch
z nich postavil chrám, námaha by bola rovnaká, ale on by za sebou videl výsledok. Trest spočíva v tom, že bohovia ho
o túto možnosť pripravili. Camusa zaujíma okamih <b>zostupu</b>: balvan sa skotúľal, Sizyfos kráča späť, vie všetko
o svojom osude a nemá nádej na vykúpenie. Práve vedomie osudu mu podľa Camusa dáva prevahu nad ním. Bohovia
rozhodnú, čo bude robiť, ale nie, aký postoj k tomu zaujme.</p>

<div class="callout ink">
<b>Nie je to motivačný slogan.</b> Predstav si zamestnávateľa, ktorý ti za dvanásť hodín práce v zlých podmienkach
prinesie Camusovu knihu a povie ti, aby si si predstavil Sizyfa šťastného. Existuje rozdiel medzi okolnosťami
ľudského údelu a okolnosťami, ktoré sme si ako spoločnosť vytvorili a môžeme ich zmeniť. Camusova vzbura má aj
spoločenský a politický rozmer (<i>Človek revoltujúci</i>, 1951).
</div>
""")

# ---- 8. Príklady z prednášky
page(f"ŤAHÁK · {SHORT.upper()}", "Príklady z prednášky", f"""
<div class="callout red">Táto strana prezrádza záver románu <i>Cudzinec</i>. Ak ho plánuješ čítať, vráť sa sem
neskôr.</div>

<h2>Sartrov študent: zostať, alebo odísť?</h2>
<p>Počas vojny sa na Sartra obrátil študent. Brat mu padol v boji proti Nemcom, otec inklinoval ku kolaborácii a
matka zostala takmer sama.</p>
{table(["ZOSTAŤ VO FRANCÚZSKU", "ODÍSŤ DO ANGLICKA"], [
["Starať sa o matku, ktorej môže pomôcť bezprostredne.", "Pripojiť sa k Slobodným francúzskym silám a bojovať proti nacizmu."],
["<b>Kresťanská morálka:</b> miluj blížneho. Kto je tu blížny, matka, alebo ľudia, ktorých môže oslobodiť?", "<b>Kant:</b> ani všeobecná zásada podľa Sartra jednoznačne neurčí, ktorej povinnosti dať prednosť."],
["<b>Rada profesora:</b> už výber poradcu ovplyvňuje, akú odpoveď dostaneš. Aj to je rozhodnutie.", "<b>Sartrova odpoveď:</b> si slobodný, musíš sa rozhodnúť a svojou voľbou si cestu vytvoríš."],
], cls="cmp", widths=["50%", "50%"])}
<p class="cap">Môžeš poznať Aristotela, Kanta, stoikov, utilitarizmus aj kresťanskú morálku a stále sa môžeš ocitnúť
v situácii, v ktorej ti žiadna z nich nedá istotu, že si sa rozhodol správne.</p>

<h2>Dva pohreby: Meursault a Tommy Wilhelm</h2>
{table(["", "CAMUS: <i>CUDZINEC</i> (1942)", "BELLOW: <i>SEIZE THE DAY</i> (1956)"], [
["<b>Pohreb</b>", "Vlastnej matky.", "Úplne cudzieho človeka."],
["<b>Správanie</b>", "Neplače, pije kávu, fajčí. Na druhý deň ide plávať a do kina na komédiu.", "Plače tak intenzívne, že si ostatní myslia, že mu zosnulý bol mimoriadne blízky."],
["<b>Čo z toho vyvodia druhí</b>", "Že svoju matku nemiloval. Pred súdom sa veľká pozornosť venuje jeho správaniu na pohrebe.", "Že zosnulého nesmierne miloval."],
["<b>Skutočnosť</b>", "Nevieme, čo prežíva. Vonkajší prejav nás klame.", "Plače nad svojím životom? Nad vzťahom s otcom? Nad všetkým naraz? Zvonka sa to nedá vyčítať."],
["<b>Záver</b>", "Odsúdený na smrť. Kňazovi odmietne útechu, uvedomí si svoju smrteľnosť, otvorí sa nežnej ľahostajnosti sveta a zmieri sa.", "Plač nad cudzím mŕtvym. Jedna z interpretácií: v ňom rozpoznáva niečo, čo máme spoločné všetci."],
["<b>Čo si všimnúť</b>", "Zastrelený Arab zostáva bez mena. Venujeme pozornosť svetu vraha, o obeti vieme takmer nič (ako pri true crime).", "Doktor Tamkin, „učiteľ reality“. Dnes by mal účet na Instagrame a online kurz o zmene života za tridsať dní."],
], cls="cmp", widths=["15%", "42.5%", "42.5%"])}

<div class="callout ink">
<b>Voľba nie je rovnaká pre všetkých (Beauvoir).</b> Dvaja osemnásťroční sa môžu formálne rozhodnúť študovať. Jeden
má zaplatené ubytovanie a knihy, druhý pracuje a stará sa o súrodenca. Má ich sloboda rovnakú podobu? A ak brat
môže odísť za prácou preto, že sa sestra postará o rodiča, čo to hovorí o jeho slobode?
</div>
""")

# ---- 9. Mýty a skutočnosť
page(f"ŤAHÁK · {SHORT.upper()}", "Mýty a skutočnosť", f"""
{table(["POPULÁRNE TVRDENIE", "AKO TO VYZERÁ, KEĎ SA POZRIEME DO TEXTOV"], [
["<b>„Existencializmus je jednotná škola.“</b>", "V užšom zmysle ide o hnutie (Sartre, Beauvoir), v širšom o príbuzné spôsoby uvažovania. V odpovediach sa autori rozchádzajú."],
["<b>„Camus bol existencialista.“</b>", "Sám to v roku 1945 odmietol. S existencialistami ho spája otázka, nie odpoveď. Stretáva sa s nimi pri absurde a rozchádza sa pri viere a metafyzike."],
["<b>„Heidegger je to isté čo Sartre.“</b>", "Sartre preberá veľkú časť jeho slovníka, ale Heideggerovi išlo o širšiu otázku zmyslu bytia. V Liste o humanizme sa od Sartrovej podoby dištancoval."],
["<b>„Boh je mŕtvy, a preto je všetko dovolené.“</b>", "„Všetko je dovolené“ je Ivanova formulácia z Dostojevského. Sartre z neho vyvodzuje zodpovednosť: odsúdený na slobodu."],
["<b>„Nietzsche to myslí doslova.“</b>", "Nie. Smrť Boha otvára otázku, odkiaľ majú hodnoty záväznosť, ak sa otriasla dôvera v ich základy."],
["<b>„Sloboda znamená, že môžem byť, kým chcem.“</b>", "Sloboda má hranice: som vrhnutý do sveta, nemôžem napríklad zložiť <i>Bohemian Rhapsody</i>, lebo ju už niekto zložil."],
["<b>„Každý si môže za všetko, čo sa mu prihodilo.“</b>", "Beauvoir ukazuje, ako výchova, práca, ekonomická závislosť a očakávania spoločnosti formujú možnosti. Vytrhnutá z kontextu sa sloboda mení na motivačný slogan."],
["<b>„Absurdno znamená, že nič nemá zmysel.“</b>", "Camus to nehovorí. Prečo by mala byť večnosť podmienkou hodnoty? Kniha sa dočíta, pieseň skončí, a predsa majú zmysel."],
["<b>„Camus je pesimista, ktorý radí samovraždu.“</b>", "Esej začína otázkou samovraždy, ale dospieva k pritakaniu životu: vzbura, sloboda, vášeň."],
["<b>„Predstav si Sizyfa šťastného, a prestaň sa sťažovať.“</b>", "Camus rozlišuje údel človeka od okolností, ktoré sme si vytvorili a môžeme ich zmeniť."],
["<b>„Existencializmus je len francúzska móda 20. storočia.“</b>", "Hnutie je z 40. a 50. rokov, ale otázky si ľudia kládli dávno predtým, než ktokoľvek vyslovil slovo existencializmus."],
], widths=["38%", "62%"])}

<div class="callout dark">
<b>Zlaté pravidlo čítania</b><br>
Buď opatrný pri každom, kto tvrdí, že má univerzálnu odpoveď na zmysel života a že ju dokáže rovnako dobre použiť na
život každého z nás. Najmä keď sa ti ju snaží predať. Sto tridsaťročných ľudí je tritisíc rokov individuálnych
skúseností. Jedna veta, kniha alebo ranná rutina ich nevyrieši.
</div>
""")

# ---- 10. Literatúra I
page(f"ŤAHÁK · {SHORT.upper()}", "Odporúčaná literatúra I.: primárne texty", f"""
<p class="note">Slovenské a české vydania si over v knižniciach a antikvariátoch, slovenské názvy sú orientačné.
Pri iných textoch hľadaj anglické preklady (napr. edície Penguin Modern Classics, Vintage International, Oxford
World’s Classics). {STAR} = titul, ktorý v prednáške nezaznel.</p>

<h2>1. Začni tu <small>(krátke a prístupné)</small></h2>
{lit("Albert Camus: Cudzinec", "(<i>L’Étranger</i>, 1942)", "Krátky román o Meursaultovi. Prečítaj ho skôr, než sa dostaneš k strane 8 tohto ťahaku (prezrádza záver).")}
{lit("Albert Camus: Mýtus o Sizyfovi", "(<i>Le Mythe de Sisyphe</i>, 1942)", "Esej o absurde. Otvára otázkou, či má zmysel žiť, a končí Sizyfom šťastným.")}
{lit("Jean-Paul Sartre: Existencializmus je humanizmus", "(1945)", "Prednáška, v ktorej zaznie „odsúdený na slobodu“ aj príklad so študentom. Najkratšia cesta k Sartrovi.")}
{lit("Fiodor M. Dostojevskij: Zápisky z podzemia", "(1864)", "Človek, ktorý koná proti vlastnému záujmu, aby dokázal, že rozhoduje sám.")}
{lit("Saul Bellow: Seize the Day", "(1956)", "Novela o Tommym Wilhelmovi a doktorovi Tamkinovi. Nie je existencialistická, ale rieši príbuzné otázky.")}

<h2>2. Hlbšie</h2>
{lit("Simone de Beauvoir: Etika dvojznačnosti", "(1947)", "Ako môžeme chcieť vlastnú slobodu a súčasne slobodu druhých.")}
{lit("Simone de Beauvoir: Druhé pohlavie", "(1949)", "Ako výchova, práca, ekonomická závislosť a očakávania spoločnosti formujú možnosti žien.")}
{lit("Albert Camus: Človek revoltujúci", "(1951)", "Sociálny a politický rozmer vzbury.")}
{lit("Fiodor M. Dostojevskij: Bratia Karamazovovci", "", "Ivan a príbeh o veľkom inkvizítorovi. Odtiaľ pochádza „Ak Boh neexistuje, všetko je dovolené“.")}
{lit("Søren Kierkegaard: Bázeň a chvenie " + STAR, "(1843)", "Vzťah jednotlivca k Bohu u mysliteľa, s ktorým sa Camus polemicky stretáva.")}
{lit("Friedrich Nietzsche: Mimo dobra a zla", "(1886)", "Otázka, ako určiť hodnotu všetkého nanovo. Spomína „fyziológiu hodnôt“.")}
{lit("Friedrich Nietzsche: Radostná veda " + STAR, "(1882)", "Odtiaľ pochádza „Boh je mŕtvy“. Prečítaj aj kontext, nie len vetu.")}
{lit("Jean-Paul Sartre: Bytie a ničota " + STAR, "(1943)", "Hlavné filozofické dielo. Rozlíšenie bytia osebe a pre seba. Náročné.")}

<h2>3. Náročné <small>(s kontextom)</small></h2>
{lit("Martin Heidegger: Bytie a čas", "(1927)", "Vrhnutosť, fakticita, vedomie konečnosti. Vlastná terminológia a stovky strán. Popper ho kritizoval za nejasnosť.")}
{lit("Martin Heidegger: List o humanizme", "(1946–47)", "Výslovné dištancovanie od Sartra. Pri Heideggerovi pamätaj na jeho podporu nacizmu.")}
""")

# ---- 11. Literatúra II
page(f"ŤAHÁK · {SHORT.upper()}", "Odporúčaná literatúra II.: odborná a online", f"""
<h2>Úvody a štúdie</h2>
{lit("Thomas Flynn: Existentialism: A Very Short Introduction", "(2006)", "Stručný a zrozumiteľný prehľad hnutia a jeho tém.")}
{lit("Sarah Bakewell: At the Existentialist Café", "(2016)", "Čitateľský úvod cez osudy Sartra, Beauvoir, Camusa, Heideggera a ďalších.")}
{lit("Walter Kaufmann (ed.): Existentialism from Dostoevsky to Sartre", "(1956)", "Klasický výber textov od predchodcov po hnutie.")}
{lit("Olivier Todd: Albert Camus: A Life", "(angl. 1997)", "Biografia, ktorá ukazuje, ako Camus meníl presvedčenia podľa toho, čo videl vo svete.")}
{lit("Kate Kirkpatrick: Becoming Beauvoir: A Life", "(2019)", "Životopis, ktorý Beauvoir predstavuje ako samostatnú filozofku, nie ako Sartrovu spoločníčku.")}
{lit("Thomas Nagel: The Absurd", "(1971, esej)", "Námietka k Camusovi: nemusí byť absurdné aj to, že túžime po zmysle?")}
{lit("Charles Taylor: Self-Interpreting Animals", "(1985, esej)", "Človek ako bytosť, ktorá interpretuje samu seba.")}

<h2>Recepcia a súvislosti</h2>
{lit("Karl Popper: Otvorená spoločnosť a jej nepriatelia", "(1945)", "Kritika nejasného písania a „predstieranej hĺbky“. Kapitola 12 sa venuje aj Heideggerovi.")}
{lit("Aristoteles: Nikomachova etika", "", "Protipól: človek má funkciu a dobrý život je jej dobré plnenie.")}

<h2>Online (zadarmo)</h2>
<ul class="online">
<li><b>Stanford Encyclopedia of Philosophy</b> (plato.stanford.edu): heslá <i>Existentialism</i>, <i>Albert Camus</i>, <i>Jean-Paul Sartre</i>, <i>Simone de Beauvoir</i>, <i>Martin Heidegger</i>, <i>Søren Kierkegaard</i>.</li>
<li><b>Internet Encyclopedia of Philosophy</b> (iep.utm.edu): heslo <i>Existentialism</i>.</li>
<li><b>Nobelova cena</b> (nobelprize.org): Camus, 1957, „za jeho významnú literárnu produkciu, ktorá jasne a upriamenými očiami osvetľuje problémy ľudského svedomia v našich časoch“.</li>
<li><b>FilozofiaDenne</b> (www.filozofiadenne.sk): krátke video o Nietzschem a ďalšie videá, články a prednášky zadarmo.</li>
</ul>

<div class="callout ink">
<b>Poznámka:</b> Camusova veta o šťastnom Sizyfovi sa dnes šíri na motivačných stránkach, kde sa jej pôvodný
filozofický význam často stráca. Čítaj ju v kontexte celej eseje.
</div>
""")

# ---- 12. Ako študovať
page(f"ŤAHÁK · {SHORT.upper()}", "Ako študovať a o čom premýšľať", f"""
<h2>Ako čítať existencialistický text: päť krokov</h2>
<ol class="theses">
<li><b>Zisti žáner a komu je určený.</b> <i>Mýtus o Sizyfovi</i> je esej, <i>Cudzinec</i> román, Sartrov text prednáška,
<i>Bytie a čas</i> traktát. Román neargumentuje ako esej.</li>
<li><b>Hľadaj, čo je dané a čo je voľba.</b> Čo postava nemôže zmeniť (fakticita) a kde má možnosť rozhodnúť sa?</li>
<li><b>Podčiarkni pojmy zo slovníčka</b> a pozri sa, ako ich autor používa.</li>
<li><b>Preformuluj vlastnými slovami, bez žargónu.</b> Ak to nejde, ešte si nerozumel. Jasnosť je podľa Poppera
morálna povinnosť.</li>
<li><b>Opýtaj sa na druhých:</b> čo táto sloboda umožňuje a čo znemožňuje ľuďom okolo?</li>
</ol>

<h2>Otázky na zamyslenie</h2>
<ol class="qs">
<li>Ak ti niekto dokonale vysvetlí, čo je človek, dozvieš sa aj to, čo máš urobiť so svojím životom?</li>
<li>Koľko z tvojej identity je výsledok okolností, ktoré si si nevybral? Čo by z teba zostalo, keby si sa narodil
pred dvetisíc rokmi v Rímskej ríši? A čo by si mal spoločné s človekom, ktorý vtedy žil?</li>
<li>Prečo by mala byť večnosť podmienkou toho, aby niečo malo hodnotu? Platí to pre knihu, hudbu, lásku?</li>
<li>Čo odkladáš na „potom“ („keď skončím školu, keď budem zabezpečený…“)? Ako by sa zmenil tvoj vzťah k prítomnosti?</li>
<li>Kde si sa naposledy rozhodol nerozhodnúť? Bolo to naozaj nerozhodnutie, alebo zlá viera („iba plním svoju úlohu“)?</li>
<li>Komu by si sa obrátil o radu pri dileme ako Sartrov študent? Čo o tvojom rozhodnutí prezrádza už výber poradcu?</li>
<li>Čo svojimi rozhodnutiami umožňuješ druhým a čo im znemožňuješ?</li>
<li>Súdime ľudí podľa toho, čo vidíme, alebo podľa toho, ako sa zhodujú s našou predstavou dobrého človeka? Čo hovoria dva pohreby, Meursaultov a Wilhelmov?</li>
</ol>

<h2>Moje poznámky</h2>
<div class="lines"><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>
""")


# =====================================================================  SKLADANIE
CSS = r"""
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body { font-family: 'Segoe UI', sans-serif; font-size: 9.4pt; line-height: 1.46; color: #1a1a1a;
       -webkit-print-color-adjust: exact; print-color-adjust: exact; }
a { color: inherit; }
.page { width: 210mm; height: 297mm; position: relative; overflow: hidden; background: #fff;
        break-after: page; page-break-after: always; }
.page:last-of-type { break-after: auto; page-break-after: auto; }
.star { color: #a51317; }

/* --- vnútorná strana --- */
.head { position: absolute; left: 0; top: 0; right: 0; height: 43mm; background: #161616; color: #fff; }
.head::before { content: ""; position: absolute; inset: 0;
   background: repeating-linear-gradient(115deg, rgba(255,255,255,.055) 0 .2mm, transparent .2mm 3.6mm); }
.head .label { position: absolute; left: 16mm; top: 10.5mm; font-size: 6.6pt; letter-spacing: .26em; color: #c9c9c9; }
.head .title { position: absolute; left: 16mm; top: 20.5mm; right: 50mm; font-weight: 300; font-size: 20pt;
               line-height: 1.12; color: #fff; }
.head .logo { position: absolute; right: 37mm; top: 7mm; font-family: 'Brush Script MT', cursive; font-style: italic;
              font-size: 27pt; color: #fff; }
.head .pg { position: absolute; right: 13mm; top: 6mm; width: 20mm; height: 20mm; border-radius: 50%; overflow: hidden; }
.head .pg img, .c-pigeon img, .e-pigeon img, .foot .fp img { width: 100%; height: 100%; display: block;
   filter: invert(1); mix-blend-mode: screen; }
.head svg.edge { position: absolute; left: 0; right: 0; bottom: -8.8mm; width: 210mm; height: 9mm; }
.content { position: absolute; left: 16mm; right: 16mm; top: 52mm; bottom: 19mm; }
.foot { position: absolute; left: 16mm; right: 16mm; bottom: 7.5mm; border-top: .25mm solid #bdbdbd;
        padding-top: 2mm; display: flex; align-items: center; font-size: 7.2pt; color: #666; }
.foot .fp { width: 6.5mm; height: 6.5mm; border-radius: 50%; overflow: hidden; background: #161616; margin-right: 2mm; }
.foot b { color: #111; font-weight: 600; }
.foot .n { margin-left: auto; }

h2 { font-family: Georgia, serif; font-weight: 700; font-size: 12pt; margin: 4.6mm 0 2.4mm; padding-bottom: 1mm;
     border-bottom: .55mm solid #111; line-height: 1.2; }
h2 small { font-weight: 400; font-style: italic; font-size: 8.4pt; color: #555; }
.content > h2:first-child { margin-top: 0; }
p { margin: 0 0 2.6mm; }
p.lead { font-size: 9.6pt; }
p.note { font-size: 8pt; color: #555; margin-bottom: 3mm; line-height: 1.4; }
p.cap { font-size: 8pt; color: #555; margin: 2mm 0 0; }

.callout { padding: 2.5mm 3.6mm; margin: 3mm 0; font-size: 9pt; line-height: 1.42; }
.callout.red { border: .3mm solid #a51317; border-left: 1.3mm solid #a51317; color: #a51317; }
.callout.red b, .callout.red a { color: #a51317; }
.callout.ink { border: .3mm solid #111; }
.callout.dark { background: #111; color: #fff; padding: 3.4mm 4mm; }
.callout.dark b { font-family: Georgia, serif; font-size: 11pt; }

.cards { display: grid; gap: 2.4mm; }
.cards.c2 { grid-template-columns: 1fr 1fr; }
.cards.c3 { grid-template-columns: 1fr 1fr 1fr; }
.card { border: .3mm solid #111; padding: 2.4mm 3mm; background: #fff; }
.card.dark { background: #111; color: #fff; }
.card .k { font-size: 6.4pt; letter-spacing: .2em; font-weight: 700; color: #a51317; }
.card.dark .k { color: #e45a5f; }
.card .h { font-family: Georgia, serif; font-weight: 700; font-size: 12pt; margin: .6mm 0; }
.card .d { font-size: 8.6pt; line-height: 1.38; }

ol.theses { padding-left: 5.2mm; margin: 0; }
ol.theses li { margin-bottom: 1.5mm; padding-left: 1mm; }
ol.qs { list-style: none; counter-reset: q; padding: 0; margin: 0; }
ol.qs li { counter-increment: q; position: relative; padding-left: 7mm; margin-bottom: 2.2mm; }
ol.qs li::before { content: counter(q); position: absolute; left: 0; top: .5mm; width: 4.6mm; height: 4.6mm;
   border-radius: 50%; background: #111; color: #fff; font-size: 6.8pt; font-weight: 700; text-align: center; line-height: 4.6mm; }
.lines i { display: block; height: 7.6mm; border-bottom: .25mm solid #c7c7c7; }
ul.online { padding-left: 4.6mm; margin: 0 0 2mm; }
ul.online li { margin-bottom: 1.2mm; font-size: 8.8pt; }

table.t { width: 100%; border-collapse: collapse; table-layout: fixed; font-size: 8.2pt; line-height: 1.36; margin: 0 0 1mm; }
table.t th { background: #111; color: #fff; font-size: 6.6pt; letter-spacing: .2em; font-weight: 600; text-align: left;
             padding: 2mm 2.4mm; }
table.t td { padding: 1.45mm 2.4mm; vertical-align: top; border-bottom: .2mm solid #dcdcdc; }
table.t tr.z td { background: #f3f3f3; }
table.t tr.grp td { background: #e3e3e3; font-weight: 700; font-size: 6.9pt; letter-spacing: .2em; padding: 1.3mm 2.4mm; }
table.t td i { color: #444; }
table.cmp td { font-size: 8.2pt; }

.lit { border-left: 1mm solid #111; padding: .2mm 0 .2mm 2.8mm; margin: 0 0 1.9mm; }
.lit .lt { font-size: 8.9pt; line-height: 1.3; }
.lit .lt b { font-family: Georgia, serif; font-size: 9.6pt; }
.lit .ld { font-size: 8pt; color: #333; line-height: 1.3; }

.eq { display: flex; align-items: stretch; gap: 2mm; }
.eqb { flex: 1; border: .3mm solid #111; padding: 2.4mm 2.6mm; text-align: center; }
.eqb .k { font-size: 6.4pt; letter-spacing: .2em; font-weight: 700; color: #a51317; }
.eqb b { display: block; font-family: Georgia, serif; font-size: 11pt; margin: .5mm 0; }
.eqb span { font-size: 8pt; color: #444; }
.eqb.dk { background: #111; color: #fff; }
.eqb.dk .k { color: #e45a5f; } .eqb.dk span { color: #d0d0d0; }
.eqo { align-self: center; font-family: Georgia, serif; font-size: 16pt; font-weight: 700; }

/* --- titulka --- */
.cover, .closing { background: #151515; color: #fff; }
.cover::before, .closing::before { content: ""; position: absolute; inset: 0;
   background: repeating-linear-gradient(115deg, rgba(255,255,255,.05) 0 .2mm, transparent .2mm 4mm); }
.c-bar { position: absolute; left: 0; right: 0; bottom: 0; height: 8.6mm; background: #a51317; }
.c-pigeon { position: absolute; left: 18mm; top: 14mm; width: 35mm; height: 35mm; border-radius: 50%; overflow: hidden; }
.c-logo { position: absolute; right: 14mm; top: 13mm; font-family: 'Brush Script MT', cursive; font-style: italic; font-size: 41pt; }
.c-main { position: absolute; left: 18mm; right: 18mm; top: 96mm; }
.c-title { font-family: Georgia, serif; font-weight: 700; font-size: 52pt; line-height: 1.05; }
.c-sub { font-family: Georgia, serif; font-style: italic; font-size: 22pt; color: #d6d6d6; margin-top: 5mm; }
.c-rule { width: 38mm; height: 1.1mm; background: #a51317; margin: 10mm 0 8mm; }
.c-desc { font-weight: 300; font-size: 11.2pt; color: #c9c9c9; max-width: 150mm; line-height: 1.55; }
.c-vl { margin-top: 9mm; font-size: 7pt; letter-spacing: .18em; color: #e45a5f; }
.c-link { margin-top: 1mm; font-size: 9.5pt; text-decoration: underline; }
.c-sign { position: absolute; left: 18mm; bottom: 46mm; font-family: 'Brush Script MT', cursive; font-style: italic; font-size: 34pt; }
.c-role { position: absolute; left: 18mm; bottom: 38mm; font-size: 6.8pt; letter-spacing: .12em; color: #c9c9c9; }
.c-url { position: absolute; left: 18mm; bottom: 17mm; font-size: 7.4pt; letter-spacing: .14em; color: #c9c9c9; }

/* --- záverečná strana --- */
.e-pigeon { position: absolute; left: 76mm; top: 33mm; width: 58mm; height: 58mm; border-radius: 50%; overflow: hidden; }
.e-logo { position: absolute; left: 0; right: 0; top: 99mm; text-align: center; font-family: 'Brush Script MT', cursive;
          font-style: italic; font-size: 38pt; }
.e-tag { position: absolute; left: 0; right: 0; top: 123mm; text-align: center; font-size: 6.6pt; letter-spacing: .14em; color: #c9c9c9; }
.e-body { position: absolute; left: 20mm; right: 20mm; top: 138mm; text-align: center; font-weight: 300; font-size: 10pt;
          line-height: 1.6; color: #e6e6e6; }
.e-body b { font-weight: 700; color: #fff; } .e-body p { margin: 0 0 6mm; }
.e-qr { position: absolute; left: 90mm; top: 183mm; width: 30mm; height: 30mm; background: #fff; padding: 2.2mm; border-radius: 2mm; }
.e-qr svg { width: 100%; height: 100%; display: block; }
.e-qrcap { position: absolute; left: 0; right: 0; top: 217mm; text-align: center; font-size: 8.6pt; color: #ddd; line-height: 1.45; }
.e-qrcap b { color: #fff; }
.e-sign { position: absolute; left: 0; right: 0; bottom: 49mm; text-align: center; font-family: 'Brush Script MT', cursive;
          font-style: italic; font-size: 30pt; }
.e-role { position: absolute; left: 0; right: 0; bottom: 41mm; text-align: center; font-size: 6.4pt; letter-spacing: .12em; color: #c9c9c9; }
.e-note { position: absolute; left: 14mm; right: 14mm; bottom: 15mm; text-align: center; font-size: 6.8pt; color: #bdbdbd; line-height: 1.5; }
.e-note a { color: #bdbdbd; }
"""

OVERFLOW_JS = r"""
<script>
(function(){var m=location.hash.match(/p(\d+)/);if(m){document.querySelectorAll('.page').forEach(function(p,i){if(i+1!=+m[1])p.style.display='none';});}})();
window.addEventListener('load', function () {
  var bad = [];
  document.querySelectorAll('.page').forEach(function (p, i) {
    var c = p.querySelector('.content');
    if (!c) return;
    var last = c.lastElementChild;
    var limit = c.getBoundingClientRect().bottom;
    var end = last ? last.getBoundingClientRect().bottom : 0;
    var used = Math.round((end - c.getBoundingClientRect().top) / 3.7795);
    var cap = Math.round((limit - c.getBoundingClientRect().top) / 3.7795);
    bad.push('p' + (i + 1) + ': ' + used + '/' + cap + 'mm' + (end > limit + 1 ? ' PRETEKA' : ''));
  });
  var d = document.createElement('div'); d.id = 'fitreport'; d.textContent = bad.join(' | ');
  d.style.display = 'none'; document.body.appendChild(d);
});
</script>
"""


def build_html():
    total = len(PAGES) + 2
    out = [f"""<!DOCTYPE html>
<html lang="sk"><head><meta charset="UTF-8">
<title>{e(FULL)} – Ťahák | FilozofiaDenne</title>
<style>{CSS}</style></head><body>"""]
    out.append(cover())
    n = 1
    for kind, label, title, body in PAGES:
        n += 1
        out.append(f"""
<section class="page inner">
  <div class="head">
    <div class="label">{label}</div>
    <div class="title">{title}</div>
    <div class="logo">FilozofiaDenne</div>
    <div class="pg"><img src="{PIGEON}" alt=""></div>
    {EDGE_SVG}
  </div>
  <div class="content">{body}</div>
  <div class="foot"><div class="fp"><img src="{PIGEON}" alt=""></div>
    <span><b>FilozofiaDenne</b> · Marko Marciano · www.filozofiadenne.sk</span>
    <span class="n">{n} / {total}</span></div>
</section>""")
    out.append(closing())
    out.append(OVERFLOW_JS + "</body></html>")
    return "".join(out)


def main():
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(build_html())
    print("HTML:", OUT_HTML)
    if not os.path.exists(EDGE):
        print("Edge sa nenašiel, PDF som nevytvoril.")
        return
    url = "file:///" + OUT_HTML.replace("\\", "/")
    with tempfile.TemporaryDirectory() as prof:
        base = [EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={prof}", "--no-first-run"]
        r = subprocess.run(base + ["--virtual-time-budget=4000", "--dump-dom", url],
                           capture_output=True, text=True, encoding="utf-8")
        marker = 'id="fitreport"'
        i = r.stdout.find(marker)
        if i >= 0:
            seg = r.stdout[i:i + 600]
            print("Zaplnenie strán:", seg[seg.find(">") + 1:seg.find("<")])
        subprocess.run(base + ["--no-pdf-header-footer", f"--print-to-pdf={OUT_PDF}", url],
                       capture_output=True, text=True)
    print("PDF:", OUT_PDF, os.path.getsize(OUT_PDF) if os.path.exists(OUT_PDF) else "chýba")


if __name__ == "__main__":
    main()
