# Kapitel 07: Datenschutz, Bereichstrennung und ehrliche Reifegrad-Einordnung

> **Das Wichtigste in 30 Sekunden:** Jeder Fachbereich und jeder Testraum läuft in einem strikt abgeschotteten Arbeitsbereich (Stream). Die Datenbank schützt jede einzelne Datenzeile nach fünf Datenschutzklassen bis Artikel 9 DSGVO und verrät gesperrte Einträge nicht. Nexus läuft heute noch nicht im Produktivbetrieb. Dieses Kapitel trennt geprüfte Fähigkeiten klar von offenen Ausbaustufen.

Regulierte Unternehmen vertrauen keinem System allein auf Basis von Versprechen. Geschäftsführung, Fachbereiche, Datenschutz und Betriebsrat fordern harte, überprüfbare Grenzen im täglichen Betrieb. Dieses Kapitel erklärt die Bereichstrennung, den Datenschutz direkt in der Datenbank und die unabhängige Prüfbarkeit. Abschließend ordnet es den ehrlichen Reifegrad vom Stand `2026-11-29` offen ein.

## Bereichstrennung durch abgeschottete Arbeitsbereiche (Streams)

Klassische Unternehmenssoftware teilt oft dieselbe Anwendung, dieselbe Anmeldung und denselben Speicher für alle Abteilungen. Ein Fehler in einem Pilotprojekt stört dann rasch laufende Kerngeschäfte.

Nexus trennt Fachbereichs-Arbeitsbereiche und Test- oder Entwicklungs-Arbeitsbereiche strikt als eigene Arbeitsbereiche (Streams). Jeder Unternehmensbereich und jeder Testraum arbeitet in einer eigenen, klar isolierten Umgebung.

Fünf feste Schranken sichern jeden Arbeitsbereich im Alltag ab:

- **Kein Übergreifen zwischen Räumen:** Ein Fehler, ein Versuch oder ein Fehlzugriff in einem Arbeitsbereich gefährdet niemals andere Bereiche oder den Fachbetrieb.
- **Harte Wand zur Produktion:** Der Produktivbetrieb lehnt Testschlüssel und virtuelle Testdaten sofort im sicheren Stopp (Fail-Closed) ab.
- **Getrennte Freigabe-Herkunft:** Die Werkbank läuft auf einer eigenen, isolierten Web-Adresse ohne fremde Nebendienste. Kein Chat-Fenster täuscht dort jemals eine menschliche Freigabe vor.
- **Dauerhafte Namenssperre:** Nach dem Löschen eines Arbeitsbereichs sperrt Nexus dessen Namen für immer gegen jede neue Vergabe.
- **Harte Monatsbudgets im Kostenbuch:** Das Kostenbuch bucht Rechen- und KI-Verbrauch exakt auf jeden Arbeitsbereich. Ab 80 Prozent Monatsverbrauch warnt das System automatisch. Ab 100 Prozent stoppt es unkritische Dienste sofort. Budgeterhöhungen erfordern Risikoklasse 3 und das Vier-Augen-Prinzip.

### Praxisbeispiel: Tarifänderung im Testraum prüfen

Ein Fachbereich prüft eine geplante Tarifänderung vorab in einem eigenen Test-Arbeitsbereich. Das Team spielt dort neue Regelversionen gefahrlos durch. Selbst ein fehlerhafter Entwurf berührt reguläre Vorgänge für Arbeitszeit, Mindestlohn oder Rechnungsfreigabe zu keinem Zeitpunkt.

## Datenschutz by Design und Schutz nach Artikel 9 DSGVO

Viele Systeme blenden sensible Daten lediglich in der Benutzeroberfläche aus. Ein Programmierfehler in einer Maske legt dann rasch vertrauliche Personal- oder Vertragsdaten offen.

Nexus verankert Datenschutz direkt im Bestand und im zentralen Kern. Jedes Datenobjekt im Fachmodell trägt verbindlich eine von fünf Datenschutzklassen.

| Datenschutzklasse | Beispiele aus dem Alltag | Verbindliche Schutzgrenze in Nexus |
|---|---|---|
| **Öffentlich** | Feiertagslisten, allgemeine Vorlagen | Berechtigte Arbeitsbereiche lesen diese Einträge frei. |
| **Normal** | Kostenstellen, Kataloge, allgemeine Projekte | Interne Rollen und Werkzeuge lesen Daten gemäß ihrer Befugnis. |
| **Vertraulich** | Kundenverträge, individuelle Preise, Tarifdetails | Nexus sperrt externe Cloud-KI im Arbeitsbereich vollständig. Nur berechtigte Fachrollen lesen diese Daten. |
| **Streng-vertraulich** | Sensible Personalvorgänge, Sondervereinbarungen | Nur eng abgegrenzte Fachrollen öffnen diese Einträge in der Werkbank. |
| **Besonders (Art. 9 DSGVO)** | Krankmeldungen, Gesundheitsdaten, Gewerkschaftsbezug | KI-Assistent (MCP), Cloud-KI und automatische Zeitpläne erhalten null Zugriff. |

