# Mappatura MandraKodi → NanziowTv-VIP

Analisi basata sui file pubblici di `mandrakodi/mandrakodi.github.io` letti il 27 dicembre 2026: `default.py`, `launcher.py`, `myResolver.py`, `data/disclaimer.json`, `pcf.xml` e `pfc_win.xml`. Il repository contiene inoltre cataloghi e risorse remoti che possono cambiare indipendentemente dal codice.

## Architettura e funzioni individuate

| Area MandraKodi | Punti d'ingresso individuati | Stato NanziowTv-VIP |
|---|---|---|
| Menu JSON dinamico | `getSource`, `getExternalJson`, `jsonToItems` | Compatibilità `legacy_catalog.py`: catalogo MandraKodi pubblico preconfigurato, cartelle remote, messaggi `showMsg@@`, gruppi `channels` e link HTTP(S) diretti |
| Canali IPTV | `jsonToChannels`, `channelToItems`, `m3u2json` | Playlist M3U HTTP(S) già supportata dal core Nanziow |
| EPG / PVR | `getPvr`, `setPvr`, `epgInfo` nel resolver | XMLTV now/next disponibile per M3U con `tvg-id`; configurazione PVR IPTV Simple disponibile in modo opt-in, senza installare o abilitare automaticamente add-on esterni |
| Ricerca | `aceSearch`, `bing`, `imdb`, `imdbList` | Da implementare con API e cataloghi autorizzati |
| Sport / eventi / replay | `createSportMenu`, `daddyLiveMenu`, `sportsonlineMenu`, `tennisReplayMenu`, `ppvMenu`, funzioni replay per NFL/UFC/MLB/NBA/F1 | Da implementare solo con feed e diritti di distribuzione verificabili |
| Film / serie / anime | `cb01`, `toonIta`, `vixsrc`, `get_tmdb_video`, `get_tmdb_episode_video`, `scws` e funzioni correlate | Da implementare tramite cataloghi/API legittimi; nessun bypass DRM |
| Radio / webcam | `webcam`, `webcam2`, `webcamPlay` e cataloghi JSON remoti | **Radio JSON integrata in 0.3.9**: legge gruppi e stazioni `radio.json`, nomi, gruppi, loghi e `StreamUrl` HTTP(S). Webcam ancora da portare con fonti autorizzate |
| Resolver e scraper | oltre 100 funzioni in `myResolver.py` | Audit del file upstream eseguito: presenti resolver per link diretti, YouTube, embed/scraper, token/sessioni, CAPTCHA e servizi con DRM. Nessun porting indiscriminato. Da portare solo resolver diretti o documentati per servizi autorizzati; esclusi bypass CAPTCHA/DRM/paywall e accessi autenticati non autorizzati |
| Player esterni | `pcf.xml`, `pfc_win.xml`, varianti Android/TV/Web | Da portare come profili opzionali dopo test per piattaforma; nessuna installazione APK automatica |
| Diagnostica e supporto | `checkDns`, `checkPluginInstalled`, `checkMsgOnLog`, `uploadLog`, `getIPAddress` | Da ricostruire in forma privacy-preserving; nessun invio automatico di log o identificativi |
| Aggiornamento codice | `updateCode`, `reloadDefault`, `checkResolver` | Sostituito dal repository ufficiale NanziowTv-VIP e dal suo workflow di pubblicazione |

## Interoperabilità introdotta nella 0.3.0

- Impostazione facoltativa **URL catalogo JSON compatibile**.
- Lettura JSON con limite di 2 MiB e timeout.
- Solo URL HTTP/HTTPS; rifiutati credenziali incorporate e redirect verso schemi diversi.
- Le voci `externallink` / `externallink2` diventano cartelle remote.
- I link `link` HTTP/HTTPS diretti diventano voci riproducibili.
- Le voci che richiedono `myresolve`, AceStream locale, magnet, F4M, MPD o resolver speciali vengono segnalate come non importate: non vengono eseguiti codice remoto né bypass di protezioni.

## Sicurezza, licenze e limiti

Il codice upstream dichiara GPL v3 in più file. Prima di redistribuire codice derivato occorre conservare copyright, attribuzioni, testo della licenza e gli avvisi delle dipendenze; questo progetto mantiene un'identità e un repository indipendenti, ma non elimina gli obblighi della GPL per eventuale codice derivato.

Nel codice analizzato, `launcher.py` costruisce un User-Agent che include la password configurata e un identificativo dispositivo. Questo comportamento non viene copiato. Sono presenti inoltre funzioni di scraping e risoluzione di servizi terzi e riferimenti a DRM/Widevine, token e captcha: non vengono trasferiti meccanismi destinati ad aggirare paywall, DRM, autenticazione o controlli di accesso.

La compatibilità JSON non equivale ancora alla parità funzionale completa. Molti cataloghi MandraKodi sono forniti da endpoint remoti non versionati e possono richiedere account o servizi non disponibili. Ogni area verrà portata separatamente, testata e marcata come funzionante solo dopo verifica. Non vengono inclusi APK o archivi binari di terzi dal repository upstream.

## Sincronizzazione aggiornamenti

I cataloghi JSON MandraKodi già collegati vengono letti dalla sorgente remota quando l'utente apre la relativa voce: gli aggiornamenti di menu e link pubblicati in quei JSON diventano quindi visibili senza aggiornare l'addon. Questo non aggiorna automaticamente il codice dei resolver. Se MandraKodi cambia un endpoint o un URL, NanziowTv-VIP può recepire il nuovo dato dal catalogo; se cambia la logica di risoluzione, serve un porting locale verificato e una nuova release NanziowTv-VIP. Non viene eseguito codice Python scaricato da MandraKodi: un aggiornamento di codice remoto arbitrario introdurrebbe un rischio di esecuzione non verificata. La versione dell'addon e il pacchetto ZIP restano gestiti esclusivamente dalla repository NanziowTv-VIP.

## Prossime aree di lavoro

1. Completare il supporto ai sotto-menu JSON annidati e ai formati `channels` più complessi; ampliare la guida EPG a programmi futuri e dettagli canale.
2. Ricostruire i menu sportivi e i cataloghi on-demand usando API/feed autorizzati.
3. Aggiungere profili player esterni per Android/Windows/Kodi e verificare ogni piattaforma.
4. Completare strumenti, preferiti, cronologia e diagnostica senza raccolta occulta di dati.
5. Testare su Kodi reale oltre ai test automatici CI.
