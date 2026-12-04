# Kapitel 06: Wie Menschen und KI zusammenarbeiten (UX — Work in Progress)

> **Das Wichtigste in 30 Sekunden:** Nutzererlebnis und Benutzeroberfläche (UX) befinden sich aktiv in Weiterentwicklung (Work in Progress). Statt einer überladenen Standard-Maske trennt Nexus die Arbeit auf vier Oberflächen: Werkbank, KI-Assistent (MCP), Arbeitsbereiche und Kommandozeile (CLI). KI-Assistenten bereiten Entwürfe nur vor, während berechtigte Menschen jede kritische Freigabe allein in der Werkbank bestätigen.

## Ausbaustand vorab: Benutzeroberfläche als Work in Progress

Nutzererlebnis und Benutzeroberfläche (UX) wachsen derzeit aktiv mit der Plattform (Work in Progress). Das Team baut Ansichten, Übergänge und Bedienwege schrittweise aus. Product Owner, Fachbereiche und Geschäftsführung sehen dadurch jederzeit den tatsächlichen Stand.

Zentrale Abläufe bestehen alle Prüfungen im Testbetrieb. Die Werkbank steuert Vorgänge, Freigaben mit Hardware-Zweitfaktor, die 5-Reiter-Mitgliederverwaltung, Bestände, Strukturkarte und Kosten über 13 Seiten. Der KI-Assistent (MCP, Schnittstelle für KI-Werkzeuge) hilft über 10 neutrale Werkzeuge strikt innerhalb dauerhafter Fachrollen. Arbeitsbereiche (Streams) und Kommandozeile (CLI) sichern Entwicklung und Betrieb ab. Derzeit vereinheitlicht das Team die gemeinsame Navigationsleiste und vervollständigt Live-Cloud-Prüfungen.

## Leitgedanke für UX: Das Mehr-Oberflächen-Modell

Herkömmliche Programme pressen jede Aufgabe in eine einzige, überladene Standard-Maske. Fachabteilungen, Führungskräfte und IT-Betrieb sehen dort dieselben Menüs voller Fachchinesisch. Zudem teilen sich Chat-Fenster, Werkzeuge und Freigabe-Knöpfe oft eine einzige Web-Adresse.

Diese Vermischung schafft zwei Risiken. Überladene Masken verlangsamen Entscheidungen und begünstigen Fehler. Gemeinsame Web-Adressen gefährden zudem Freigaben, weil fremde Fenster oder Chat-Oberflächen Bestätigungen vortäuschen können.

Nexus nutzt deshalb ein Mehr-Oberflächen-Modell mit klaren Vertrauensgrenzen. Keine dieser vier Oberflächen speichert verborgene Doppel-Kopien oder vergibt eigene Rechte. Alle Oberflächen lesen den Stand live aus dem Kern und überlassen jede Rechteprüfung allein dem Kern.

| Oberfläche | Hauptnutzer | Zentrale Aufgabe | Verbindliche Grenze |
|---|---|---|---|
| **Werkbank** | Fachbereiche, Führungskräfte, Prüfer | Freigaben, Vier-Augen-Prinzip, Bestand, Kostenbuch, Normen-Linse | Einziger Ort für kritische Freigaben unter eigener Web-Adresse |
| **KI-Assistent (MCP)** | Mitarbeitende mit KI-Hilfe | Analyse, Entwürfe, Vorgangsvorbereitung, Prüflink | Keine eigene Freigabe, kein Zugang zu Artikel-9-Daten |
| **Test- & Entwicklungs-Arbeitsbereiche** | Projekt- und Entwicklungsteams | Connect-Portal, Browser-Desktop, persönliches Terminal | Trennt Entwickler- und Test-Werkzeuge strikt vom Fach-Bestand und von Freigaben |
| **Kommandozeile (CLI)** | IT-Betrieb, Automatisierung | Abfragen, Beleg-Einreichung, risikoarme Starts | Öffnet kritische Vorgänge und Haltepunkte zwingend in der Werkbank |

## Die Werkbank: Klarer Arbeitsplatz für Entscheidungen