### Schutz pro Datenzeile direkt in der Datenbank

Keine Oberfläche entscheidet in Nexus über Leserechte. Vor jeder Abfrage stellt der Kern ein kurzlebiges, kryptografisches `Sitzungssiegel` für genau diese Person, Rolle und Aktion aus.

Die Datenbank prüft dieses Siegel eigenständig für jede einzelne Datenzeile. Fehlt das Siegel oder läuft es ab, liefert die Datenbank null Zeilen zurück (Fail-Closed). Auch ein Oberflächenfehler überwindet diese Datenbankschranke niemals.

Zusätzlich trennt Nexus die Suche im `Regelspeicher` strikt von der operativen Regelausführung. Der Kern prüft jede Entscheidung immer über alle vier Schichten: Gesetz schlägt Tarif, Tarif schlägt Betrieb und Betrieb schlägt Vertrag. Eine eingeschränkte Lesesicht verdeckt daher niemals eine zwingende gesetzliche oder tarifliche Schutzvorschrift.

### Kein Existenz-Verrat bei abgelehnten Zugriffen

Viele Anwendungen verraten bereits über ihre Fehlermeldung vertrauliche Informationen. Ein Hinweis wie „Eintrag gesperrt“ bestätigt Unbefugten schon, dass ein geschützter Datensatz existiert.

Nexus schließt dieses Leck konsequent. Lehnt die Datenbank oder der Kern einen Zugriff ab, verrät die Antwort nicht einmal die Existenz eines geschützten Eintrags.

Dasselbe Prinzip schützt sensible Regeln in der `Normen-Linse`. Trifft ein Fall auf eine vertrauliche Tarifregel oder einen Artikel-9-Bezug, verbirgt die `Normen-Linse` Wortlaut, Zahlen und Zähler. Sie zeigt ausschließlich einen neutralen Prüfhinweis für die zuständige Fachstelle an.

### Praxisbeispiele aus dem Unternehmensalltag

- **Arbeitszeit und Projektstunden:** Mitarbeitende erfassen Arbeitszeit und Projektstunden gemeinsam. Vorgesetzte sehen Projektstunden für die Abrechnung, aber nicht die geschützten Arbeitszeit-Prüfdaten einer einzelnen Person.
- **Krankmeldung (Artikel 9 DSGVO):** Eine Krankmeldung trägt verbindlich die Datenschutzklasse `besonders`. KI-Assistent (MCP), Cloud-KI und automatische Zeitpläne erhalten null Zugriff. Nur berechtigte Fachpersonen der Personalverwaltung öffnen den Vorgang in der Werkbank.
- **Löschung nach Artikel 17 DSGVO:** Persönliche Klartextdaten gehören nicht in das dauerhafte Nachweisprotokoll. Wo langfristige Belege personenbezogene Inhalte sichern, verschlüsselt Nexus sie pro Person mit einem eigenen Schlüssel. Löscht das Unternehmen diesen Schlüssel, verlieren genau diese Daten dauerhaft ihre Lesbarkeit. Alle übrigen Nachweise bleiben vollständig intakt. Ältere technische Datenbanksicherungen laufen planmäßig nach 30 bis 90 Tagen aus.

## Revisionssicherheit und unabhängige Prüfbarkeit

Datenschutz und Bereichstrennung genügen regulierten Prüfungen erst zusammen mit belastbaren Belegen. Wirtschaftsprüfung, Datenschutz und Betriebsrat fordern Nachweise unabhängig vom guten Willen einzelner Betreiber.

![Abbildung 6: Vertrauens- und Trennungsgrenzen — abgeschottete Bereiche, Datenbank-Schutz und unabhängige Prüfbarkeit.](../assets/fig-06-vertrauensgrenzen.svg)

Abbildung 6 zeigt die festen Vertrauens- und Trennungsgrenzen über drei Ebenen. Oben trennen harte Wände die Fachumgebung, den Team- und Test-Arbeitsbereich sowie die `Regelwerk-Pflege` im Zielbild. In der Mitte schützt die Datenbank jede Datenzeile über ein `Sitzungssiegel` nach fünf Datenschutzklassen. Unten stehen das unveränderliche Nachweisprotokoll und der geplante externe Zeuge für unabhängige Prüfstellen.

