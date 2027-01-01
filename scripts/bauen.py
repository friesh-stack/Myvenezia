#!/usr/bin/env python3
"""Baut myvenezia.com aus scripts/vorlage.html: je Sprache eine eigene Seite, Impressum, Datenschutz, Sitemap.
Aufruf: python3 scripts/bauen.py"""
import re, json, html, pathlib, datetime
W = pathlib.Path(__file__).resolve().parent.parent
B = 'https://myvenezia.com/'
V = (W/'scripts/vorlage.html').read_text(encoding='utf-8')
SPR = [('it','','Italiano'),('en','en/','English'),('de','de/','Deutsch'),('fr','fr/','Français'),('es','es/','Español'),('zh','zh/','中文')]
NAME, STR, ORT, MAIL = 'Anne Fries', 'Terranova 112', '30142 Burano (VE)', 'info@myvenezia.com'
FOTOS = ['burano-uferplatz-lagune','venedig-canal-grande','burano-bunte-haeuser','burano-kanal-zur-lagune']
CREDIT = '<a href="https://commons.wikimedia.org/wiki/File:Panorama_of_Canal_Grande_and_Ponte_di_Rialto,_Venice_-_September_2017.jpg" target="_blank" rel="noopener">Canal Grande, Martin Falbisoner</a> (<a href="https://creativecommons.org/licenses/by-sa/4.0" target="_blank" rel="noopener">CC BY-SA 4.0</a>) · Burano: myBurano'

def nur(t, l):
    return re.sub(r'<span lang="(\w+)"(?: hidden)?>(.*?)</span>', lambda m: m[2] if m[1]==l else '', t, flags=re.S)
def eins(muster, neu, t, n=1):
    t, k = re.subn(muster, lambda m: neu, t, flags=re.S)
    assert k >= n, muster
    return t

G = V
G = eins(r'<section id="aktuell".*?</section>', '', G)                       # leere News
G = eins(r'<a href="index\.html#aktuell">.*?</a>', '', G)
G = eins(r'<a class="btn" href="#aktuell">.*?</a>', '', G)
G = G.replace('index.html#karte', '#karte').replace('btn btn-rand', 'btn')
G = eins(r'<p class="preis">.*?</p>', '', G)                                 # veraltete Preise
G = eins(r'<div class="slides">.*?</div></div>', '<div class="slides">' + ''.join(f'<div class="slide{" an" if i==0 else ""}" style="background-image:url(\'@R@fotos/{f}.jpg\')"></div>' for i,f in enumerate(FOTOS)) + '</div>', G)
a, b = G.index('<section id="entdecken"'), G.index('<section id="unterkuenfte"')
G = G[:a] + eins(r'<div class="hl-bild"[^>]*></div>', '', G[a:b], 9) + G[b:]  # Inseln ohne eigene Fotos
G = G.replace("fotos/venezia/insel-6.jpg", "@R@fotos/burano-kanal-boote.jpg").replace("fotos/venezia/insel-1.jpg", "@R@fotos/venedig-canal-grande.jpg")
G = G.replace('<a class="hl unterkunft" href="https://myburano.com"', '<a class="hl unterkunft" href="https://myburano.com/burano/"', 1)
i = G.index('<a class="hl unterkunft" href="https://myburano.com" '); j = G.index('</a>', i)
vl = G[i:j].replace('<a class="hl unterkunft" href="https://myburano.com" target="_blank" rel="noopener">', '<div class="hl unterkunft">')
vl = re.sub(r' · (<span lang="\w+"(?: hidden)?>[^<]*</span>)+ →', '', vl)
G = G[:i] + vl + '</div>' + G[j+4:]
G = eins(r'<div class="langs viele">.*?</div>', '@SPR@', G)
k = G.index('<p class="credits">'); k2 = G.index('</p>', k)
G = G[:k] + re.match(r'<p class="credits">(?:<span[^>]*>[^<]*</span>)+: ', G[k:k2])[0] + CREDIT + G[k2:]
G = G.replace('href="assets/', 'href="@R@assets/').replace('src="assets/', 'src="@R@assets/').replace('href="impressum.html"', 'href="@R@impressum.html"').replace('href="datenschutz.html"', 'href="@R@datenschutz.html"').replace('class="logo" href="index.html"', 'class="logo" href="#"')
STIL = '.sprachen{display:flex;flex-wrap:wrap;gap:2px}.sprachen a{padding:6px 8px;color:var(--ink);text-decoration:none;font-size:.9rem}.sprachen a[aria-current]{font-weight:600;color:var(--brand)}'

def leiste(l, r): return '<div class="sprachen">' + ''.join(f'<a href="{r}{p}index.html" hreflang="{x}"{" aria-current=true" if x==l else ""}>{n}</a>' for x,p,n in SPR) + '</div>'

