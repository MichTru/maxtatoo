import argparse
import base64
import html
import json
import mimetypes
import re
import shutil
import struct
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'src'
MEDIA = ROOT / 'media'
DIST = ROOT / 'dist'
data = json.loads((SOURCE / 'catalogo.json').read_text())
studio = data['studio']
works = data['works']
categories = data['categories']
title = 'The Max Tattoo · Max Rambelli, tatuatore a Lugo'
description = 'Max Rambelli, tatuatore a Lugo (Ravenna) dal 1995. Esplora i suoi lavori Japan, Traditional e Cover-up e racconta il tuo progetto.'

def escape(value):
    return html.escape(str(value), quote=True)

def fill(text, values):
    for key, value in values.items():
        text = text.replace('@@' + key + '@@', str(value))
    return text

def route(slug):
    return '/lavori/' + slug + '/'

@lru_cache
def dimensions(name):
    raw = (MEDIA / name).read_bytes()
    if raw[12:16] == b'VP8X':
        return (int.from_bytes(raw[24:27], 'little') + 1, int.from_bytes(raw[27:30], 'little') + 1)
    if raw[12:16] == b'VP8 ' and raw[23:26] == b'\x9d\x01\x2a':
        return tuple(v & 0x3fff for v in struct.unpack_from('<HH', raw, 26))
    raise ValueError(f'Formato WebP sconosciuto: {name}')

def image(slug, alt, classes='', thumb=False):
    name = slug + '.webp'
    width, height = dimensions(name)
    responsive = ''
    smaller = slug + '-480.webp'
    if thumb and (MEDIA / smaller).is_file():
        small_width, _ = dimensions(smaller)
        responsive = f' srcset="@@media@@{smaller} {small_width}w, @@media@@{name} {width}w" sizes="(max-width: 700px) 48vw, 46vw"'
    return (f'<img class="{escape(classes)}" src="@@media@@{name}"{responsive} '
            f'width="{width}" height="{height}" alt="{escape(alt)}" loading="lazy">')

def request_form(work=None, production=""):
    caption = f'{work["title"]} — {categories[work["category"]]}' if work else ''
    reference = f'{caption} ({production}{route(work["slug"])})' if work and production else caption
    reference_label = f'<p class="reference">Riferimento: {escape(caption)}</p>' if work else ''
    return f'''<form class="request-form" data-number="{studio['whatsapp']}" data-reference="{escape(reference)}">
    {reference_label}
    <label>La tua idea <textarea name="idea" required maxlength="650" placeholder="Soggetto, stile o quello che hai in mente"></textarea></label>
    <div class="form-row"><label>Zona <span>(facoltativa)</span><input name="zone" maxlength="80" placeholder="Es. avambraccio"></label>
    <label>Dimensione <span>(facoltativa)</span><input name="size" maxlength="80" placeholder="Es. circa 12 cm"></label></div>
    <button class="button primary" type="submit" data-prepare hidden>Rivedi la richiesta</button>
    <p class="form-help">Potrai rileggere il testo e aggiungere foto in WhatsApp.</p>
    <p class="form-result" role="status" hidden></p>
    <div class="draft-panel" hidden><p class="draft-title">La tua richiesta è pronta</p><label>Messaggio da inviare<textarea class="message-draft" maxlength="1900"></textarea></label>
    <div class="actions"><a class="button primary whatsapp-link" href="https://wa.me/{studio['whatsapp']}">Apri WhatsApp</a><button type="button" class="button outline" data-copy>Copia testo</button><button type="button" class="text-link draft-edit" data-edit>Modifica i dettagli</button></div></div>
    <noscript><p>Per inviare la richiesta, usa il modulo ufficiale dello studio.</p></noscript></form>'''

def card(work):
    slug = work['slug']
    return (f'<article class="work" data-category="{work["category"]}" data-work="{slug}">'
            f'<a href="@@project:{slug}@@"><figure>{image(slug, work["alt"], "portrait", True)}</figure>'
            f'<div class="work-meta"><div><span>{escape(categories[work["category"]])}</span><h3>{escape(work["title"])}</h3></div><b class="work-open" aria-hidden="true">+</b></div></a></article>')