### Unveränderliches Nachweisprotokoll und externer Zeuge

Jeder Vorgang schreibt jeden Schritt, jede Regelversion am Stichtag und jede Freigabe lückenlos in das unveränderliche Nachweisprotokoll. Eine kryptografische Kette verbindet jeden neuen Eintrag fest mit seinem Vorgänger. Im Zielbetrieb schützt ein unveränderlicher Langzeitspeicher zugehörige Belege 365 Tage lang gegen Überschreiben und Löschen.

Regelmäßige kryptografische Prüfpunkte verdichten den gesamten Protokollstand zu einem kompakten Fingerabdruck. Im Zielbild liest ein unabhängiger externer Zeuge außerhalb der Betriebsumgebung diese Prüfpunkte ohne Schreibrechte ab. Er rechnet die Historie mit demselben deterministischen Kern eigenständig nach und bestätigt sie mit eigener kryptografischer Signatur.

Sobald der externe Zeuge im getrennten Konto live läuft, kann selbst ein Administrator der Betriebsumgebung vergangene Entscheidungen nicht unbemerkt verändern. Jeder nachträgliche Eingriff bricht die kryptografische Kette und weicht sofort vom bestätigten Prüfpunkt ab. Heute besteht die Prüfsoftware des Zeugen alle Offline-Tests, während der Live-Betrieb noch aussteht.

### Konkreter Nutzen für drei Prüfstellen

- **Wirtschaftsprüfung:** Prüfer rechnen jede Rechnungsfreigabe, jede Mindestlohn-Prüfung und jede Vertragsfrist-Entscheidung per Replay direkt nach. Sie erkennen sofort die verantwortliche Person, die gültige Regelversion am Stichtag und alle maßgeblichen Fakten.
- **Datenschutz:** Datenschutzbeauftragte prüfen direkt, dass Artikel-9-Daten die Werkbank nicht verlassen und keine persönlichen Klartexte im Nachweisprotokoll stehen. Ebenso kontrollieren sie die strikte Durchsetzung aller fünf Datenschutzklassen pro Datenzeile.
- **Betriebsrat:** Der Betriebsrat prüft das Vier-Augen-Prinzip sowie im Zielbild die vier Haltepunkte der `Regelwerk-Pflege` bei betrieblichen Regeln. Betriebliche Auswertungen und Nachweis-Exporte speichern ausschließlich Tagesdaten statt minutengenauer Verfolgung und sperren Ranglisten oder verdeckte Gehaltsvergleiche technisch.

Eine klare Grenze benennt Nexus ausdrücklich. Datenbank-Zeilenregeln schützen alle regulären Betriebszugänge, aber keinen System-Administrator mit direktem Vollzugriff auf das Betriebssystem. Sobald der externe Zeuge im getrennten Prüfkonto live läuft, schließt er genau diese Lücke. Bis dahin bleibt diese Administrator-Lücke offen.

## Ehrliche Reifegrad-Einordnung (Stand 2026-11-29)

In regulierten Unternehmen zerstören geschönte Versprechen jedes Vertrauen. Product Owner und Geschäftsführung brauchen eine klare Trennung zwischen geprüfter Gegenwart und geplanter Ausbaustufe.

**Kernaussage zum Reifegrad:** Nexus läuft heute noch nicht im Produktivbetrieb. Belegt sind Offline-Beweise, automatisierte Tests gegen echte Datenbanken und ein Cloud-Probelauf auf einem früheren Kernstand.

Die folgende Tabelle zeigt den geprüften Stand vom `2026-11-29` ohne Beschönigung (Details im [Anhang B.6 des Architekturhandbuchs](../../architecture-book/chapters/appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)):

