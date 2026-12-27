# Audit funzionale MandraKodi → NanziowTv-VIP

Aggiornato per la linea NanziowTv-VIP 0.4.0. L'audit distingue compatibilità dati, funzioni portate e funzioni non ancora implementate.

| Area | Elementi esaminati | Stato 0.4.0 |
|---|---|---|
| Menu e cataloghi JSON | disclaimer.json, platin_url.txt, getSource, jsonToItems | Parser locale per menu, folder, sotto-menu inline, channels, messaggi e URL diretti; URL configurabili per categoria |
| Radio | radio.json e stazioni StreamUrl | Import JSON con gruppi, nomi, loghi e stream HTTP(S) |
| IPTV | m3u2json, playlist M3U | Parser M3U e attributi tvg/group |
| EPG/PVR | epgInfo, getPvr, setPvr | XMLTV now/next e configurazione PVR IPTV Simple opt-in |
| Sport | menu eventi, replay e ricerca | Struttura categoria e punto di configurazione; feed/API autorizzati da collegare |
| Film/serie/anime | cataloghi e funzioni on-demand | Struttura categoria e URL JSON configurabili; nessun catalogo non verificato incluso |
| Webcam/news | menu e cataloghi | Categorie e campi sorgente configurabili; integrazione subordinata a feed pubblici/accordi |
| Resolver | myResolver.py | Resolver locale introdotto per URL diretti HTTP(S). Non equivale al resolver upstream e non esegue scraping o codice remoto |
| Player esterni | pcf.xml, pfc_win.xml | Da implementare e testare per piattaforma; non vengono installati APK |
| Diagnostica | log, rete, supporto | Log locali Kodi; niente upload automatico o raccolta nascosta di identificativi |
| Aggiornamento | updateCode, checkResolver | Aggiornamenti addon tramite repository indipendente; feed riletti all'apertura; nessuna esecuzione remota di Python |

## Sicurezza e provenienza
- Gli endpoint configurati possono appartenere a terzi. L'addon non deve falsificare l'identità del client né occultare la provenienza dei cataloghi; attribuzioni e licenze applicabili vanno rispettate.
- Le richieste HTTP/HTTPS inviano i normali metadati di rete al server destinatario. Non vengono inviate password Kodi nell'User-Agent.
- Non vengono implementati bypass DRM, Widevine, CAPTCHA, paywall o autenticazione; né scraping per aggirare controlli.
- Non viene eseguito codice Python scaricato da cataloghi o server esterni.

## Aggiornamenti e sincronizzazione
I cataloghi configurati vengono richiesti all'apertura della categoria, quindi gli aggiornamenti di dati pubblicati dalla sorgente sono visibili al successivo caricamento. Gli aggiornamenti della logica di risoluzione e dell'interfaccia sono rilasciati come nuove versioni dal repository NanziowTv-VIP. La sincronizzazione automatica del codice upstream non viene adottata: richiede revisione, porting, test e una nuova build.

## Verifiche ancora necessarie
1. Test su Kodi 20/21/22 e dispositivi Android/Windows.
2. Verifica delle condizioni d'uso dei feed configurati.
3. Test playback con stream HTTP(S) leciti e accessibili.
4. Implementazione separata di ricerca, preferiti, cronologia e profili player.
5. Resolver specifici solo con documentazione e autorizzazione del servizio.