def home_markup():
    faq = ''.join(f'<details><summary>{escape(question)}</summary><p>{escape(answer)}</p></details>' for question, answer in data['faq'])
    filters = ''.join(f'<button data-filter="{key}" aria-pressed="false">{escape(value)}</button>' for key, value in categories.items())
    source = (SOURCE / 'home.html').read_text()
    return fill(source, {**studio, 'faq': faq, 'filters': filters, 'cards': ''.join(map(card, works)), 'form':request_form()})

def project_markup(work, single=False, production=""):
    slug = work['slug']
    pictures = [(slug, work['alt'])]
    if slug == 'cover-up-sul-braccio':
        pictures += [('cover-dopo', 'Dettaglio del cover-up finito sul braccio')]
    links = ''.join(f'<a href="@@media@@{name}.webp" data-photo data-alt="{escape(alt)}" aria-label="Ingrandisci la foto: {escape(alt)}">{image(name,alt)}</a>' for name, alt in pictures)
    source = (SOURCE / 'project.html').read_text()
    if single:
        source = source.replace('<h1>', '<h1 tabindex="-1">')
    return fill(source, {
        'category': escape(categories[work['category']]),
        'title': escape(work['title']), 'note': escape(work['note']),
        'placement': ' · ' + escape(work['placement']) if work.get('placement') else '',
        'booking': studio['booking'], 'form': request_form(work, production), 'photolink':links,
    })

def metadata(page_title, desc, path, cover, production):
    url = production.rstrip('/') + path if production else ''
    canonical = f'<link rel="canonical" href="{escape(url)}">' if url else '<meta name="robots" content="noindex,nofollow">'
    og_image = f'<meta property="og:image" content="{escape(production.rstrip("/") + "/media/" + cover)}"><meta property="og:url" content="{escape(url)}">' if url else ''
    structured = {'@context':'https://schema.org','@type':'TattooParlor',
                  'name':studio['name'],'url': production,'telephone': studio['phone'],
                  'sameAs':[studio['instagram'],studio['facebook']],
                  'image':production.rstrip('/') + '/media/' + cover if production else None,
                  'address':{'@type':'PostalAddress','streetAddress':studio['street'],'addressLocality':'Lugo',
                             'addressRegion':'RA','postalCode':'48022','addressCountry':'IT'}}
    schema = f'<script type="application/ld+json">{json.dumps(structured,ensure_ascii=False)}</script>' if url else ''
    return f'''<title>{escape(page_title)}</title><meta name="description" content="{escape(desc)}">
    {canonical}<meta name="theme-color" content="#181715"><meta property="og:type" content="website">
    <meta property="og:locale" content="it_IT"><meta property="og:title" content="{escape(page_title)}">
    <meta property="og:description" content="{escape(desc)}">{og_image}{schema}'''

