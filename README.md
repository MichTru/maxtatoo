# The Max Tattoo

Sito statico in italiano, con homepage, schede raggiungibili via URL, portfolio filtrabile, fotografie ingrandibili e richiesta appuntamento. Python 3 e un browser bastano per lavorarci. Il progetto usa HTML, CSS e JavaScript senza dipendenze esterne.

## Aprire e modificare

```sh
python3 build.py --preview-file The-Max-Tattoo-Demo.html
python3 -m http.server 8080 --directory dist
```

Apri [localhost:8080](http://localhost:8080). Il file HTML autonomo funziona anche separatamente e usa ancore per le schede. L’output in `dist/` usa URL veri come `/lavori/cover-up-sul-braccio/`. Ogni build rigenera `dist/`.

- `src/catalogo.json` contiene lavori, categorie, recapiti e FAQ. Ogni lavoro ha slug unico, titolo, categoria, testo alternativo, nota descrittiva e zona facoltativa.
- Per aggiungere un lavoro, inserisci in `media/` un WebP con lo stesso slug, ad esempio `nuovo-progetto.webp`. Puoi aggiungere `nuovo-progetto-480.webp` per schermi più piccoli. Aggiungi la voce in `src/catalogo.json` e rigenera.
- La sequenza in homepage usa i due ritagli del cover-up documentato. Foto, descrizioni e diritti d’uso vanno approvati con Max prima della pubblicazione.
- `src/home.html` e `src/project.html` contengono le due strutture. `src/design.css` e `src/site.js` gestiscono stile e interazioni.
- Il font Barlow Condensed è distribuito con la sua licenza OFL.

## Richieste

Il sito prepara una bozza locale, modificabile e copiabile. Da una scheda, il messaggio include titolo e stile e, con una build di produzione, il collegamento al lavoro. L’utente apre WhatsApp e sceglie se inviare o aggiungere immagini. Il numero compare nel modulo ufficiale come recapito mobile associato a WhatsApp. Il link «Apri il modulo ufficiale dello studio» resta disponibile. Confermare con Max che il contatto diretto su WhatsApp sia il canale che desidera proporre.

## Pubblicazione dopo autorizzazione

1. Confermare foto, liberatorie, titoli descrittivi, recapiti, orari pubblicati e uso di WhatsApp. Per aggiornare il testo legale valutare chi gestirà i dati e come verranno trattati nei canali esterni.
2. Generare in staging una build di prova e controllare i percorsi sul dominio previsto. Usare l'opzione di produzione soltanto per l'output che deve essere indicizzabile.
3. Eseguire `python3 build.py --production https://themaxtattoo.com`. Il comando genera canonical, metadati social, dati strutturati, robots e sitemap. Servire `dist/` come document root, con HTTPS e supporto agli index delle sottocartelle.
4. Far convivere l’output statico con le pagine WordPress elencate in `migrazione.csv`. Il modulo in `/prenotazioni/` deve continuare a raggiungere l’installazione WordPress e le sue risorse finché Max lo usa. Verificare foto, CSS, allegati, form e URL in staging. Un caricamento di `dist/` al posto di tutto WordPress farebbe sparire quelle pagine.
5. Con autorizzazione e accessi, distribuire, applicare le regole del piano di migrazione, verificare gli status HTTP, poi inviare la sitemap per la proprietà verificata in Search Console. Le build di demo includono noindex e blocco crawler. Su hosting compatibile, `_headers` aggiunge X-Robots-Tag. Noindex e robots non sostituiscono un controllo accessi.

## Audit e scelte

La homepage ufficiale documenta Max Rambelli, l’apertura a Lugo nel 1995 e il lavoro tra Japan, old school, cover-up e pittura. Il portfolio WordPress contiene più categorie e pagine rispetto alla selezione della demo. Il suo modulo ufficiale richiede sin dall’inizio dati, disponibilità e allegati. L’anteprima propone una prima conversazione più breve e lascia il modulo accessibile.

Fonte dei contenuti e delle foto: homepage, galleria, contatti e prenotazioni su [themaxtattoo.com](https://themaxtattoo.com). Instagram e Facebook provengono dai link pubblicati sul sito ufficiale. Orari e sedi vanno ricontrollati prima del lancio.

Gli intenti osservati nei risultati locali riguardano il tatuatore a Lugo, il tipo di tatuaggio, il cover-up, la posizione e l’appuntamento. Homepage e schede riflettono questi intenti. La ricerca è qualitativa e non misura i volumi.

La fotografia della hero è un lavoro autentico, con ritaglio mobile. La sequenza in scroll mostra il prima e il dopo con due ritagli dell’archivio. I contenuti restano visibili con movimento ridotto. In assenza di girati originali confermati, foto di guarigione e flash disponibili, quelle sezioni e i loop video restano fuori dalla demo.

## Verifiche

- Build demo e produzione di prova, sintassi JavaScript, immagini, URL interni e metadati. La produzione è stata generata solo per verificare l’output.
- Chromium desktop e viewport da 375, 390, 768 e 1440 px, con controllo di larghezza della pagina, caricamento della hero, CTA iniziali e menu mobile.
- Filtri, lightbox con tastiera, zoom, ritorno alla selezione, bozza con accenti e riferimento, e flusso di richiesta in HTML autonomo. La bozza è stata verificata senza inviarla.
- Restano da verificare Safari iOS e Chrome Android su dispositivi fisici, tastiera iOS, movimento ridotto in browser, rete mobile simulata e misure CWV su un hosting reale. Il sito non raccoglie analytics.

## GitHub Pages

La demo per GitHub Pages è in `docs/`. Rigenerala con `python3 build_pages.py`.
In Settings → Pages scegli **Deploy from a branch**, ramo **main**, cartella **/docs**.
L’indirizzo previsto è [michtru.github.io/maxtatoo/](https://michtru.github.io/maxtatoo/).
