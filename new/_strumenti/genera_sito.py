# Genera il sito BINARIO.
# Uso (dalla root del repository):  python new/_strumenti/genera_sito.py .
# Legge i testi delle canzoni da testi/*.html (sito attuale) e scrive il nuovo sito in new/.
# ANTEPRIMA = True: sito di prova in /new/, nascosto ai motori di ricerca.
# Quando la band approva: ANTEPRIMA = False e il sito viene scritto nella root.
import re, html, os, sys, datetime
OGGI = datetime.date.today().isoformat()

SRC = sys.argv[1]            # cartella del sito attuale
ANTEPRIMA = True
OUT = os.path.join(SRC, "new") if ANTEPRIMA else SRC
SITE = "https://binario.band"

# ------------------------------------------------------------------ dati
SONGS = [  # slug, titolo
    ("attico", "Attico"),
    ("bellezza", "Bellezza"),
    ("carrefour", "Carrefour"),
    ("dopo_tutto", "Dopo tutto"),
    ("godot", "Godot"),
    ("siamo_fatti", "(Siamo) fatti per star bene"),
    ("silvia", "Silvia"),
]
MEMBERS = [  # foto, nome, soprannome, ruolo
    ("matteo", "Matteo Crinò", "il ministro", "Voce"),
    ("lapo", "Lapo Querci", "il maestro", "Tastiere"),
    ("gazza", "Francesco Gazzaniga", "Gazza", "Batteria"),
    ("jacopo", "Jacopo D'Aniello", "il lello", "Basso"),
    ("andrea", "Andrea Bonacorsi", "il bonac", "Chitarra"),
    ("marco", "Marco Ricci", "il sommo", "Chitarra"),
]
SETLIST = ["attico", "dopo_tutto", "carrefour", "silvia", "bellezza", "godot"]
EVENTS = [  # data ISO, giorno, ora, titolo, luogo, città, link, pagina interna?   (le date future vanno da sole in "Partenze")
    ("2026-12-19", "Sab", "19:00", "Contest Colli Fiorentini — fuori gara", "Casa del Popolo", "Galluzzo", "eventi/colli-fiorentini.html", True),
    ("2026-07-26", "Dom", "21:30", "Contest Fornace Sonora", "Circolo ARCI Le Fornaci", "Pistoia", "eventi/fornace-sonora.html", True),
    ("2026-07-25", "Sab", "21:30", "Contest Mugello Sonoro", "Foro Boario", "Borgo San Lorenzo", "eventi/mugello-sonoro.html", True),
    ("2026-07-03", "Ven", "", "Pullulat — Dove viaggiano le storie", "Circolo SMS", "San Michele a Torri", "https://www.instagram.com/p/DZhTqy1DJFD/", False),
    ("2026-04-18", "Sab", "", "Concerto per la Palestina", "Centro Sociale «Il Pozzo»", "Firenze", "https://www.instagram.com/p/DZhTqy1DJFD/", False),
]
IG = "https://instagram.com/binario_band"
YT = "https://www.youtube.com/@binario_band3762"
FB = "https://www.facebook.com/binario.band"
# Foto: finché non arrivano quelle in alta qualità usiamo le miniature di Instagram (segnaposto).
FOTO_SEGNAPOSTO = True
COVERS = {"godot": "cover-godot.jpg", "silvia": "cover-silvia.jpg"}  # copertine (segnaposto)
EMAIL_U, EMAIL_D = "info", "binario.band"
TAGLINE = "Canzoni rigorosamente artigianali, vere e quasi sempre inutili."

