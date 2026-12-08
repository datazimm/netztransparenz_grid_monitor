# Netztransparenz Grid Monitor – Home Assistant / HACS

Community-Prototyp für die offizielle Netztransparenz-WebAPI.

## Umfang in Version 0.1.0
- OAuth 2.0 Client-Credentials
- Token-Erneuerung vor Ablauf
- NRV-Saldo-Ampel (`GET /api/v1/data/Trafficlight`)
- API-Healthcheck (`GET /api/v1/health`)
- Sensoren für Ampelwert, Einstufung, Intervall und API-Status
- Binärsensor für positive NRV-Signale
- Abfrageintervall: 60 Sekunden

## Wichtige Einschränkung
Dies ist ein **ungetesteter Community-Prototyp**, keine offiziell geprüfte Integration. Die Live-Antwort und Enum-Werte müssen nach Installation geprüft werden. Der Ampelwert ist eine Momentaufnahme der Systembilanz und keine Vorhersage eines Blackouts. Ein Daten- oder API-Ausfall ist keine Entwarnung.

## Installation über HACS
1. Dieses Projekt in ein eigenes GitHub-Repository hochladen.
2. In HACS → ⋮ → Benutzerdefinierte Repositories die Repository-URL und Kategorie **Integration** eintragen.
3. Integration herunterladen und Home Assistant neu starten.
4. Einstellungen → Geräte & Dienste → Integration hinzufügen.
5. „Netztransparenz Grid Monitor“ suchen und Client-ID sowie Client-Secret eingeben.

## Manuelle Installation
Den Ordner `custom_components/netztransparenz_grid_monitor` nach `/config/custom_components/netztransparenz_grid_monitor` kopieren und Home Assistant neu starten.

## Entitäten
- `sensor.nrv_saldo_ampel`
- `sensor.netzlage_einstufung`
- `sensor.nrv_intervall_beginn`
- `sensor.nrv_intervall_ende`
- `sensor.netztransparenz_api_status`
- `binary_sensor.nrv_systemunterdeckung`

Die tatsächlichen Entity-IDs können in Home Assistant abweichen bzw. umbenannt werden.

## API
- Token: `https://identity.netztransparenz.de/users/connect/token`
- Grant-Type: `client_credentials`
- API: `https://ds.netztransparenz.de/api/v1`
- Ampel: `GET /data/Trafficlight`
- Health: `GET /health`

Die API liefert die Ampel als JSON-Array mit `From`, `To`, `Value`. API-Tokens sind laut Dokumentation eine Stunde gültig. Die API hat IP-bezogene Zugriffslimits (max. 2 Requests/Sekunde); diese Integration fragt mit 60 Sekunden Abstand ab.

## Sicherheit
Zugangsdaten niemals in GitHub, YAML-Beispiele, Screenshots oder öffentliche Issue-Tracker schreiben. Da zuvor Zugangsdaten in einem Chat offengelegt wurden, bereits geteilte Secrets vor dem produktiven Einsatz widerrufen/erneuern und das Portalpasswort ändern.

## Beispielautomation
Nach dem ersten erfolgreichen Abruf den tatsächlichen Ampel-Rohwert unter Entwicklerwerkzeuge → Zustände prüfen und den Trigger ggf. anpassen:

```yaml
alias: Netztransparenz - rote NRV-Ampel
triggers:
  - trigger: state
    entity_id: sensor.nrv_saldo_ampel
    to: "RED_POSITIVE"
actions:
  - action: notify.mobile_app_DEIN_SMARTPHONE
    data:
      title: "Stromnetz-Warnung"
      message: "Die NRV-Saldo-Ampel meldet eine rote positive Systemunterdeckung. Offizielle ÜNB-Meldungen prüfen."
mode: single
```

## Vor öffentlicher Veröffentlichung
- API mit echten, neu erzeugten Zugangsdaten testen.
- Live-Enums und tatsächliche Health-Antwort prüfen.
- Tests, Reauth-Flow, Diagnosedaten und Übersetzungen ergänzen.
- `hassfest` und HACS-Validierung ausführen.
- GitHub-URLs im Manifest durch die echte Repository-Adresse ersetzen.