def page(body, page_title=title, desc=description, path='/', cover='maschera-sul-torso.webp', production='', single=False):
    home = '' if single else '/'
    if single:
        styles = '<style>' + (SOURCE / 'design.css').read_text() + '</style>'
        scripts = '<script>' + (SOURCE / 'site.js').read_text() + '</script>'
    else:
        styles = '<link rel="stylesheet" href="/site.css">'
        scripts = '<script src="/site.js" defer></script>'
    page_html = f'''<!doctype html>
<html lang="it" class="no-js">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{metadata(page_title,desc,path,cover,production)}{styles}</head>
<body data-single="{str(single).lower()}" data-title="{escape(title)}">
<a class="skip" href="#contenuto">Vai al contenuto</a>
<header class="header"><div class="shell header-inner">
<a class="logo" href="{home or '#inizio'}" aria-label="The Max Tattoo, homepage"><img src="@@media@@logo.png" width="119" height="46" alt="The Max Tattoo"></a>
<button class="menu-toggle" aria-expanded="false" aria-controls="menu" type="button">Menu</button>
<nav id="menu" class="main-nav" aria-label="Menu principale"><a href="{home}#portfolio">Portfolio</a><a href="{home}#studio">Lo studio</a><a href="{home}#faq">FAQ</a></nav>
<a class="button primary header-cta" href="#richiesta" data-request-target>Richiedi un appuntamento</a>
</div></header>
<main id="contenuto" tabindex="-1">{body}</main>
<footer class="shell footer"><span>The Max Tattoo di Max Rambelli · P. IVA {studio['vat']}</span><nav aria-label="Link dello studio"><a href="{studio['instagram']}">Instagram</a><a href="{studio['facebook']}">Facebook</a><a href="{studio['booking']}">Modulo ufficiale</a></nav></footer>
<aside class="mobile-cta" hidden aria-label="Azioni rapide"><a class="button outline" href="{home}#portfolio">Lavori</a><a class="button primary" href="#richiesta" data-request-target>Richiedi un appuntamento</a></aside>
<dialog class="photo-dialog" aria-label="Foto del tatuaggio"><div class="photo-tools"><div><button type="button" data-step="-1">Precedente</button><button type="button" data-step="1">Successiva</button><button type="button" data-zoom aria-pressed="false">Ingrandisci</button></div><form method="dialog"><button autofocus>Chiudi</button></form></div><img alt=""><p class="photo-label"></p></dialog>
{scripts}
</body></html>'''
    page_html = page_html.replace('id="richiesta"', 'id="richiesta" data-request')
    page_html = fill(page_html, {'home':home})
    for work in works:
        slug = work['slug']
        page_html = page_html.replace('@@project:' + slug + '@@', '#lavoro-' + slug if single else route(slug))
    if not single:
        return page_html.replace('@@media@@','/media/')
    return re.sub(r'@@media@@([\w.-]+)', lambda match: inline_asset(match[1]), page_html)

@lru_cache
def inline_asset(name):
    mime = mimetypes.guess_type(name)[0] or 'application/octet-stream'
    return 'data:' + mime + ';base64,' + base64.b64encode((MEDIA / name).read_bytes()).decode()

def save(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--production', metavar='HTTPS_ORIGIN', default='')
    parser.add_argument('--preview-file', type=Path)
    args = parser.parse_args()
    production = args.production.rstrip('/')
    if production:
        parsed = urlparse(production)
        if parsed.scheme != 'https' or not parsed.hostname or parsed.path or parsed.query or parsed.fragment or parsed.username:
            parser.error('Usa un’origine HTTPS senza percorso, ad esempio https://themaxtattoo.com.')
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(MEDIA, DIST / 'media')
    save(DIST / 'site.css', (SOURCE / 'design.css').read_text().replace('@@media@@','/media/'))
    save(DIST / 'site.js', (SOURCE / 'site.js').read_text())
    home = home_markup()
    save(DIST / 'index.html', page(home, production=production))
    for work in works:
        slug = work['slug']
        url = route(slug)
        save(DIST / url.strip('/') / 'index.html', page(project_markup(work, production=production), work['title'] + ' · The Max Tattoo',
             work['note'], url, slug + '.webp', production))
    if production:
        paths = ['/'] + [route(work['slug']) for work in works]
        sitemap = '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(
            '<url><loc>' + escape(production + path) + '</loc></url>' for path in paths) + '</urlset>'
        save(DIST / 'sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n' + sitemap)
        save(DIST / 'robots.txt', 'User-agent: *\nAllow: /\nSitemap: ' + production + '/sitemap.xml\n')
    else:
        save(DIST / 'robots.txt', 'User-agent: *\nDisallow: /\n')
        save(DIST / '_headers', '/*\n  X-Robots-Tag: noindex, nofollow\n')
    if args.preview_file:
        views = []
        for work in works:
            project = project_markup(work, True).replace('id="richiesta"', 'id="richiesta-' + work['slug'] + '" data-request')
            project = project.replace('href="#richiesta"', 'href="#richiesta-' + work['slug'] + '" data-request-target')
            views.append(f'<section id="lavoro-{work["slug"]}" data-project-view data-title="{escape(work["title"])}" hidden>{project}</section>')
        standalone = '<div id="inizio" data-home>' + home + '</div>' + ''.join(views)
        save(args.preview_file, page(standalone, single=True))

if __name__ == '__main__':
    main()
