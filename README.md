# NanziowTv-VIP

Addon Kodi indipendente — ID: `plugin.video.nanziowtv.vip`.

## Versione 0.4.2
Menu multisezione configurabile, cataloghi JSON per categoria, playlist M3U, EPG XMLTV, radio JSON, resolver locale per URL diretti HTTP/HTTPS, preferiti e cronologia riproduzioni salvati sul dispositivo Kodi.

## Funzioni
- Sezioni Sport, Live TV, Film e On Demand, Radio, Webcam, Area personale e Assistenza.
- URL JSON configurabili separatamente per categoria.
- Compatibilità con cataloghi JSON legacy: cartelle, sotto-menu inline, gruppi channels, messaggi e flussi radio.
- Lettura M3U e associazione EPG XMLTV now/next.
- Preferiti accessibili dal menu contestuale dei contenuti e persistenti nel profilo Kodi.
- Cronologia locale delle ultime 100 riproduzioni, con deduplicazione.
- Configurazione opt-in di PVR IPTV Simple già installato.
- I cataloghi MandraKodi pubblici configurati (menu principale, On Demand e Radio) vengono riletti all'apertura; non viene eseguito codice Python remoto.
- Un workflow controlla ogni 6 ore le revisioni di launcher.py, myResolver.py e dei principali cataloghi MandraKodi. Quando rileva modifiche apre una segnalazione per revisione e porting, senza installare codice upstream alla cieca.

## Limiti dichiarati
Il resolver gestisce soltanto URL diretti HTTP/HTTPS. Non include scraping generico, bypass DRM/CAPTCHA/paywall, autenticazioni non autorizzate, magnet, AceStream o MPD protetti. La presenza di una categoria non significa che esista già un catalogo funzionante.

## Installazione e aggiornamenti
Installa lo ZIP tramite Kodi o aggiungi la repository ufficiale:
https://NANZIOW.github.io/NanziowTv-VIP-Repo/

Le modifiche ai cataloghi remoti sono visibili alla successiva apertura della categoria. Le modifiche al codice richiedono una nuova release NanziowTv-VIP distribuita dal repository Kodi indipendente. Il monitor upstream avvisa quando cambia il resolver o il launcher; il porting viene verificato e testato prima della release. Non vengono eseguiti aggiornamenti di codice da server esterni.

## Privacy e dati locali
Preferiti e cronologia sono salvati nel profilo locale dell'addon Kodi. Non sono caricati automaticamente su server esterni. Le richieste ai cataloghi e ai flussi contattano i rispettivi host e possono essere registrate dai servizi destinatari.

## Fonti, attribuzioni e licenze
I cataloghi esterni mantengono la provenienza e le condizioni dei rispettivi titolari. Alcuni endpoint preconfigurati sono servizi condivisi di terzi e possono essere sostituiti con URL autorizzati nelle impostazioni. Non si presume che i contenuti siano redistribuibili. Eventuale codice derivato da componenti GPL mantiene copyright, attribuzioni e obblighi della licenza applicabile.

## Repository
- Codice: https://github.com/NANZIOW/NanziowTV-VIP
- Distribuzione Kodi: https://github.com/NANZIOW/NanziowTv-VIP-Repo
