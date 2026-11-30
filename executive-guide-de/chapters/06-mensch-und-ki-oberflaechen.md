# Kapitel 06: Wie Menschen und KI zusammenarbeiten (UX — Work in Progress)

> **Das Wichtigste in 30 Sekunden:** Nutzererlebnis und Benutzeroberfläche (UX) befinden sich aktiv in Weiterentwicklung (Work in Progress). Statt einer überladenen Standard-Maske trennt Nexus die Arbeit auf vier Oberflächen: Werkbank, KI-Assistent (MCP), Arbeitsbereiche und Kommandozeile (CLI). KI-Assistenten bereiten Entwürfe nur vor, während berechtigte Menschen jede kritische Freigabe allein in der Werkbank bestätigen.

## Ausbaustand vorab: Benutzeroberfläche als Work in Progress

Nutzererlebnis und Benutzeroberfläche (UX) wachsen derzeit aktiv mit der Plattform (Work in Progress). Das Team baut Ansichten, Übergänge und Bedienwege schrittweise aus. Product Owner, Fachbereiche und Geschäftsführung sehen dadurch jederzeit den tatsächlichen Stand.

Zentrale Abläufe bestehen bereits alle Prüfungen im Testbetrieb. Die Werkbank steuert Vorgänge, Freigaben, Bestände und Kosten über 13 Seiten. Der KI-Assistent (MCP, Schnittstelle für KI-Werkzeuge) hilft über 10 neutrale Werkzeuge. Arbeitsbereiche (Streams) und Kommandozeile (CLI, Text-Steuerung für Betriebsteams) sichern Entwicklung und Betrieb ab. Derzeit ergänzt das Team die gemeinsame Navigationsleiste, die Live-Anbindung der `Normen-Linse`, strukturierte Haltepunkt-Formulare und den zweiten Bestätigungsfaktor nach Phase 1.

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

Für verbindliche Freigaben betreibt Nexus die Werkbank unter einer eigenen, abgeschotteten Web-Adresse. Fremde Anwendungen, Chat-Fenster und Terminals erhalten dort keinen Zugang. Bei Vorgängen mit Vier-Augen-Prinzip sperrt der Kern den Auslöser automatisch für die Bestätigung. In Phase 1 bestätigt die Fachperson über eine geschützte `Freigabe-Kennung`. Ein Hardware-Zweitfaktor folgt nach Phase 1.

### Praxisbeispiel: Arbeitszeit in „Meine Zeit“

Die Ansicht `Meine Zeit` vereint gesetzliche Arbeitszeiten und Projektstunden in einem klaren Zeitraster. Mitarbeitende tragen ihre Arbeitszeit in Stunden ein, etwa `7,5 Std.`. Ein Klick auf Speichern schreibt zwei getrennte Einträge in den Bestand. Der Kern schützt die gesetzliche Arbeitszeit gegen Einblicke von Vorgesetzten und gibt Projektstunden für die Abrechnung frei. Ein gesetzliches Regelwerk prüft still die Tagesgrenzen nach dem Arbeitszeitgesetz.

### Die Normen-Linse: Mindestlohn und Tarifänderung prüfen

Die `Normen-Linse` zeigt als Lese-Ansicht der Werkbank alle gültigen Regeln pro Fall und Stichtag. Sie ordnet die vier Schichten streng von oben nach unten: Gesetz schlägt Tarif, Tarif schlägt Betrieb und Betrieb schlägt Vertrag. Eine Zeitachse prüft vergangene oder künftige Stichtage, etwa beim Mindestlohn oder bei einer Tarifänderung. Ein Dokumentenvergleich verknüpft jede Regel direkt mit der Textstelle im Original-Beleg.

Nexus schützt vertrauliche Regeln dabei streng. Prüft eine Person einen Vertrag ohne Leserecht für ein vertrauliches Tarif-Regelwerk, verbirgt Nexus alle geschützten Beträge. Besteht ein Konflikt im geschützten Bereich, zeigt die `Normen-Linse` keinen falschen grünen Haken. Sie meldet stattdessen einen neutralen Eskalationshinweis an die zuständige Fachstelle und verhindert systematisches Erraten geheimer Lohnuntergrenzen.

Die `Normen-Linse` entscheidet niemals im laufenden Betrieb. Der Kern wertet stets alle 40 signierten Regelversionen (10 gesetzliche, 30 betriebliche) vollständig und ungefiltert aus. Derzeit zeigt die Werkbank die `Normen-Linse` als Vorschau, bis das Team die Live-Anbindung an den `Regelspeicher` abschließt.

