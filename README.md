# NanziowTv-VIP

Addon Kodi indipendente — ID: plugin.video.nanziowtv.vip.

## Versione 0.4.0
Menu multisezione configurabile, cataloghi JSON per categoria, playlist M3U, EPG XMLTV, radio JSON e resolver locale sicuro per URL diretti HTTP/HTTPS.

## Funzioni disponibili
- Sezioni Sport, Live TV, Film e On Demand, Radio, Webcam, Area personale e Assistenza.
- URL JSON configurabili separatamente per categoria.
- Compatibilità con cataloghi JSON legacy: cartelle, sotto-menu inline, gruppi channels, messaggi e flussi radio.
- Lettura M3U e associazione EPG XMLTV now/next.
- Configurazione opt-in di PVR IPTV Simple già installato.
- I cataloghi vengono riletti quando la relativa sezione viene aperta; non viene eseguito codice Python remoto.

## Limiti dichiarati
Il resolver 0.4.0 gestisce soltanto URL diretti HTTP/HTTPS. Non include scraping generico, bypass DRM/CAPTCHA/paywall, autenticazioni non autorizzate, magnet, AceStream o MPD protetti. La presenza di una categoria non significa che esista già un catalogo funzionante.

## Installazione e aggiornamenti
Installa lo ZIP tramite Kodi o aggiungi la repository ufficiale:
https://NANZIOW.github.io/NanziowTv-VIP-Repo/

Le modifiche ai cataloghi remoti sono visibili alla successiva apertura della categoria. Le modifiche al codice richiedono una nuova release NanziowTv-VIP distribuita dal repository Kodi indipendente. Non vengono eseguiti aggiornamenti di codice da server esterni.

## Fonti, attribuzioni e licenze
I cataloghi esterni mantengono la provenienza e le condizioni dei rispettivi titolari. Alcuni endpoint preconfigurati sono servizi condivisi di terzi e possono essere sostituiti con URL autorizzati nelle impostazioni. Non si presume che i contenuti siano redistribuibili. Eventuale codice derivato da componenti GPL mantiene copyright, attribuzioni e obblighi della licenza applicabile.

## Repository
- Codice: https://github.com/NANZIOW/NanziowTV-VIP
- Distribuzione Kodi: https://github.com/NANZIOW/NanziowTv-VIP-Repo
