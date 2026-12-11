# Installazione HACS (dopo pubblicazione)
1. Eseguire backup HA e preferire un ambiente di prova.
2. In HACS aprire Repository personalizzati, inserire l'URL pubblico verificato e scegliere Integrazione.
3. Scaricare la versione 1.0.0-beta.1 (abilitare versioni preliminari se necessario).
4. Riavviare HA. Impostazioni > Dispositivi e servizi > Aggiungi integrazione > HA Smart Dashboard.
5. Aprire Smart Dashboard dal menu laterale come amministratore e completare il wizard.
6. Verificare inventario, piani, stanze e sorgenti energetiche. Non abilitare comandi o aggregazioni non verificati.

Aggiornamento: esportare personalizzazioni JSON, scaricare aggiornamento HACS e riavviare. Rimozione: eliminare la voce integrazione in Dispositivi e servizi, rimuovere il download da HACS e riavviare. Le personalizzazioni persistono intenzionalmente. Non modificare .storage. In caso di problemi controllare Impostazioni > Sistema > Registri. Il pannello è in italiano e riservato agli amministratori; compatibilità runtime da verificare.