| Heute geprüft und bewiesen | Bewusst in Arbeit oder für später vorgesehen |
|---|---|
| **Deterministischer Kern:** Der Kern führt Vorgänge ohne Zufall aus und sichert exaktes Replay. Das Prüftor bewertet Risikoklassen 0 bis 3 ohne KI. | **Einheitliche Benutzerführung (UX — Work in Progress):** Die gemeinsame Navigation über Werkbank, Connect-Portal, Browser-Desktop und Terminal wächst derzeit zusammen. |
| **Mathematische Regelbeweise:** Zwei unabhängige Regelbeweiser prüfen alle zwölf Regelpflichten ohne Ausnahmen. Alle 40 signierten Regelversionen (10 gesetzliche, 30 betriebliche) durchlaufen diesen Nachweis. | **Live-Anbindung der `Normen-Linse` und 22. Fähigkeit:** Die `Normen-Linse` wartet auf ihre Live-Anbindung an den `Regelspeicher`. Die 22. Fähigkeit `Regelwerk-Pflege` (vier Haltepunkte mit Autor, Fachprüfer, Freigeber) läuft heute nur in Offline-Tests. |
| **21 gebundene Fähigkeiten in Tests:** 21 von 22 beschriebenen Fachabläufen bestehen Tests gegen echte Datenbanken. Neun aktive Zeitpläne und der Fristen-Horizont (`T-30`, `T-7`, `T-0`) ergänzen diese Abläufe. | **Vollautomatische KI-Regelsynthese und Betriebsmodus B:** Automatische Regelentwürfe in isolierten Arbeitsräumen bleiben für später vorgesehen. Auch Betriebsmodus B wartet noch auf seine Freigabe. |
| **Geschützte Datenbank-Trennung:** Fünf Datenschutzklassen bis Artikel 9 DSGVO, Zeilenschutz mit `Sitzungssiegel`, abgeschottete Arbeitsbereiche (Streams) und harte Monatsbudgets bestehen die Tests. | **Hardware-Zweitfaktor und strukturierte Formulare:** Der Kern besteht Tests für Hardware-Signaturen und typisierte Antworten. Die Web-Anbindung in der Werkbank folgt nach Phase 1. |
| **Werkbank, Kommandozeile (CLI) und KI-Assistent (MCP):** KI erstellt Entwürfe im Betriebsmodus A. Berechtigte Menschen bestätigen kritische Haltepunkte (Hold) im Vier-Augen-Prinzip. Bei Störungen übernimmt Betriebsmodus C ohne KI. | **Live-Cloud-Prüfungen und Lasttests:** Live-Cloud-Läufe für den aktuellen Kernstand, Dauerlast-Prüfungen unter Unternehmenslast und Warnzustellung stehen noch aus. |
| **Offline-Prüfungen für Einlesen und Zeuge:** Dokumentenprüfung ohne Internetzugang, kryptografische Prüfpunkte und der externe Zeuge bestehen Offline-Tests. | **Live-Zeuge und technische Restpunkte (Anhang B.6):** Live-Betrieb des externen Zeugen, einzelne formale Kernbeweise, einheitliche Versionsstände und automatische Freigabesperren im Code-Archiv bleiben offen. |

### So steuern Sie den sicheren Einstieg heute

Nutzen Sie diese offene Einordnung direkt für Ihre Pilot- und Einführungsplanung:

1. Starten Sie Pilotvorhaben mit den 21 gebundenen Fähigkeiten im Betriebsmodus C oder A.
2. Begrenzen Sie den KI-Assistenten (MCP) streng auf Entwürfe ohne Daten der Klasse `besonders`.
3. Planen Sie den Live-Betrieb des externen Zeugen und den Hardware-Zweitfaktor fest vor dem Vollbetrieb ein.
4. Prüfen Sie vor jeder Erweiterung den Reifegrad gemeinsam mit Datenschutz, Revision und Betriebsrat.

## Kernaussagen für die Praxis

- **Abgeschottete Arbeitsbereiche begrenzen Risiken:** Jeder Fachbereich und jeder Testraum arbeitet isoliert mit eigenem Monatsbudget. Ein Experiment gefährdet den Fachbetrieb niemals.
- **Datenschutz wirkt in Datenbank und Arbeitsbereich:** Fünf Datenschutzklassen bis Artikel 9 DSGVO sperren unberechtigte Zugriffe in der Datenbank und halten Cloud-KI von vertraulichen Arbeitsbereichen fern. Ablehnungen verraten nicht einmal die Existenz geschützter Einträge.
- **Nachweisprotokolle halten jeder Prüfung stand:** Wirtschaftsprüfung, Datenschutz und Betriebsrat rechnen Entscheidungen per Replay exakt nach. Sobald der externe Zeuge live läuft, schließt er auch die Administrator-Lücke.
- **Geprüfter Stand statt Werbeversprechen:** Nexus läuft noch nicht produktiv. Kern, 21 gebundene Fähigkeiten, 40 Regelversionen, Zeilenschutz sowie Betriebsmodus A und C bestehen heute die Prüfungen.
- **Klare Grenzen vor dem Vollbetrieb:** Einheitliche UX, `Regelwerk-Pflege`, Live-`Normen-Linse`, Hardware-Zweitfaktor, Live-Cloud-Tests und der produktive externe Zeuge stehen noch aus.