## KI-Assistenten (MCP): Vorbereiten statt freigeben

KI-Assistenten (MCP, Schnittstelle für KI-Werkzeuge) arbeiten in Nexus allein als Analyse- und Vorbereitungs-Oberfläche über genau 10 neutrale Werkzeuge. Sie lesen freigegebene Daten, sichten offene Haltepunkte im Lesemodus und legen Entwürfe in Risikoklasse 0 an. Für umkehrbare Vorgänge in Risikoklasse 1 versiegelt der Dienst eine zeitlich begrenzte Vorbereitungs-Freigabe. Für Risikoklasse 2, Risikoklasse 3 und jeden Haltepunkt erzeugt der KI-Assistent allein einen neutralen `Prüflink` zur Werkbank. Eine autonome Freigabe durch KI schließt Nexus technisch aus.

Fünf Datenschutzklassen begrenzen den Datenzugang streng: öffentlich, normal, vertraulich, streng-vertraulich und besonders nach Artikel 9 DSGVO. Verwaltete Zugänge lesen höchstens vertrauliche Daten, offene Zugänge höchstens normale Daten. Besondere Daten nach Artikel 9 DSGVO, etwa Krankmeldungen, erreichen den KI-Assistenten (MCP) niemals. Angaben aus früheren Chats markiert die Oberfläche deutlich als ungeprüfte Vorschläge.

![Abbildung 5: Mensch und KI im Zusammenspiel — die KI bereitet vor, die Werkbank prüft, der Mensch gibt frei.](../assets/fig-05-mensch-und-ki-zusammenspiel.svg)

Abbildung 5 zeigt das Zusammenspiel zwischen KI-Assistent, Werkbank und Mensch. Der KI-Assistent (MCP) liest nur freigegebene Daten, bereitet den Entwurf vor und übergibt einen `Prüflink`. Erst in der abgeschotteten Werkbank prüft die Fachperson Fakten sowie Regelspur und bestätigt die Freigabe für den Kern.

### Praxisbeispiele: Rechnungsfreigabe und Vertragsfrist

- **Rechnungsfreigabe:** Eine Eingangsrechnung bis 10 Megabyte (10 MiB) durchläuft zuerst einen abgeschotteten Dokumentenprüfer ohne Internetzugang. Der KI-Assistent (MCP) liest Beträge, bereitet Risikoklasse 2 vor und liefert einen `Prüflink`. In der Werkbank prüft eine zweite Person aus der Buchhaltung Betrag sowie Regelspur und bestätigt nach dem Vier-Augen-Prinzip.
- **Vertragsfrist:** Der Fristen-Horizont warnt in drei Stufen (`T-30`, `T-7`, `T-0`) vor ablaufenden Verträgen. Der KI-Assistent (MCP) fasst Fristen zusammen und bereitet einen Entwurf zur Verlängerung oder Kündigung vor. Die Führungskraft prüft alle Angaben in der Werkbank und löst den Schritt verbindlich aus.

Streng-vertrauliche oder besondere Unterlagen nach Artikel 9 DSGVO laden Mitarbeitende stets direkt in der Werkbank hoch.

### Zusammenspiel mit den Betriebsmodi A, B und C

Im Betriebsmodus A schlägt die KI vor, und ein Mensch bestätigt jeden Schritt am Haltepunkt. Im Zielbild Betriebsmodus B übernimmt ein geprüftes Modell später begrenzte Routine-Entscheidungen unter strenger Kontrolle am Prüftor (Gate). Fällt ein Modell aus, wechselt der Kern automatisch in Betriebsmodus C. Alle 13 Werkbank-Seiten und alle 21 gebundenen Fähigkeiten laufen ohne KI weiter.

## Arbeitsbereiche (Streams): Fachbetrieb getrennt von Entwicklung

Nexus unterscheidet zwei Arten abgeschotteter Arbeitsbereiche (Streams). Fachbereichs-Arbeitsbereiche betreiben die geschützte Werkbank für den Fachbetrieb. Test- und Entwicklungs-Arbeitsbereiche stellen vorkonfigurierte Räume für Fachprojekte, Regeltests und Entwicklung bereit, strikt getrennt vom Fach-Bestand und von produktiven Freigaben:

- **Connect-Portal:** Nach persönlicher Anmeldung zeigt das Portal nur freigegebene Arbeitsbereiche einer Person samt Budgetstand aus dem Kostenbuch.
- **Browser-Desktop:** Teams starten einen abgeschotteten Arbeitsplatz direkt im Browser ohne Installation. Bei vertraulichen Arbeitsbereichen hält der Browser Sitzungsdaten allein im flüchtigen Arbeitsspeicher ohne Reste auf dem Laptop.
- **Terminal:** Ein freigegebener Entwicklungs-Arbeitsbereich bietet ein persönliches Terminal mit schnellem Neustart und ohne dauerhafte Schlüssel auf Endgeräten.

Kombiniert ein Fachbereichs-Arbeitsbereich die Werkbank mit dem Kern und einem KI-Assistenten (MCP), verbietet Nexus dort ein gemeinsames Terminal. Eine gemeinsame, einklappbare Navigationsleiste verbindet Werkbank, Connect-Portal, Browser-Desktop und Terminal. Die Werkbank liefert diese Leiste bereits aus, während das Team die drei weiteren Oberflächen angleicht (Work in Progress).

## Kommandozeile (CLI): Zugang für Betrieb und Automatisierung

Betriebsteams und Skripte nutzen die Kommandozeile (CLI, Text-Steuerung für Betriebsteams) über dieselbe gesicherte Schnittstelle wie der KI-Assistent (MCP). Nutzer melden sich persönlich über ihren Browser an. Das Programm speichert Zugangsdaten sicher im geschützten Kennwortspeicher des Betriebssystems.

Die Kommandozeile (CLI) prüft Fähigkeiten sowie Haltepunkte und reicht Dokumente bis 10 Megabyte (10 MiB) ein. Geprüfte Vorgänge der Risikoklasse 1 startet sie direkt mit Schutz gegen versehentliche Doppelausführung. Bei Risikoklasse 2, Risikoklasse 3 und jedem Haltepunkt öffnet sie zwingend die Werkbank. In automatischen Läufen ohne Bildschirm stoppt sie sofort nach Fail-Closed (Sicherer Stopp). Der Kern speichert jeden Schritt im unveränderlichen Nachweisprotokoll.

## Offene Ausbaustufen für die Oberflächen

Für dieses Kapitel sind folgende Ausbaustufen rund um die Oberflächen wichtig (Gesamtübersicht in der [Einführung](../README.md)):

| Ausbaustufe | Aktueller Stand | Nächster Schritt |
|---|---|---|
| **Gemeinsame Navigationsleiste** | Läuft heute in der Werkbank | Ausweitung auf Connect-Portal, Browser-Desktop und Terminal |
| **Live-Anbindung der `Normen-Linse`** | Zeigt heute eine Vorschau | Direkte Lese-Anbindung an den geschützten `Regelspeicher` |
| **Hardware-Zweitfaktor nach Phase 1** | Phase 1 bestätigt per `Freigabe-Kennung` | Sicherheitsschlüssel oder Biometrie für kritische Haltepunkte |
| **Fähigkeit `Regelwerk-Pflege`** | 21 von 22 Fähigkeiten liegen gebunden vor | Einbindung der 4 Haltepunkte für Autor, Fachprüfer und Freigeber |
| **Strukturierte Haltepunkt-Formulare** | Der Kern unterstützt den Weg bereits | Fertigstellung der Web-Anbindung in der Werkbank |

Heute bestehen alle 21 gebundenen Fähigkeiten aus 22 beschriebenen, 40 signierte Regelversionen (10 gesetzliche, 30 betriebliche) und voller Betriebsmodus C alle automatisierten Prüfungen.

## Kernaussagen für die Praxis

- **Oberflächen trennen:** Bereiten Sie Entwürfe im KI-Assistenten (MCP) vor und bestätigen Sie Freigaben allein in der Werkbank.
- **Ausbaustand einplanen:** Planen Sie Navigationsleiste, Live-`Normen-Linse` und Hardware-Zweitfaktor bewusst als aktive Ausbauschritte ein.
- **Sensible Daten schützen:** Laden Sie Personalakten und Dokumente nach Artikel 9 DSGVO stets direkt in der Werkbank hoch.
- **Vier-Augen-Prinzip leben:** Prüfen Sie jeden KI-Vorschlag und jede Tarifänderung anhand von Beträgen und Regelspur vor der Bestätigung.
- **Betriebsmodus C einüben:** Führen Sie alle 21 gebundenen Fähigkeiten bei KI-Ausfällen sicher und vollständig in der Werkbank weiter.
