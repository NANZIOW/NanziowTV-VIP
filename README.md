# NanziowTv-VIP

Addon Kodi indipendente. ID ufficiale: `plugin.video.nanziowtv.vip`.

## Stato del progetto
Versione di sviluppo **0.1.1**. Include il manifest, l'entry point Kodi, la configurazione e un lettore base di playlist M3U HTTP/HTTPS configurate dall'utente. Il parser gestisce le voci standard `#EXTINF`; la riproduzione passa gli URL HTTP/HTTPS a Kodi.

Questa versione è ancora una base iniziale: non è una replica completa di MandraKodi e non include i suoi resolver, scraper, APK helper, Horus/AceStream o integrazioni di terze parti.

## Installazione e configurazione
1. Installa lo ZIP dell'addon tramite Kodi.
2. Apri le impostazioni di NanziowTv-VIP.
3. Inserisci l'URL di una playlist M3U che sei autorizzato a utilizzare.
4. Torna all'addon per caricare l'elenco dei canali.

## Repository
- Codice sorgente: https://github.com/NANZIOW/NanziowTV-VIP
- Repository di distribuzione in preparazione: https://github.com/NANZIOW/NanziowTv-VIP-Repo

## Compatibilità
Obiettivo: Kodi 20, 21 e 22. I controlli automatici verificano XML, JSON e sintassi Python; test su dispositivi reali e verifica di compatibilità Kodi restano da eseguire.

## Sicurezza
Vengono accettati URL HTTP/HTTPS per playlist e riproduzione. Usa solo playlist, URL e contenuti per i quali possiedi i diritti. Non inserire credenziali sensibili in URL pubblici.

## Licenze
Prima di integrare o redistribuire codice derivato da MandraKodi, mantenere attribuzioni e verificare la licenza GPL e le licenze di ogni componente e dipendenza. Non presumere che resolver o servizi esterni siano redistribuibili.
