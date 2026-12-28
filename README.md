# Aiways U5 Klima & Dashboard

Inoffizielle Home-Assistant-Erweiterung für bereits gekoppelte Fahrzeuge mit der Integration ADC. Beta 2 auf Basis der Dashboardkarte 5.9.4 und des Klimatimers V3. Die Karte zeigt Fahrzeug, Reifendruck, Türen, Fenster, Klima und weitere Messwerte. Für den Wochenplan läuft pro Fahrzeug ein eigener Zeitgeber in Home Assistant.

## Voraussetzungen

- Home Assistant mit funktionierender ADC-Anbindung (Domain `adc`). Die Kopplung, Authentifizierung und Kommunikation mit dem Fahrzeug bleiben bei ADC.
- Gemeinsamer Präfix für die registrierten ADC-Sensoren `sensor.<prefix>_vehicle_status`, `sensor.<prefix>_precon_status` und `sensor.<prefix>_precon_result`. Alle drei müssen zum selben ADC-Konfigurationseintrag gehören. Für einen zweiten U5 ist ein eigener ADC-Eintrag erforderlich.
- Für die Fernsteuerung müssen die passenden ADC-Aktionen vorhanden sein. Der Timer erwartet `adc.status` und `adc.precon_start` mit config_entry_id und einer Rückgabe mit id. Zum Speichern des Wochenplans sind Administratorrechte erforderlich.

## Manuelle Installation

1. Backup erstellen. Bei Umstieg von V3 zuerst den alten Wochenplan ausschalten, speichern und die bisherige Klimatimer-Automation deaktivieren. Die alten Zeiten bei Bedarf notieren.
2. Den kompletten Ordner `custom_components/u5_climate` nach `/config/custom_components/u5_climate` kopieren. Der File editor kann den Konfigurationsordner als `/homeassistant` anzeigen. Die manifest.json liegt direkt in u5_climate.
3. Home Assistant neu starten. Unter Einstellungen → Geräte & Dienste → Integration hinzufügen nach „Aiways U5 Klima & Dashboard“ suchen und das Fahrzeug auswählen.
4. Unter Einstellungen → Dashboards → Ressourcen das JavaScript-Modul `/u5_climate/card.js?v=1.0.0-beta.2` einmal hinzufügen. Browser neu laden.
5. Manuelle Karte hinzufügen. Im Beispiel ist der Sensorname sensor.aiways_u5_demo_vehicle_status. Den Präfix entsprechend ersetzen.

```yaml
type: custom:u5-climate-card
prefix: aiways_u5_demo
color: aubergine
controls: false
```

Zuerst die Werte prüfen. Für echte Fahrzeugbefehle bewusst `controls: true` setzen. Die alte Karte kann während des Tests installiert bleiben. Beide Timer dürfen nicht gleichzeitig aktiv sein.

## Klimatimer

Klima → Timer öffnen. Wochentage, Ortszeiten, Temperatur, Dauer, Sitz und Stufe wählen. Timer aktivieren und speichern. Es gibt eine Startzeit je Tag und gemeinsame Klimaeinstellungen. Der Plan ist bei der Einrichtung aus und wird im Integrationseintrag gespeichert. Alte YAML-Pläne werden nicht automatisch übernommen.

30 Sekunden vorher erfolgt eine Statusabfrage. Zur Startminute muss der ADC-Klimastatus „bereit“ sein. Die gewählte Sitzheizung wird tatsächlich eingeschaltet. Wegen der erprobten Fahrzeugkonfiguration benötigt jeder Start mindestens einen Sitz und Stufe 1–3. Keine automatische Wiederholung, kein Nachholen bei Ausfall. Ein anderer Zeitpunkt am selben Tag ist möglich. Der Sensor „U5 Timer …“ zeigt das letzte Ergebnis. „Start bestätigt“ ist eine historische Meldung, den aktuellen Zustand liefert precon_status. Eine fehlende Bestätigung schließt einen laufenden Vorgang nicht aus.

**Ausschalten** Im Timer den Hauptschalter ausschalten und speichern. Die Karte zu entfernen oder controls auf false zu setzen stoppt den gespeicherten Plan nicht. Ein bereits laufender Vorgang muss separat beendet werden. Die Bedienoption controls ersetzt keine Berechtigungen.

## Bilder

Die Karte enthält eigene schematische Grafiken. Optional acht eigene WebP-Dateien in `/config/www/u5-bilder/` ablegen und `local_images: true` zur Karte hinzufügen. Dateinamen bestehen aus aubergine, teal, black oder white und der Endung -0.webp für die Frontansicht oder -1.webp für die Draufsicht. Nur zur Veröffentlichung geeignete Bilder unter www ablegen.

## Diagnose und Rückkehr

- Kein Fahrzeug gefunden → Zuordnung und Originalnamen der drei ADC-Sensoren prüfen.
- Karte fehlt → Moduladresse, Großschreibung und Browsercache prüfen.
- Start abgelehnt → Timer-Sensor und Attribute von precon_result prüfen. Keine Wiederholung bei Authentifizierungsfehlern erzwingen.
- Rückkehr zu V3 → neuen Plan deaktivieren und speichern, U5-Klima-Eintrag entfernen, neue Ressource und Karte entfernen, dann erst den alten Timer wieder aktivieren. ADC installiert lassen.

## Entwicklung

Python 3 und Node.js. Kein Build-Schritt. Tests mit simulierten Zuständen, kein Zugriff auf ein Fahrzeug.

```sh
python3 -m unittest discover -s tests
node tests/gate.cjs
node tests/week.cjs
```

Dieses Projekt ist unabhängig von Aiways und ADC. Die Integration ist noch nicht auf einer realen Home-Assistant-Installation verifiziert. Installation über HACS ist noch nicht getestet.

## 12-V-Push ab Beta 2

Im Dashboard unter **Mehr → 12-V-Batteriewarnung** als Administrator einen registrierten mobile_app-Empfänger wählen oder off beibehalten. Die Liste enthält die Aktionsnamen ohne notify. Bei leerer Liste die Companion-App registrieren und ihre Benachrichtigungsrechte prüfen. Dort lassen sich Empfänger und Schwellen jederzeit ändern. Voraussetzung für Push ist der ADC-Sensor sensor.<prefix>_12v_voltage in Volt. Die bisherige separate Warn-Automation nach dem Umstieg deaktivieren, um Doppelmeldungen zu vermeiden.

Warnung unter 12,5 V, kritisch unter 12,2 V, Entwarnung über 12,6 V. Alle Grenzen sind einstellbar. Der letzte gemeldete Zustand bleibt beim Neustart gespeichert. Auch nach kritischer Spannung erfolgt die Entwarnung erst über der Erholungsgrenze. Die Prüfung verwendet den zuletzt gemeldeten Sensorwert bei Einrichtung, bei Änderungen und alle fünf Minuten. Bei schlafendem Fahrzeug kann dieser älter sein. Android-Push mit hoher Priorität und TTL 0 kann bei unerreichbarem Handy verloren gehen. Eine erfolgreiche Übergabe an den Dienst bestätigt keine Zustellung.

Update von Beta 1: Ordner u5_climate ersetzen, Home Assistant neu starten und die vorhandene Ressourcen-URL auf /u5_climate/card.js?v=1.0.0-beta.2 ändern. Push ist zunächst aus. Unter Mehr → 12-V-Batteriewarnung den Empfänger wählen und speichern. Wochenpläne bleiben beim Update im bestehenden Eintrag erhalten.