ICONS = {
    "Instagram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1" fill="currentColor" stroke="none"/></svg>',
    "YouTube": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M22.5 7.2a2.8 2.8 0 0 0-2-2C18.8 4.7 12 4.7 12 4.7s-6.8 0-8.5.5a2.8 2.8 0 0 0-2 2A29 29 0 0 0 1 12a29 29 0 0 0 .5 4.8 2.8 2.8 0 0 0 2 2c1.7.5 8.5.5 8.5.5s6.8 0 8.5-.5a2.8 2.8 0 0 0 2-2A29 29 0 0 0 23 12a29 29 0 0 0-.5-4.8zM9.8 15.1V8.9l5.6 3.1-5.6 3.1z"/></svg>',
    "Facebook": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 21v-8h2.7l.4-3.1h-3.1V7.9c0-.9.3-1.5 1.6-1.5h1.7V3.6c-.3 0-1.3-.1-2.5-.1-2.4 0-4.1 1.5-4.1 4.2v2.2H7.5V13h2.7v8h3.3z"/></svg>',
}
MESI = ["", "gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]
MESI_LUNGHI = ["", "gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]
GIORNI = {"Lun": "Lunedì", "Mar": "Martedì", "Mer": "Mercoledì", "Gio": "Giovedì", "Ven": "Venerdì", "Sab": "Sabato", "Dom": "Domenica"}

e = html.escape

def social(r):
    items = [("Instagram", IG), ("YouTube", YT), ("Facebook", FB)]
    return '<ul class="social">' + "".join(
        f'<li><a href="{u}" target="_blank" rel="noopener" aria-label="{n}">{ICONS[n]}</a></li>' for n, u in items) + "</ul>"

# ------------------------------------------------------------------ layout
def page(path, title, desc, body, current="", body_class="", head_extra="", solid=False, og_img="assets/img/og.jpg", absolute=False):
    depth = path.count("/")
    r = "/" if absolute else "../" * depth
    canon = SITE + "/" + ("" if path == "index.html" else path)
    nav = [("index.html#live", "Live", "live"), ("chi-siamo.html", "La band", "band"),
           ("testi.html", "Testi", "testi"), ("contatti.html", "Contatti", "contatti")]
    NOINDEX = '\n<meta name="robots" content="noindex, nofollow">' if ANTEPRIMA else ""
    nav_html = "".join(
        f'<li><a href="{r}{h}"{" aria-current=\"page\"" if k == current else ""}>{t}</a></li>' for h, t, k in nav)
    full_title = title if title.startswith("BINARIO") else f"{title} — BINARIO"
    doc = f'''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#14120f">{NOINDEX}
<meta property="og:type" content="website">
<meta property="og:site_name" content="BINARIO">
<meta property="og:locale" content="it_IT">
<meta property="og:url" content="{canon}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/{og_img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="{r}assets/img/favicon.png">
<link rel="apple-touch-icon" href="{r}assets/img/apple-touch-icon.png">
<link rel="preload" href="{r}assets/fonts/fraunces-normal-300-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{r}assets/fonts/jost-normal-300-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/site.css">
<script>document.documentElement.classList.add("js")</script>
{head_extra}</head>
<body{f' class="{body_class}"' if body_class else ""}>
<a class="skip" href="#main">Vai al contenuto</a>
<header class="site-head{" always-solid" if solid else ""}">
  <div class="wrap">
    <a class="brand" href="{r}index.html" aria-label="BINARIO — home"><img src="{r}assets/img/logo.png" alt="BINARIO" width="1286" height="415"></a>
    <button class="nav-toggle" aria-label="Menu" aria-expanded="false" aria-controls="nav"><span></span><span></span><span></span></button>
    <ul class="nav" id="nav">{nav_html}</ul>
  </div>
</header>
<main id="main">
{body.replace("{R}", r)}
</main>
<footer class="site-foot">
  <div class="wrap">
    <div>
      <img src="{r}assets/img/logo.png" alt="" width="1286" height="415">
      <p class="tag">{TAGLINE}</p>
      <p>Indie rock da Firenze, dal 2017.</p>
    </div>
    <div>
      {social(r)}
      <div class="foot-links"><a href="{r}contatti.html">Scrivici</a><a href="{r}privacy.html">Privacy</a><span>© 2026 BINARIO</span></div>
    </div>
  </div>
</footer>
<script src="{r}assets/site.js" defer></script>
</body>
</html>
'''
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)

# ------------------------------------------------------------------ testi: lettura dalle pagine attuali
def read_lyrics(slug):
    s = open(os.path.join(SRC, "testi", slug + ".html"), encoding="utf-8").read()
    raw = re.search(r'<div class="song-lyrics">(.*?)</div>', s, re.S).group(1)
    raw = raw.replace("<p>", "").replace("</p>", "\n\n")
    blocks, cur, mode, start_mode = [], [], None, None
    for line in raw.split("\n"):
        line = re.sub(r"[ \t]+", " ", line).strip()
        if not line:
            if cur:
                blocks.append((start_mode, cur)); cur = []
            continue
        for tag in ("b", "i"):
            if line.startswith(f"<{tag}>"):
                mode = tag; line = line[3:].strip()
        if not cur:
            start_mode = mode
        closing = None
        for tag in ("b", "i"):
            if line.endswith(f"</{tag}>"):
                closing = tag; line = line[:-4].strip()
        line = line.replace('href="carrefour.html"', 'href="carrefour.html"')
        cur.append(line)
        if closing:
            mode = None
    if cur:
        blocks.append((start_mode, cur))
    out = []
    for m, lines in blocks:
        cls = ' class="rit"' if m == "b" else ' class="spec"' if m == "i" else ""
        out.append(f"<p{cls}>" + "<br>\n".join(lines) + "</p>")
    first = re.sub(r"<[^>]+>", "", blocks[0][1][0])
    if slug == "godot":
        first = "Mi guardo intorno, non c'è nessuno"
    return "\n".join(out), first

LYR = {slug: read_lyrics(slug) for slug, _ in SONGS}
TITLE = dict(SONGS)

def song_list(dark=False, songs=SONGS):
    items = []
    for slug, t in songs:
        first = LYR[slug][1]
        items.append(f'<li><a href="{{R}}testi/{slug}.html"><span><span class="song-t">{e(t)}</span><span class="song-first">{e(first)}…</span></span><span class="go">Leggi →</span></a></li>')
    return f'<ol class="songs{" songs--dark" if dark else ""}">' + "\n".join(items) + "</ol>"

def fmt_date(iso):
    y, m, d = iso.split("-")
    return f"{d}.{m}.{y[2:]}"

def board_rows(evs, past):
    rows = []
    for iso, g, ora, t, luogo, citta, link, internal in evs:
        href = ("{R}" + link) if internal else link
        ext = '' if internal else ' target="_blank" rel="noopener"'
        label = "Biglietto" if internal else "Post"
        rows.append(f'''<tr data-date="{iso}">
  <td class="c-date">{g} {fmt_date(iso)}</td>
  <td class="c-time">{ora or "—"}</td>
  <td class="c-dest">{e(t)}</td>
  <td class="c-place">{e(luogo)} · {e(citta)}</td>
  <td class="c-info"><a href="{href}"{ext}>{label} →</a></td>
</tr>''')
    return "\n".join(rows)

# ------------------------------------------------------------------ HOME
members_html = "\n".join(f'''<li class="rv{' rv-d' + str(i % 3) if i % 3 else ''}"><figure class="member">
  <img src="{{R}}assets/img/{('ig-' if FOTO_SEGNAPOSTO else '') + f}.jpg" alt="{e(n)}, {r.lower()}" width="800" height="1000" loading="lazy">
  <figcaption><span class="nick hand">{e(nick)}</span><span class="name">{e(n)}</span><span class="role">{r}</span></figcaption>
</figure></li>''' for i, (f, n, nick, r) in enumerate(MEMBERS))

LINEUP_CLS = " lineup--ig" if FOTO_SEGNAPOSTO else ""

STORY = [
    ("2017", "La partenza", "Da qualche parte in mezzo alle foreste sassoni, su un treno che collega Berlino a Praga, Jacopo e Andrea decidono di fare una band. Hanno 21 anni, un basso e una chitarra."),
    ("2017 — 2025", "Le coincidenze", "La legge di conservazione della massa vale anche per i Binario: negli anni la band muta, cambia formazione, cambia pelle e suoni. Qualcuno sale, qualcuno scende, qualcuno torna."),
    ("marzo 2026", "Il binario giusto", "La formazione trova la sua quadra. È il momento di uscire dalla sala prove: circolini ARCI, feste di paese, contest. Solo brani originali, in italiano."),
]
stations_html = "\n".join(f'''<li class="station rv{' rv-d' + str(i) if i else ''}"><span class="station-year">{y}</span><h3>{t}</h3><p>{p}</p></li>''' for i, (y, t, p) in enumerate(STORY))

home_body = f'''
<section class="hero">
  <div class="wrap">
    <div>
      <h1 class="sr-only">BINARIO — band indie rock fiorentina</h1>
      <img class="hero-logo rv" src="{{R}}assets/img/logo.png" alt="" width="1286" height="415" fetchpriority="high">
      <ul class="hero-meta rv rv-d1"><li>Indie rock</li><li>Firenze</li><li>Dal 2017</li></ul>
      <p class="h-display rv rv-d1">Canzoni rigorosamente artigianali, vere e <em>quasi sempre inutili</em>.</p>
      <div class="btn-row rv rv-d2">
        <a class="btn" href="#live">Prossime date <span class="arr">→</span></a>
        <a class="btn btn--ghost" href="testi.html">Leggi i testi</a>
      </div>
    </div>
    <figure class="hero-photo rv">
      <img src="{{R}}assets/img/treno.jpg" alt="Paesaggio verde visto dal finestrino di un treno in corsa, con il simbolo del binario disegnato a mano" width="1080" height="1350" fetchpriority="high">
      <figcaption class="hand">da qualche parte tra Berlino e Praga</figcaption>
    </figure>
  </div>
</section>

<section class="section" id="live" style="padding-top:clamp(40px,6vw,80px)">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">Live</p><h2 class="h-display">Partenze &amp; arrivi</h2></div>
      <a class="link-arrow" href="{IG}" target="_blank" rel="noopener">Aggiornamenti su Instagram →</a>
    </div>

    <div class="board rv" id="partenze">
      <div class="board-top"><h3 class="board-title">Partenze <small>prossimi live</small></h3><span class="board-clock" data-clock>--:--</span></div>
      <table>
        <thead><tr><th>Data</th><th>Ora</th><th>Destinazione</th><th>Luogo</th><th></th></tr></thead>
        <tbody>
<!-- Le date si aggiungono in EVENTS nel generatore. Dopo il concerto la riga si sposta da sola negli Arrivi. -->
{board_rows(sorted(ev for ev in EVENTS if ev[0] >= OGGI), False)}
          <tr class="empty"{" hidden" if any(ev[0] >= OGGI for ev in EVENTS) else ""}><td colspan="5"><span class="blink">In arrivo</span>&nbsp;&nbsp; Nuove date in arrivo: stiamo sgranando accordi in sala prove. Resta sintonizzato su <a href="{IG}" target="_blank" rel="noopener">Instagram</a>.</td></tr>
        </tbody>
      </table>
    </div>

    <div class="board board--past rv" id="arrivi">
      <div class="board-top"><h3 class="board-title">Arrivi <small>già suonati</small></h3></div>
      <table>
        <thead><tr><th>Data</th><th>Ora</th><th>Fermata</th><th>Luogo</th><th></th></tr></thead>
        <tbody>
{board_rows([ev for ev in EVENTS if ev[0] < OGGI], True)}
        </tbody>
      </table>
    </div>
  </div>
</section>

<section class="section paper" id="storia">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">La storia</p><h2 class="h-display">Nati su un treno <em>diretto a Praga</em>.</h2></div>
      <a class="link-arrow" href="chi-siamo.html">Tutta la storia →</a>
    </div>
    <ol class="stations">
{stations_html}
    </ol>
    <div class="about-split">
      <figure class="rv">
        <img src="{{R}}assets/img/band-live.jpg" alt="I Binario dal vivo in una sala piena di libri" width="1442" height="808" loading="lazy">
        <figcaption class="hand">sala prove, ma con il pubblico</figcaption>
      </figure>
      <div class="rv rv-d1">
        <p class="pull">Un posto tra rock, indie e cantautorato, dove le canzoni si scrivono a mano.</p>
        <p class="lead">Sei persone, un repertorio solo originale e in italiano. Il nostro habitat naturale: i circolini ARCI e le feste di paese.</p>
        <a class="btn" href="chi-siamo.html">Conosci la band <span class="arr">→</span></a>
      </div>
    </div>
  </div>
</section>

<section class="section" id="band">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">La formazione</p><h2 class="h-display">Sei fermate <em>obbligatorie</em>.</h2></div>
    </div>
    <ul class="lineup{LINEUP_CLS}">
{members_html}
    </ul>
  </div>
</section>

<section class="section paper" id="testi">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">Il quaderno dei testi</p><h2 class="h-display">Canta <em>con noi</em>.</h2></div>
      <p class="lead" style="margin:0">Tutti i testi, da leggere, stampare o tenere sul telefono sotto il palco.</p>
    </div>
    {song_list()}
  </div>
</section>

<section class="section cta">
  <div class="wrap">
    <img class="cta-glyph rv" src="{{R}}assets/img/glyph-yellow.png" alt="" width="319" height="415">
    <h2 class="h-display rv">Vuoi i Binario <em>sul tuo palco</em>?</h2>
    <p class="lead rv rv-d1">Circoli, festival, feste di paese, matrimoni coraggiosi. Scrivici e ci mettiamo in viaggio.</p>
    <div class="btn-row rv rv-d2">
      <a class="btn" href="contatti.html">Scrivici <span class="arr">→</span></a>
      <a class="btn btn--ghost" href="{IG}" target="_blank" rel="noopener">Instagram</a>
    </div>
  </div>
</section>
'''
ld = '''<script type="application/ld+json">
{"@context":"https://schema.org","@type":"MusicGroup","name":"Binario","url":"https://binario.band","logo":"https://binario.band/assets/img/logo.png","image":"https://binario.band/assets/img/og.jpg","description":"Band indie rock fiorentina nata nel 2017. Repertorio originale in italiano tra rock, indie e cantautorato.","foundingDate":"2017","foundingLocation":{"@type":"Place","name":"Firenze"},"genre":["Indie Rock","Cantautorato","Alternative Rock"],"sameAs":["''' + IG + '","' + YT + '","' + FB + '''"],"member":[''' + ",".join(
    f'{{"@type":"OrganizationRole","member":{{"@type":"Person","name":"{n}"}},"roleName":"{r}"}}' for _, n, _, r in MEMBERS) + "]}\n</script>\n"

page("index.html", "BINARIO — band indie rock da Firenze",
     "BINARIO, band indie rock fiorentina dal 2017. Canzoni originali in italiano, rigorosamente artigianali, vere e quasi sempre inutili. Date dei concerti, band e testi.",
     home_body, head_extra=ld)

# ------------------------------------------------------------------ CHI SIAMO
about_body = f'''
<section class="page-head">
  <div class="wrap">
    <a class="crumb" href="{{R}}index.html">← Home</a>
    <p class="eyebrow">La band</p>
    <h1 class="h-display">Partiti in due, <em>arrivati in sei</em>.</h1>
    <p class="lead">Una band fiorentina in continuo movimento, nata nel 2017 da qualche parte su un treno diretto a Praga.</p>
  </div>
</section>
<section class="paper section">
  <div class="wrap">
    <ol class="stations">
{stations_html}
    </ol>
    <div class="about-split">
      <figure class="rv">
        <img src="{{R}}assets/img/band-live.jpg" alt="I Binario dal vivo" width="1442" height="808" loading="lazy">
      </figure>
      <div class="rv rv-d1">
        <p class="pull">Sul palco portiamo canzoni rigorosamente artigianali, vere e quasi sempre inutili.</p>
        <p class="lead">Il repertorio è fatto solo di brani originali in italiano, incastrati da qualche parte tra rock, indie e cantautorato.</p>
      </div>
    </div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="sec-head"><div><p class="eyebrow">La formazione</p><h2 class="h-display">Chi suona <em>cosa</em>.</h2></div></div>
    <ul class="lineup{LINEUP_CLS}">
{members_html}
    </ul>
  </div>
</section>
<section class="section paper cta">
  <div class="wrap">
    <h2 class="h-display">Ci vediamo <em>sotto il palco</em>.</h2>
    <div class="btn-row"><a class="btn" href="{{R}}index.html#live">Prossime date <span class="arr">→</span></a><a class="btn btn--ghost" href="{{R}}contatti.html">Scrivici</a></div>
  </div>
</section>
'''
page("chi-siamo.html", "La band", "Chi sono i BINARIO: band indie rock fiorentina nata nel 2017 su un treno diretto a Praga. Storia e formazione.", about_body, current="band", solid=True)

# ------------------------------------------------------------------ TESTI (indice)
testi_body = f'''
<section class="page-head">
  <div class="wrap">
    <a class="crumb" href="{{R}}index.html">← Home</a>
    <p class="eyebrow">Il quaderno dei testi</p>
    <h1 class="h-display">Canta <em>con noi</em>.</h1>
    <p class="lead">Sette canzoni, scritte a mano. Ogni testo si può ingrandire, leggere in modalità palco o stampare su un foglio A4.</p>
  </div>
</section>
<section class="section paper" style="padding-top:clamp(50px,7vw,90px)">
  <div class="wrap">
    {song_list()}
  </div>
</section>
'''
page("testi.html", "Testi", "I testi delle canzoni dei BINARIO: " + ", ".join(t for _, t in SONGS) + ".", testi_body, current="testi", solid=True)

# ------------------------------------------------------------------ singole canzoni
for i, (slug, t) in enumerate(SONGS):
    prev = SONGS[i - 1] if i > 0 else None
    nxt = SONGS[i + 1] if i < len(SONGS) - 1 else None
    nav = '<nav class="song-nav" aria-label="Altri testi">'
    nav += f'<a href="{prev[0]}.html"><small>← Precedente</small><span>{e(prev[1])}</span></a>' if prev else "<span></span>"
    nav += f'<a class="next" href="{nxt[0]}.html"><small>Successivo →</small><span>{e(nxt[1])}</span></a>' if nxt else '<a class="next" href="../testi.html"><small>Fine del quaderno</small><span>Tutti i testi</span></a>'
    nav += "</nav>"
    body = f'''
<article class="paper lyric-page">
  <div class="lyric-wrap">
    <header class="lyric-head{' has-cover' if slug in COVERS else ''}">
      {f'<img class="lyric-cover" src="../assets/img/{COVERS[slug]}" alt="Copertina di {e(t)}" width="480" height="600">' if slug in COVERS else ''}
      <a class="crumb" href="../testi.html">← Tutti i testi</a>
      <span class="lyric-no">{i + 1:02d} / {len(SONGS):02d}</span>
      <h1>{e(t)}</h1>
      <div class="tools" role="toolbar" aria-label="Opzioni di lettura">
        <button class="tool" data-tool="minus" aria-label="Riduci il testo">A−</button>
        <button class="tool" data-tool="plus" aria-label="Ingrandisci il testo">A+</button>
        <button class="tool" data-tool="stage" aria-pressed="false">Modalità palco</button>
        <button class="tool" data-tool="print">Stampa A4</button>
      </div>
    </header>
    <div class="lyrics">
{LYR[slug][0]}
    </div>
    {nav}
  </div>
</article>
'''
    page(f"testi/{slug}.html", f"{t} (testo)", f"Testo di «{t}» dei BINARIO. {LYR[slug][1]}…", body, current="testi", solid=True)

# ------------------------------------------------------------------ eventi
def event_page(slug, iso, giorno, ora, titolo, luogo, citta, info_label, info_url, map_url, setlist=SETLIST):
    y, m, d = iso.split("-")
    # in scaletta: slug di una canzone (con testo) oppure testo libero, es. una cover (senza link)
    setl = "\n".join(f'<li><a href="../testi/{s}.html">{e(TITLE[s])}</a></li>' if s in TITLE else f'<li><span class="cover">{e(s)}</span></li>' for s in setlist)
    body = f'''
<section class="page-head" style="padding-bottom:clamp(60px,8vw,100px)">
  <div class="wrap" style="max-width:980px">
    <a class="crumb" href="../index.html#live">← Tutte le date</a>
    <div class="ticket rv">
      <div class="ticket-main">
        <div class="ticket-kind"><span>Biglietto · concerto</span><span>N° {y}{m}{d}</span></div>
        <h1>{e(titolo)}</h1>
        <div class="route">
          <div><small>Da</small><b>Firenze</b></div>
          <div class="line" aria-hidden="true"></div>
          <div><small>A</small><b>{e(citta)}</b></div>
        </div>
        <div class="ticket-grid">
          <div><small>Data</small><span>{GIORNI[giorno]} {int(d)} {MESI_LUNGHI[int(m)]} {y}</span></div>
          <div><small>Luogo</small><span>{e(luogo)}</span></div>
          <div><small>Ingresso</small><span>Gratuito</span></div>
        </div>
        <div class="ticket-actions">
          <a class="btn" href="{map_url}" target="_blank" rel="noopener">Mappa <span class="arr">→</span></a>
          <a class="btn btn--ghost" href="{info_url}" target="_blank" rel="noopener">{info_label}</a>
        </div>
      </div>
      <div class="ticket-stub">
        <div class="stub-big"><small>Ore</small>{ora}</div>
        <div class="stub-big"><small>Posto</small>Libero</div>
        <div class="barcode" aria-hidden="true"></div>
      </div>
      <span class="past-stamp" data-past="{iso}" hidden>Già suonato</span>
    </div>
  </div>
</section>
<section class="section" style="padding-top:0">
  <div class="wrap" style="max-width:980px">
    <div class="sec-head"><div><p class="eyebrow">Scaletta della serata</p><h2 class="h-display">Tocca un brano, <em>leggi il testo</em>.</h2></div></div>
    <ol class="setlist">
{setl}
    </ol>
  </div>
</section>
<script>
  (function(){{var s=document.querySelector("[data-past]");if(s&&new Date(s.dataset.past+"T23:59")<new Date())s.hidden=false;}})();
</script>
'''
    page(f"eventi/{slug}.html", f"{titolo} — {GIORNI[giorno]} {int(d)} {MESI_LUNGHI[int(m)]} {y}",
         f"BINARIO live a {citta}, {luogo}: {GIORNI[giorno].lower()} {int(d)} {MESI_LUNGHI[int(m)]} {y}, ore {ora}. Ingresso gratuito. Scaletta e testi della serata.",
         body, current="live", solid=True)

event_page("colli-fiorentini", "2026-12-19", "Sab", "19:00", "Colli Fiorentini 2026 · fuori gara", "Casa del Popolo", "Galluzzo",
           "Il circolo", "https://www.facebook.com/p/Casa-del-Popolo-del-Galluzzo-Circolo-ARCI-100054525111715/",
           "https://maps.app.goo.gl/xW4LVBWmDSgLcPDS8",
           setlist=["dopo_tutto", "silvia", "Monna Lisa (cover)", "carrefour", "godot"])
event_page("fornace-sonora", "2026-07-26", "Dom", "21:30", "Fornace Sonora 2026", "Circolo ARCI Le Fornaci", "Pistoia",
           "Il circolo", "https://www.circololefornaci.it/", "https://maps.app.goo.gl/XDhQvtkNYvWdY7xH9")
event_page("mugello-sonoro", "2026-07-25", "Sab", "21:30", "Mugello Sonoro Music Contest", "Foro Boario", "Borgo San Lorenzo",
           "Evento Facebook", "https://www.facebook.com/permalink.php?story_fbid=pfbid031oZhoe4iAciAzXnfiBs1SJZmiPmh7bYkg45qiFGxrCm65hDkHDixWgVmFz4L1giYl&id=61578601683224",
           "https://maps.app.goo.gl/ubrwG5a6gy4eozcw9")

# ------------------------------------------------------------------ contatti
contact_body = f'''
<section class="page-head">
  <div class="wrap">
    <a class="crumb" href="{{R}}index.html">← Home</a>
    <p class="eyebrow">Contatti</p>
    <h1 class="h-display">Scrivici, <em>rispondiamo</em>.</h1>
  </div>
</section>
<section class="section" style="padding-top:0">
  <div class="wrap contact-grid">
    <div class="contact-aside">
      <p class="lead" style="color:var(--paper)">Vuoi organizzare un live, proporci una data, mandarci un’ingiunzione di pagamento o dirci quanto la musica indie sia sopravvalutata?</p>
      <p>Compila il modulo: il messaggio arriva direttamente a tutta la band. Oppure scrivici a</p>
      <p class="mail"><a data-mail="{EMAIL_U}|{EMAIL_D}" href="#">{EMAIL_U} [chiocciola] {EMAIL_D}</a></p>
      <p>Per le cose veloci c’è anche Instagram.</p>
      {social("{R}")}
    </div>
    <form class="form" action="https://formspree.io/f/xgogrqlk" method="POST">
      <div class="row">
        <div class="field"><label for="name">Nome / locale</label><input id="name" name="name" placeholder="Mario Rossi / Circolo ARCI" required autocomplete="name"></div>
        <div class="field"><label for="email">Email</label><input id="email" type="email" name="email" placeholder="nome@esempio.it" required autocomplete="email"></div>
      </div>
      <div class="field"><label for="motive">Motivo</label>
        <select id="motive" name="motive">
          <option value="Booking / Concerto">Booking / proposta concerto</option>
          <option value="Stampa / Intervista">Stampa / intervista</option>
          <option value="Un saluto">Un saluto / un’opinione</option>
        </select></div>
      <div class="field"><label for="message">Messaggio</label><textarea id="message" name="message" rows="6" placeholder="Scrivi qui…" required></textarea></div>
      <input type="text" name="_gotcha" style="display:none" tabindex="-1" autocomplete="off">
      <div><button class="btn" type="submit">Invia messaggio <span class="arr">→</span></button></div>
      <small>Inviando accetti che i dati del modulo vengano usati solo per risponderti. <a href="{{R}}privacy.html">Privacy</a>.</small>
    </form>
  </div>
</section>
'''
page("contatti.html", "Contatti", "Contatta i BINARIO per booking, concerti, stampa o anche solo per un saluto.", contact_body, current="contatti", solid=True)

# ------------------------------------------------------------------ privacy
privacy_body = '''
<section class="page-head">
  <div class="wrap prose">
    <a class="crumb" href="{R}index.html">← Home</a>
    <p class="eyebrow">Privacy</p>
    <h1 class="h-display">Informativa privacy</h1>
    <p>Questo è un sito informativo. Non usa cookie di profilazione né strumenti di tracciamento o statistiche di terze parti. I caratteri tipografici sono ospitati direttamente sul sito.</p>
    <h2>Modulo di contatto</h2>
    <p>Se ci scrivi tramite il modulo nella pagina Contatti, nome, email e messaggio vengono trasmessi tramite il servizio Formspree e ci arrivano via email. Li usiamo solo per risponderti e non li cediamo a nessuno.</p>
    <h2>Dati di navigazione</h2>
    <p>I sistemi che fanno funzionare il sito acquisiscono, nel normale esercizio, alcuni dati (come gli indirizzi IP) la cui trasmissione è implicita nei protocolli di Internet. Sono gestiti dal provider di hosting solo per motivi tecnici e di sicurezza.</p>
    <h2>Preferenze di lettura</h2>
    <p>Nelle pagine dei testi, la dimensione del carattere e la “modalità palco” vengono ricordate nel tuo browser (localStorage). Non vengono inviate a nessuno.</p>
    <h2>Titolare</h2>
    <p>BINARIO. Per qualsiasi richiesta sui tuoi dati scrivi a <a data-mail="info|binario.band" href="#">info [chiocciola] binario.band</a> o usa la <a href="{R}contatti.html">pagina Contatti</a>.</p>
  </div>
</section>
'''
page("privacy.html", "Privacy", "Informativa privacy del sito dei BINARIO.", privacy_body, solid=True)

# ------------------------------------------------------------------ 404
nf_body = '''
<section class="section cta" style="min-height:70vh;display:grid;place-items:center">
  <div class="wrap">
    <img class="cta-glyph" src="/assets/img/glyph-yellow.png" alt="" width="319" height="415">
    <p class="eyebrow" style="justify-content:center">Errore 404 · binario morto</p>
    <h1 class="h-display">Questa pagina <em>non esiste</em>.</h1>
    <p class="lead">Non è mai esistita, forse non esisterà mai. Dai retta a noi: torna in stazione.</p>
    <div class="btn-row"><a class="btn" href="/">Torna alla home <span class="arr">→</span></a><a class="btn btn--ghost" href="/testi.html">Leggi i testi</a></div>
  </div>
</section>
'''
if not ANTEPRIMA:  # la 404 di GitHub Pages vale solo nella root
    page("404.html", "Pagina non trovata", "Pagina non trovata.", nf_body, solid=True, absolute=True)
print("ok")

# ------------------------------------------------------------------ robots e sitemap
if ANTEPRIMA:
    print("anteprima: niente robots/sitemap"); raise SystemExit
pages = ["", "chi-siamo.html", "testi.html", "contatti.html", "privacy.html", "eventi/fornace-sonora.html", "eventi/mugello-sonoro.html"] + [f"testi/{s}.html" for s, _ in SONGS]
with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in pages:
        f.write(f"  <url><loc>{SITE}/{u}</loc></url>\n")
    f.write("</urlset>\n")
with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8", newline="\n") as f:
    f.write(f"User-agent: *\nDisallow: /old/\nDisallow: /_strumenti/\n\nSitemap: {SITE}/sitemap.xml\n")
print("sitemap ok")