Die Werkbank bildet die primäre Arbeitsfläche für Fachbereiche und Führungskräfte im eigenen Fachbereichs-Arbeitsbereich. Sie gliedert Vorgänge, offene Haltepunkte (Holds), Bestand, Fähigkeiten, Kostenbuch und `Normen-Linse` auf 13 Seiten. Drei Spalten für Postfach, Fokus und Nachweis ordnen jeden Fall übersichtlich.

Die Werkbank verzichtet bewusst auf Fachchinesisch und rohe Zahlencodes. Alle Masken zeigen vertraute Einheiten wie Euro, Minuten und Stunden, etwa `1.500,00 €` oder `4,5 Std.`. Eine centgenaue Rechnung verhindert Rundungsfehler. Sechs geprüfte Bausteine (Tabelle, Zeitraster, Formular, Dokumentenvergleich, Freigabe-Postfach, Zeitachse) bauen jede Ansicht auf. Nexus verbietet frei erzeugte KI-Masken strikt. Fehlt einer Person eine Befugnis, verbirgt die Werkbank betroffene Bereiche vollständig und zeigt ehrlich eine Teilansicht.

Für verbindliche Freigaben betreibt Nexus die Werkbank unter einer eigenen, abgeschotteten Erstpartei-Web-Adresse. Fremde Anwendungen, Chat-Fenster und Terminals erhalten dort keinen Zugang. Bei Vorgängen mit Vier-Augen-Prinzip sperrt der Kern den Auslöser auf Basis echter Personenkonten automatisch für die Bestätigung. Die Fachperson prüft die `Originalanzeige` direkt aus dem Kern ohne vorausgewählte Option und bestätigt per `Hardware-Zweitfaktor` mit Benutzerprüfung. Bei Ablehnung oder Nacharbeit verlangt die Werkbank zwingend eine schriftliche Begründung.

### Live-Mitgliederverwaltung in fünf Reitern

Die Seite `Mitglieder & Gruppen` ersetzt starre Konfigurationsdateien durch eine direkte Live-Anbindung an den Berechtigungsspeicher des Kerns. Fachleitungen, Personalabteilung, Betriebsrat und Prüfer steuern Rechte übersichtlich über fünf Reiter:

1. **Übersicht & Nachweis:** Zeigt den aktuellen, signierten Berechtigungsstand jeder Einheit direkt aus dem Kern.
2. **Prüfen & Vergleichen:** Vergleicht Berechtigungen zweier Personen oder Einheiten direkt und beweist jede einzelne Befugnis prüffest.
3. **Zusatzrolle & Vertretung:** Vergibt saubere Leitungs-Rollen (`B2`) sowie befristete Vertretungen mit Betragsverengung und sofortigem Kaskaden-Entzug per Klick.
4. **Projekt-Einheiten:** Legt befristete Projekt- oder Service-Einheiten an und entzieht bei Schließung sämtliche Projektrechte in einem atomaren Schritt.
5. **Austritt & Schutzbereich:** Steuert den vollständigen Rechte-Entzug beim Austritt und zeigt die unverletzliche Schutzmauer für Mitbestimmung (`B3A`) klar an.

Zudem öffnet die `Strukturkarte` per direktem Sprung passende Vorgänge und Aktivitäten, während offene Warte-Listen stets eindeutig und lückenlos erscheinen.

### Praxisbeispiel: Arbeitszeit in „Meine Zeit“

Die Ansicht `Meine Zeit` vereint gesetzliche Arbeitszeiten und Projektstunden in einem klaren Zeitraster. Mitarbeitende tragen ihre Arbeitszeit in Stunden ein, etwa `7,5 Std.`. Ein Klick auf Speichern schreibt zwei getrennte Einträge in den Bestand. Der Kern schützt die gesetzliche Arbeitszeit gegen Einblicke von Vorgesetzten und gibt Projektstunden für die Abrechnung frei. Ein gesetzliches Regelwerk prüft still die Tagesgrenzen nach dem Arbeitszeitgesetz.

### Die Normen-Linse: Mindestlohn und Tarifänderung prüfen