def seite(l, pfad):
    r = '../' if pfad else ''
    t = nur(G, l).replace('@SPR@', leiste(l, r)).replace('@R@', r)
    t = re.sub(r'(<h1>.*?</h1>\s*<p>)(.*?)(?: – |——)[^<]*(</p>)', lambda m: m[1]+m[2]+('。' if l=='zh' else '.')+m[3], t, count=1, flags=re.S)  # Hinweis auf News entfällt
    h1 = re.search(r'<h1>(.*?)</h1>\s*<p>(.*?)</p>', t, re.S)
    titel, desc, url = 'myVenezia – ' + h1[1], h1[2], B + pfad
    alt = ''.join(f'<link rel="alternate" hreflang="{x}" href="{B}{p}">\n' for x,p,_ in SPR) + f'<link rel="alternate" hreflang="x-default" href="{B}en/">\n'
    ld = json.dumps({'@context':'https://schema.org','@type':'WebSite','name':'myVenezia','url':B,'inLanguage':[x for x,_,_ in SPR]}, ensure_ascii=False)
    kopf = f'''<!DOCTYPE html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titel}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}">
{alt}<meta property="og:title" content="{titel}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:image" content="{B}fotos/vorschau.jpg">
<meta name="theme-color" content="#1d4f73">
<link rel="icon" href="{r}assets/symbole/favicon.ico">
<link rel="stylesheet" href="{r}assets/portal.css">
<style>:root{{--brand:#1B6CA8;--accent:#D9534F}}{STIL}</style>
<script type="application/ld+json">{ld}</script>
</head>'''
    t = kopf + t[t.index('</head>')+7:]
    (W/pfad).mkdir(exist_ok=True); (W/pfad/'index.html').write_text(t, encoding='utf-8')
    return url

def recht(datei, titel, inhalt):
    (W/datei).write_text(f'''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titel} – myVenezia</title>
<link rel="canonical" href="{B}{datei}">
<link rel="icon" href="assets/symbole/favicon.ico">
<link rel="stylesheet" href="assets/portal.css">
<style>:root{{--brand:#1B6CA8;--accent:#D9534F}}</style>
</head>
<body>
<header class="kopf"><a class="logo" href="index.html">myVenezia</a></header>
<main class="block recht">{inhalt}</main>
<footer class="fuss"><p><a href="impressum.html">Note legali / Impressum</a> · <a href="datenschutz.html">Privacy / Datenschutz</a></p></footer>
</body>
</html>
''', encoding='utf-8')

ADR = f'<p>{NAME}<br>{STR}<br>{ORT}<br>Italia</p><p>E-mail: <a href="mailto:{MAIL}">{MAIL}</a></p>'
DS = {
 'Informativa sulla privacy': ('Titolare del trattamento', ['Il sito non usa cookie e non crea profili. Caratteri, mappa e foto sono sul nostro spazio web.','Hosting: GitHub Pages (GitHub Inc., USA). GitHub tratta i dati tecnici necessari, come indirizzo IP, orario e pagina richiesta, per mostrare il sito in sicurezza (art. 6, par. 1, lett. f GDPR). Il trasferimento negli USA si basa sul Data Privacy Framework o su clausole contrattuali tipo.','Mappa: solo dopo il clic su “Carica mappa” il browser scarica le immagini dai server della OpenStreetMap Foundation (Regno Unito) e trasmette l’indirizzo IP (art. 6, par. 1, lett. a GDPR).','E-mail: se ci scrivete, usiamo i vostri dati solo per rispondere (art. 6, par. 1, lett. b GDPR).','Avete diritto di accesso, rettifica, cancellazione, limitazione, portabilità e opposizione, e di reclamo al Garante per la protezione dei dati personali.']),
 'Datenschutzerklärung': ('Verantwortlich', ['Die Website setzt keine Cookies und bildet keine Nutzerprofile. Schriften, Kartenbibliothek und Fotos liegen auf unserem eigenen Webspace.','Hosting: GitHub Pages (GitHub Inc., USA). GitHub verarbeitet technisch notwendige Daten wie IP-Adresse, Zeitpunkt und aufgerufene Seite, um die Seite sicher auszuliefern (Art. 6 Abs. 1 lit. f DSGVO). Grundlage der Übermittlung in die USA sind das Data Privacy Framework bzw. Standardvertragsklauseln.','Karte: Erst nach Klick auf „Karte laden“ ruft Ihr Browser Kartenbilder bei der OpenStreetMap Foundation (Vereinigtes Königreich) ab und überträgt Ihre IP-Adresse (Art. 6 Abs. 1 lit. a DSGVO).','E-Mail: Wenn Sie uns schreiben, nutzen wir Ihre Angaben nur für die Antwort (Art. 6 Abs. 1 lit. b DSGVO).','Sie haben das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung, Datenübertragbarkeit und Widerspruch sowie auf Beschwerde bei einer Datenschutz-Aufsichtsbehörde.']),
 'Privacy notice': ('Controller', ['This website sets no cookies and builds no profiles. Fonts, map library and photos are served from our own web space.','Hosting: GitHub Pages (GitHub Inc., USA). GitHub processes technical data such as IP address, time and page requested to deliver the site securely (Art. 6(1)(f) GDPR). Transfers to the USA rely on the Data Privacy Framework or standard contractual clauses.','Map: only after you click “Load map” does your browser fetch map images from the OpenStreetMap Foundation (United Kingdom) and transmit your IP address (Art. 6(1)(a) GDPR).','Email: if you write to us, we use your details only to reply (Art. 6(1)(b) GDPR).','You have the right to access, rectification, erasure, restriction, portability and objection, and to complain to a data protection authority.'])}

if __name__ == '__main__':
    urls = [seite(l, p) for l,p,_ in SPR]
    recht('impressum.html', 'Note legali', '<h1>Note legali / Impressum / Legal notice</h1>' + ADR)
    recht('datenschutz.html', 'Privacy', ''.join(f'<h1>{k}</h1><h2>{v[0]}</h2>{ADR}' + ''.join(f'<p>{x}</p>' for x in v[1]) for k,v in DS.items()))
    h = datetime.date.today().isoformat()
    (W/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{u}</loc><lastmod>{h}</lastmod></url>\n' for u in urls) + '</urlset>\n')
    (W/'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {B}sitemap.xml\n')