Die `Normen-Linse` zeigt als Lese-Ansicht der Werkbank alle gültigen Regeln pro Fall und Stichtag. Sie ordnet die vier Schichten streng von oben nach unten: Gesetz schlägt Tarif, Tarif schlägt Betrieb und Betrieb schlägt Vertrag. Eine Zeitachse prüft vergangene oder künftige Stichtage, etwa beim Mindestlohn oder bei einer Tarifänderung. Ein Dokumentenvergleich verknüpft jede Regel direkt mit der Textstelle im Original-Beleg.

Nexus schützt vertrauliche Regeln dabei streng. Prüft eine Person einen Vertrag ohne Leserecht für ein vertrauliches Tarif-Regelwerk, verbirgt Nexus alle geschützten Beträge. Besteht ein Konflikt im geschützten Bereich, zeigt die `Normen-Linse` keinen falschen grünen Haken. Sie meldet stattdessen einen neutralen Eskalationshinweis an die zuständige Fachstelle und verhindert systematisches Erraten geheimer Lohnuntergrenzen.

Die `Normen-Linse` entscheidet niemals im laufenden Betrieb. Der Kern wertet stets alle 48 signierten Regelversionen (10 gesetzliche, 6 tarifliche, 32 betriebliche) vollständig und ungefiltert aus. Bei aktivem Normendienst bindet die Werkbank die `Normen-Linse` direkt über den geschützten Hintergrund-Dienst an.

## KI-Assistenten (MCP): Vorbereiten statt freigeben

KI-Assistenten (MCP, Schnittstelle für KI-Werkzeuge) arbeiten in Nexus allein als Analyse- und Vorbereitungs-Oberfläche über genau 10 neutrale Werkzeuge. Sie lesen freigegebene Daten, sichten offene Haltepunkte im Lesemodus und legen Entwürfe in Risikoklasse 0 an. Für umkehrbare Vorgänge in Risikoklasse 1 versiegelt der Dienst eine zeitlich begrenzte Vorbereitungs-Freigabe. Für Risikoklasse 2, Risikoklasse 3 und jeden Haltepunkt erzeugt der KI-Assistent allein einen neutralen `Prüflink` zur Werkbank. Eine autonome Freigabe durch KI schließt Nexus technisch aus.

Drei harte Sicherheitsgrenzen schützen jeden Aufruf des KI-Assistenten zusätzlich:

- **Dauerrollen-Grenze für KI-Assistenten:** Der Dienst prüft live gegen den Kern, welche Fachrollen einer Person dauerhaft zustehen. Befristete Vertretungen, Mitbestimmungsrollen (`B3A`), Aufsichtsrollen (`B3B`) und Infrastrukturrollen (`B4`) gewähren KI-Assistenten null Rechte.
- **Schlüsselgebundener Nachweis & Einmal-Speicher:** Jeder Aufruf bindet den Zugangs-Nachweis kryptografisch an den Absender und protokolliert Einmal-Markierungen absturzsicher in der Datenbank. Ein abgefangener Nachweis lässt sich selbst nach einem Neustart niemals wiederholen.
- **Datenschutzklassen bis Artikel 9 DSGVO:** Verwaltete Zugänge lesen höchstens vertrauliche Daten, offene Zugänge höchstens normale Daten. Besondere Daten nach Artikel 9 DSGVO, etwa Krankmeldungen, erreichen den KI-Assistenten (MCP) niemals. Angaben aus früheren Chats markiert die Oberfläche deutlich als ungeprüfte Vorschläge.

![Abbildung 5: Mensch und KI im Zusammenspiel — die KI bereitet vor, die Werkbank prüft, der Mensch gibt frei.](../assets/fig-05-mensch-und-ki-zusammenspiel.svg)

Abbildung 5 zeigt das Zusammenspiel zwischen KI-Assistent, Werkbank und Mensch. Der KI-Assistent (MCP) liest nur freigegebene Daten, bereitet den Entwurf vor und übergibt einen `Prüflink`. Erst in der abgeschotteten Werkbank prüft die Fachperson Fakten sowie Regelspur und bestätigt die Freigabe für den Kern.

### Praxisbeispiele: Rechnungsfreigabe und Vertragsfrist

- **Rechnungsfreigabe:** Eine Eingangsrechnung bis 10 Megabyte (10 MiB) durchläuft zuerst einen abgeschotteten Dokumentenprüfer ohne Internetzugang. Der KI-Assistent (MCP) liest Beträge, bereitet Risikoklasse 2 vor und liefert einen `Prüflink`. In der Werkbank prüft eine zweite Person aus der Buchhaltung Betrag sowie Regelspur und bestätigt nach dem Vier-Augen-Prinzip.
- **Vertragsfrist:** Der Fristen-Horizont warnt in drei Stufen (`T-30`, `T-7`, `T-0`) vor ablaufenden Verträgen. Der KI-Assistent (MCP) fasst Fristen zusammen und bereitet einen Entwurf zur Verlängerung oder Kündigung vor. Die Führungskraft prüft alle Angaben in der Werkbank und löst den Schritt verbindlich aus.

Streng-vertrauliche oder besondere Unterlagen nach Artikel 9 DSGVO laden Mitarbeitende stets direkt in der Werkbank hoch.

### Zusammenspiel mit den Betriebsmodi A, B und C

Im Betriebsmodus A schlägt die KI vor, und ein Mensch bestätigt jeden Schritt am Haltepunkt. Im Zielbild Betriebsmodus B übernimmt ein geprüftes Modell später begrenzte Routine-Entscheidungen unter strenger Kontrolle am Prüftor (Gate). Fällt ein Modell aus, wechselt der Kern automatisch in Betriebsmodus C. Alle 13 Werkbank-Seiten und alle 22 gebundenen Fähigkeiten laufen ohne KI weiter.

## Arbeitsbereiche (Streams): Fachbetrieb getrennt von Entwicklung

Nexus unterscheidet zwei Arten abgeschotteter Arbeitsbereiche (Streams). Fachbereichs-Arbeitsbereiche betreiben die geschützte Werkbank für den Fachbetrieb. Test- und Entwicklungs-Arbeitsbereiche stellen vorkonfigurierte Räume für Fachprojekte, Regeltests und Entwicklung bereit, strikt getrennt vom Fach-Bestand und von produktiven Freigaben:

- **Connect-Portal:** Nach persönlicher Anmeldung zeigt das Portal nur freigegebene Arbeitsbereiche einer Person samt Budgetstand aus dem Kostenbuch.
- **Browser-Desktop:** Teams starten einen abgeschotteten Arbeitsplatz direkt im Browser ohne Installation. Bei vertraulichen Arbeitsbereichen hält der Browser Sitzungsdaten allein im flüchtigen Arbeitsspeicher ohne Reste auf dem Laptop.
- **Terminal:** Ein freigegebener Entwicklungs-Arbeitsbereich bietet ein persönliches Terminal mit schnellem Neustart und ohne dauerhafte Schlüssel auf Endgeräten.

Kombiniert ein Fachbereichs-Arbeitsbereich die Werkbank mit dem Kern und einem KI-Assistenten (MCP), verbietet Nexus dort ein gemeinsames Terminal. Eine gemeinsame, einklappbare Navigationsleiste verbindet Werkbank, Connect-Portal, Browser-Desktop und Terminal. Die Werkbank liefert diese Leiste bereits aus, während das Team die drei weiteren Oberflächen angleicht (Work in Progress).

## Kommandozeile (CLI): Zugang für Betrieb und Automatisierung

Betriebsteams und Skripte nutzen die Kommandozeile (CLI, Text-Steuerung für Betriebsteams) über dieselbe gesicherte Schnittstelle wie der KI-Assistent (MCP). Nutzer melden sich persönlich über ihren Browser an. Das Programm speichert Zugangsdaten sicher im geschützten Kennwortspeicher des Betriebssystems.

Die Kommandozeile (CLI) prüft Fähigkeiten sowie Haltepunkte und reicht Dokumente bis 10 Megabyte (10 MiB) ein. Geprüfte Vorgänge der Risikoklasse 1 startet sie direkt mit Schutz gegen versehentliche Doppelausführung. Bei Risikoklasse 2, Risikoklasse 3 und jedem Haltepunkt öffnet sie zwingend die Werkbank. In automatischen Läufen ohne Bildschirm stoppt sie sofort nach Fail-Closed (Sicherer Stopp). Der Kern speichert jeden Schritt im unveränderlichen Nachweisprotokoll.

## Externe Systeme anbinden: Offenes Nexus-Protokoll

Klassische Unternehmens-IT baut für jedes Fremdsystem eigene Zwischenprogramme und sammelt dort Passwörter an einer zentralen Stelle. Nexus kehrt dieses Muster über das offene `Föderationsprotokoll` um. Eigene Fachdienste, Partnerplattformen, ERP-Erweiterungen und Begleitsysteme verbinden sich direkt über vier offene Verträge mit dem Kern.

| Vertrag | Geschäftliche Wirkung | Reifegrad |
|---|---|---|
| **1. Identität & Live-Rechte-Stand** | Fremdsysteme vertrauen zentralen Zertifikaten und lesen den aktuellen Rechte-Stand direkt vom Kern. Bei veraltetem Stand stoppt der Abruf sicher. | Heute im Kern und im Normendienst aktiv. |
| **2. Signierter Einmal-Freigabebeleg** | Bei Schreibaktionen der Risikoklassen 1 bis 3 prüft das Zielsystem die Kern-Signatur lokal in unter einer Millisekunde. Kein zentraler Passwort-Vermittler nötig. | Kern-Prüfpfad heute aktiv; wiederverwendbares Prüf-Paket als Ausbaustufe. |
| **3. Aktionsvertrag, Quittung, Dokumentvorlage & Ablage** | Systeme erklären Risikoklasse, Umkehrbarkeit sowie Personenbezug vorab und liefern signierte Quittungen. Versionierte Dokumentvorlagen und systemgeführte Ablage sichern Belege über Jahre. | Aktionsverträge heute aktiv; Vorlagen und systemgeführte Ablage als Ausbaustufe. |
| **4. Delegierte Freigabe, Werkbank-Modul & Entscheidungs-Intelligenz** | Kritische Vier-Augen-Freigaben laufen über Hardware-Zweitfaktor in der Werkbank. Optionale Fachansichten docken an, und wiederkehrende Prüfungen bleiben streng auf Klasse 0 bis 1 begrenzt. | Freigabe und Modul-Anbindung heute aktiv; Begleitdienst als Ausbaustufe. |

### Versionierte Dokumentvorlagen und systemgeführte Ablage (Ausbaustufe)

Verträge und Bescheide brauchen zwei Sichten zugleich: strukturierte Datenbankfelder für Regeln sowie Fristen und rechtssichere PDF-Dokumente für Unterschriften und Archive. Jede Fähigkeit verwaltet deshalb unveränderliche, rechtlich per Haltepunkt freigegebene Dokumentvorlagen mit fester Versionsnummer, etwa für Standard-Werkverträge, DORA-Zusätze oder Nachträge. Das System prüft alle Platzhalter automatisch gegen das Fachmodell und versiegelt pro Beleg drei Fingerabdrücke: Datenstand, Vorlage und erzeugtes PDF plus Gegenzeichnung. Die strukturierte Datenbank bleibt einzige Betriebswahrheit, während Prüfer jedes Rechtsdokument über sechs bis zehn Jahre nach Handelsgesetzbuch und GoBD bitgenau nachrechnen.

Gleichzeitig beendet die `Systemgeführte Ablage` den Wildwuchs handbenannter Projektordner. Fähigkeit und Fachmodell berechnen jeden Speicherpfad eindeutig aus Fachschlüssel, Revision, Vorlage und Kurz-Fingerabdruck ohne Personennamen im Pfad. Menschen arbeiten direkt am abgelegten Dokument und legen fremde Kundenentwürfe allein in einem festen Eingangsordner `/_eingang/` ab. Das System klassifiziert, versiegelt und sortiert diese Eingänge automatisch ein. Teams finden jeden Vertragsstand sofort ohne fehleranfällige Volltextsuche, erkennen unbefugte Verschiebungen sofort und erweitern die Ablage sauber mit jeder neuen Fähigkeit.

### Schmale Ausnahme für Microsoft 365 (Zielbild / Ausbaustufe)

Eigene Systeme und Partner folgen stets dem Prinzip Protokoll-zuerst. Nur für unveränderbare Cloud-Standarddienste wie Microsoft 365 nutzt Nexus eine einzelne, dünne Identitätsbrücke ohne zentrale Passwort-Sammlung und ganz ohne eigene Azure-Cloud-Infrastruktur.

- **Strikte Trennung von Lesen und Schreiben:** Zwei getrennte Dienst-Identitäten sichern Lese- und Schreibzugriffe. Ein gestörter Lesedienst erhält technisch niemals Schreibrechte.
- **Begrenztes SharePoint mit systemgeführter Ablage:** Die Brücke verbietet globale Leserechte und öffnet nur einzelne freigegebene Projektbereiche. Nexus legt Verträge dort unter festen Pfaden ab und prüft jeden Dateistand über kryptografische Prüfsummen.
- **Begrenzte Gruppenpostfächer ohne globale Postfachrechte:** Die Brücke nutzt ausschließlich freigegebene Gruppenpostfächer mit eindeutigen Nachrichten-Kennungen und schützt Versandvorgänge gegen doppelte E-Mails.
- **Schutzmauer für Mitbestimmung (`B3A`):** Nachrichten und Unterlagen von Betriebsrat, Schwerbehindertenvertretung oder Jugendvertretung filtert die Brücke noch vor dem Kern heraus. Keine `B3A`-Inhalte gelangen jemals in das Nachweisprotokoll.

## Offene Ausbaustufen für die Oberflächen

Für dieses Kapitel sind folgende Ausbaustufen rund um die Oberflächen wichtig (Gesamtübersicht in der [Einführung](../README.md)):

| Ausbaustufe | Aktueller Stand | Nächster Schritt |
|---|---|---|
| **Gemeinsame Navigationsleiste** | Läuft heute in der Werkbank | Ausweitung auf Connect-Portal, Browser-Desktop und Terminal |
| **Live-Cloud-Prüfung der Werkbank** | 5-Reiter-Mitgliederverwaltung und Hardware-Zweitfaktor bestehen lokale End-to-End-Tests | Live-Probelauf auf dem Cloud-Cluster mit aktivem Normendienst |
| **Einzelne typisierte Entwurfs-Pfade** | Haltepunkt-Originalanzeige und Bestätigung laufen live | Abschluss verbleibender typisierter Entwurfs-Pfade im Hintergrund-Dienst |
| **Föderations-Ausbaustufen** | Live-Rechteabfrage, Freigabebelege, Hardware-Zweitfaktor und Modul-Einbindung laufen im Kern | Ausbau von Prüf-Paket, Dokumentvorlagen, systemgeführter Ablage, Begleitdienst und M365-Brücke |

Heute bestehen alle 22 gebundenen Fähigkeiten, 48 signierte Regelversionen (10 gesetzliche, 6 tarifliche, 32 betriebliche), Hardware-Zweitfaktor, 5-Reiter-Mitgliederverwaltung und voller Betriebsmodus C alle automatisierten Prüfungen.

## Kernaussagen für die Praxis

- **Oberflächen trennen:** Bereiten Sie Entwürfe im KI-Assistenten (MCP) vor und bestätigen Sie Freigaben per Hardware-Zweitfaktor allein in der Werkbank.
- **Rechte live prüfen und vergleichen:** Nutzen Sie die 5-Reiter-Mitgliederverwaltung für Vergleiche, befristete Vertretungen, Projekt-Einheiten und saubere Austritte.
- **Dauerrollen-Grenze beachten:** KI-Assistenten nutzen niemals Vertretungsrechte, Mitbestimmungsrollen oder besondere Daten nach Artikel 9 DSGVO.
- **Vier-Augen-Prinzip leben:** Prüfen Sie die Originalanzeige aus dem Kern ohne Vorauswahl und begründen Sie jede Ablehnung oder Nacharbeit.
- **Fremdsysteme offen anbinden:** Nutzen Sie die vier Föderationsverträge samt systemgeführter Ablage und begrenzen Sie Sonderbrücken streng auf Microsoft 365.
- **Betriebsmodus C einüben:** Führen Sie alle 22 gebundenen Fähigkeiten bei KI-Ausfällen sicher und vollständig in der Werkbank weiter.
