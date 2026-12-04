# Kapitel 08: Praxisleitfaden für Product Owner und Geschäftsführung

> **Das Wichtigste in 30 Sekunden:** Nexus verlagert Kontrollen von späten Prüfungen direkt in klare Alltagsabläufe. Fünf Entscheidungskriterien und sechs Pflichtfragen leiten Product Owner und Geschäftsführung vor jeder neuen Fähigkeit. Fünf eingebaute Schutzmechanismen fangen typische Einführungsfehler ab und halten den Betrieb auch ohne KI stabil.

Die Kapitel 01 bis 07 erklären Kern, Regelwerke, Prüftor (Gate), Oberflächen, Datenschutz und Nachweise. Dieses Kapitel übersetzt diese Grundlagen in feste Prüfraster und Handlungsanweisungen für Ihren Alltag. Alle Begriffe folgen dem verbindlichen [Fach-Glossar](anhang-glossar.md).

## Wie sich die vier Schlüsselrollen verändern

Klassische Projekte trennen Fachanforderung, Umsetzung und Prüfung zeitlich voneinander. Dadurch wandern Regeln unsichtbar in den Programmcode, und Prüfer finden Fehler erst nachträglich. Nexus ordnet die vier wichtigsten Rollen klar neu. Jede Rolle übernimmt im laufenden Ablauf genau ihre fachliche Verantwortung.

| Rolle | Typischer Engpass bisher | Neue Aufgabe mit Nexus | Konkreter Nutzen im Alltag |
|---|---|---|---|
| **Product Owner** | Verwaltet lange Ticket-Listen und vermittelt späte Sonderwünsche. | Hütet klare Fähigkeiten, eindeutige Regelqualität und saubere Haltepunkte. | Weniger Nacharbeit und schnelle, prüfbare Freigaben. |
| **Fachbereich, Recht und Compliance** | Prüft Software erst kurz vor dem Start oder nach Fehlern. | Pflegt Gesetze, Tarife und Betriebsregeln künftig vorab als signiertes Regelwerk. | Keine versteckten Regeln und klare Nachweisbarkeit zum Stichtag. |
| **Betriebsrat** | Erhält neue Abläufe spät und prüft Datenschutz nur auf Papier. | Bestätigt mitbestimmungspflichtige Betriebsregeln im Zielbild direkt am dritten Haltepunkt. | Technische Sperren verhindern Leistungs- und Verhaltenskontrolle dauerhaft. |
| **IT-Entwicklung** | Versteckt Sonderregeln und Ausnahmen tief im Programmcode. | Baut kleine, geprüfte Rechenbausteine und Anbindungen für den Kern. | Weniger Fehlerquellen und schnelle Anpassungen bei Regelwechseln. |

### Praxisbeispiel: Tarifänderung mit klarer Rollentrennung

Ein neuer Tarifvertrag hebt zum 1. Januar mehrere Entgeltstufen an. In der fest gebundenen `Regelwerk-Pflege` grenzt der Autor in Stufe 1 den Geltungsbereich ab, und eine unabhängige Fachperson entwirft die Regel in Stufe 2. Zwei unabhängige mathematische Regelbeweiser prüfen alle zwölf Regelpflichten auf Lücken, Widersprüche und Rechenfehler. Ein unabhängiger Fachprüfer und bei Betriebsregeln der Betriebsrat bestätigen den Entwurf am dritten Haltepunkt in der Werkbank. Erst danach gibt die Geschäftsführung oder Betriebsleitung als Freigeber die Regelversion am vierten Haltepunkt per Hardware-Zweitfaktor frei.

Der Kern erzwingt dabei eine strenge Drei-Rollen-Trennung ohne Vertretungs-Abkürzungen: Autor, Fachprüfer und Freigeber sind stets drei verschiedene Personen. Die Geschäftsführung entscheidet am vierten Haltepunkt ohne den Betriebsrat und ohne das Entwurfsteam. Gleichzeitig schützt Nexus Mitarbeitende nach Paragraf 87 Absatz 1 Nummer 6 Betriebsverfassungsgesetz. Der Kern sperrt Ranglisten, persönliche Geschwindigkeitswerte und minutengenaue Stempel in betrieblichen Auswertungen und Nachweis-Exporten. Die `B3A`-Schutzmauer schirmt gewählte Betriebsrats-Mandate zudem dauerhaft gegen Arbeitgeber-Änderungen ab.

## Entscheidungs-Checkliste: Wann lohnt sich ein algorithmischer Prozess?

Nicht jeder Ablauf braucht eine eigene Fähigkeit im Kern. Ein kurzes Gespräch oder ein einfaches Formular löst freie Abstimmungen ohne Prüfpflicht oft schneller. Ein algorithmischer Prozess lohnt sich dort, wo feste Regeln, Haftung und Nachweispflicht zusammentreffen.

Bewerten Sie jeden geplanten Geschäftsablauf anhand dieses Fünf-Punkte-Rasters:

| Kriterium | Einfaches Formular oder Gespräch genügt | Algorithmischer Prozess in Nexus lohnt sich | Beispiel aus dem Alltag |
|---|---|---|---|
| **1. Regelungsdichte** | Grobe Leitlinien lassen großen Ermessensspielraum zu. | Feste Vorgaben aus Gesetz, Tarif, Betrieb und Vertrag steuern den Fall. | **Arbeitszeit:** Höchstarbeitszeiten und Ruhezeiten gelten täglich verbindlich. |
| **2. Haftungs- und Prüfungsrisiko** | Fehler erzeugen kleinen Aufwand ohne externe Prüfpflicht. | Prüfer fordern Beweise zu Regelversion, Fakten und Person. | **Mindestlohn:** Jeder Arbeitsvertrag hält den gesetzlichen Mindestlohn nachweisbar ein. |
| **3. Wiederholhäufigkeit** | Teams klären den Vorgang einmalig oder sehr selten. | Der Vorgang läuft regelmäßig, im Monatsabschluss oder fristgebunden. | **Vertragsfrist:** Der Fristen-Horizont prüft Verträge wiederkehrend vor Ablauf. |
| **4. Mehr-Augen-Pflicht** | Eine Person entscheidet allein ohne Interessenskonflikt. | Das Vier-Augen-Prinzip trennt Antrag, Prüfung und Freigabe verbindlich. | **Rechnungsfreigabe:** Eine zweite berechtigte Person bestätigt Zahlung oder Mahnung. |
| **5. Änderungsfrequenz** | Kriterien bleiben über Jahre unverändert. | Gesetze, Tarife oder Schwellenwerte ändern sich regelmäßig zum Stichtag. | **Tarifänderung:** Neue Entgeltstufen greifen am Stichtag ohne Programmänderung. |

### Entscheidungsregel in drei Schritten

1. Prüfen Sie alle fünf Kriterien gemeinsam mit Product Owner, Fachbereich und Rechtsabteilung.
2. Wählen Sie Nexus, sobald mindestens zwei Kriterien klar für einen algorithmischen Prozess sprechen.
3. Nutzen Sie bei null oder einem Treffer bewusst ein einfaches Formular oder ein Gespräch.

## Die sechs Pflichtfragen vor jeder neuen Fähigkeit

Nexus bindet heute alle 22 Fähigkeiten fest ein und verwaltet 48 signierte Regelversionen (10 gesetzliche, 6 tarifliche, 32 betriebliche). Das gemeinsame Fachmodell beschreibt dafür 54 fachliche Aktionen. Product Owner, Fachbereich und Führung klären diese sechs Pflichtfragen verbindlich vor dem Start jeder neuen Fähigkeit.

### 1. Welche Regel-Schichten gelten?

Legen Sie fest, welche der vier Schichten gelten: Gesetz, Tarif, Betrieb und Vertrag. Von den 48 signierten Regelversionen bilden 10 gesetzliche, 6 tarifliche und 32 betriebliche Regeln ab. Höhere Schichten schlagen tiefere Schichten ohne Ausnahme. Beim **Mindestlohn** senkt kein Vertrag die gesetzliche Grenze ab, und Gesetze verbieten jede Abweichung.

- Nennen Sie alle maßgeblichen Gesetze, Tarife, Betriebsregeln und Untergrenzen schriftlich vor dem Start.

### 2. Welche Risikoklasse (0–3) trägt der Vorgang?

Risikoklasse 0 deckt Entwürfe ab, und Klasse 1 deckt umkehrbare Alltagsaktionen ab. Klasse 2 schützt wesentliche Wirkungen wie eine **Rechnungsfreigabe** oder Vertragsänderung. Klasse 3 schützt Grundsatzänderungen an Kern, Schlüsseln oder Budgetrahmen. Das Prüftor (Gate) bewertet ohne KI und hebt unbekannte Fälle im sicheren Stopp (Fail-Closed) auf Klasse 2 an.

- Bewerten Sie jede Schreibaktion nach ihrem echten Schadensrisiko statt nach Bequemlichkeit.

### 3. Wo muss ein Mensch am Haltepunkt entscheiden?

Bestimmen Sie alle Stellen, an denen ein Haltepunkt (Hold) den Vorgang bis zur Freigabe in der Werkbank pausiert. Bei einer **Vertragsfrist** meldet der Fristen-Horizont ablaufende Verträge rechtzeitig bei `T-30`, `T-7` und `T-0`. Der Frühwarndienst eskaliert Fristen automatisch, doch ein Mensch entscheidet über Kündigung oder Verlängerung.

- Benennen Sie je Haltepunkt eine klare Rolle mit mindestens drei Berechtigten und striktem Vier-Augen-Prinzip.

### 4. Wie begrenzen Sie jede Rollenklasse und Vertretung?

Ordnen Sie jede Rolle einer der vier Klassen (`B1` Grundausstattung bis `B4` Infrastruktur) aus dem [Berechtigungskonzept in Kapitel 07](07-datenschutz-trennung-reifegrad.md#berechtigungskonzept-und-verfahrensdokumentation) zu. Der Kern befristet Rollenmitgliedschaften standardmäßig auf 180 Tage und befristete Vertretungen mit engeren Betragsgrenzen streng nach unten. Bei Versetzung oder Schließung einer Projekt-Einheit entzieht der Kern sämtliche abgeleiteten Rechte sofort. Das Vier-Augen-Prinzip sperrt Auslöser, betroffene Person und Vertreter gegen Selbstfreigaben, während KI-Assistenten niemals Vertretungsrechte erhalten.

- Befristen Sie jede Vertretung eindeutig, tragen Sie feste Betragsobergrenzen ein und sperren Sie kritische Rollen gegen Vertretung.

### 5. Welche Datenschutzklasse gilt für die Daten?

Ordnen Sie jedes Datenfeld einer von fünf Datenschutzklassen zu: öffentlich, normal, vertraulich, streng-vertraulich oder besonders nach Artikel 9 DSGVO. Ab vertraulich sperrt Nexus externe Cloud-KI-Modelle im Arbeitsbereich. Besonders geschützte Daten gelangen niemals in den KI-Assistenten (MCP) oder die Kommandozeile (CLI). Bei der **Arbeitszeit** sehen Vorgesetzte nur Projektstunden, während der Kern gesetzliche Arbeitszeiten und Krankmeldungen technisch sperrt.

- Stufen Sie Gesundheitsdaten und Gewerkschaftsbezüge als besonders ein und führen Sie diese Fälle nur in der Werkbank.

### 6. Welches Kostenbudget trägt die Fähigkeit?

Ordnen Sie jede Fähigkeit genau einem Arbeitsbereich (Stream) und einer Kostenstelle im Kostenbuch zu. Jedes Monatsbudget gilt für einen Kalendermonat ohne Übertrag. Ab 80 Prozent Verbrauch warnt das Kostenbuch ohne Personennamen. Ab 100 Prozent stoppt der Budgetwächter neue KI-Aufrufe und unkritische Dienste hart, während offene Vorgänge geordnet enden.

- Legen Sie Monatsdeckel und Kostenstelle vorab fest und planen Sie Budgeterhöhungen über Risikoklasse 3 und Vier-Augen-Prinzip.

## Fünf typische Stolpersteine — und wie Nexus sie abfängt

In Einführungsprojekten locken fünf scheinbare Abkürzungen. Jede erzeugt später teure Prüfungsfunde oder Datenlecks. Nexus fängt diese Fehler direkt im Kern und an den Oberflächen ab.

| Typischer Stolperstein | Gefahr im Unternehmensalltag | Wie Nexus den Fehler technisch abfängt |
|---|---|---|
| **1. „Ausnahmen klären wir erst später“** | Sonderfälle wandern in Tabellen oder Programmcode und brechen Gesetze. | Lückenprüfung und Widerspruchsprüfung stoppen unvollständige Regelwerke vorab. Betriebliche Ausnahmen laufen nur als Abweichung mit Vier-Augen-Prinzip. |
| **2. „Die KI soll direkt freigeben“** | Sprachmodelle schwanken bei Randfällen und lösen falsche **Rechnungsfreigaben** aus. | Keine KI betritt das Prüftor. Im Betriebsmodus A entwirft der KI-Assistent (MCP) nur. Betriebsmodus B bleibt ein geschütztes Zielbild. |
| **3. „Eine Teststichprobe reicht“** | Zehn Handtests übersehen Monatswechsel, Feiertage und überlappende **Tarifänderungen**. | Zwei Regelbeweiser prüfen alle zwölf Regelpflichten. Eine blinde Stichprobe stoppt fehlerhafte Entwürfe, und der 90-Tage-Testsimulator prüft drei Monatsabschlüsse. |
| **4. „Wir packen alles in eine Maske“** | Ein Portal vermischt freie KI-Chats, fremde Dateien und verbindliche Freigaben. | Nexus trennt die Werkbank strikt von KI-Assistent (MCP), Kommandozeile (CLI) und Dokumenteneingang. Klassen 2 und 3 laufen nur in der Werkbank. |
| **5. „Passwörter und Rechte per E-Mail“** | Geteilte Zugänge zerstören Nachweise und hebeln das Vier-Augen-Prinzip sofort aus. | Der Kern prüft jede persönliche Befugnis live pro Schritt und stoppt bei Lücken im sicheren Stopp (Fail-Closed). Nur eine zweite Person ändert Rechte. |

## Fremdsysteme anbinden: Protokoll-zuerst statt Schnittstellen-Wildwuchs

Viele Digitalisierungsprojekte scheitern an hunderten handgebauten Einzel-Schnittstellen mit fest gespeicherten Zugangsdaten. Nexus folgt deshalb bei jeder Systemanbindung einer klaren Führungsregel aus [Kapitel 06](06-mensch-und-ki-oberflaechen.md#externe-systeme-anbinden-offenes-nexus-protokoll).

1. Prüfen Sie zuerst, ob das Zielsystem eigene Dienste, ERP-Erweiterungen oder anpassbare Partnerplattformen umfasst.
2. Fordern Sie dort zwingend die vier offenen Verträge des Föderationsprotokolls statt zentraler Passwort-Adapter.
3. Genehmigen Sie eine schmale Identitätsbrücke ohne Azure-Cloud-Infrastruktur ausschließlich für unveränderbare Cloud-Dienste wie Microsoft 365.

Fordern Sie zudem für jedes dokumentenlastige Fachmodul rechtlich freigegebene Dokumentvorlagen und die `Systemgeführte Ablage` ein. So bleiben Daten im Bestand führend, Verträge über sechs bis zehn Jahre nachrechenbar und SharePoint-Ordner dauerhaft frei von Personendaten.

## Sicher starten: Betriebsmodus C und ehrliche Ausbaustufen

Ein sicherer Start beginnt klein, messbar und ohne KI-Abhängigkeit. Im Betriebsmodus C läuft jede Fähigkeit komplett ohne KI. Bei wiederholten Modellstörungen wechselt der Kern automatisch in Betriebsmodus C. Die Rückkehr in den KI-Betrieb erfordert einen signierten Störungsabschluss durch eine berechtigte Betriebsrolle.

1. Starten Sie Ihr erstes Pilotvorhaben im KI-freien Betriebsmodus C oder im Betriebsmodus A.
2. Lassen Sie große Regeländerungen vorab im 90-Tage-Testsimulator der Entwicklung über drei Monatsabschlüsse prüfen.
3. Üben Sie den Wechsel in Betriebsmodus C und die Rückkehr regelmäßig mit dem Betriebsteam.
4. Planen Sie alle offenen Ausbaustufen vor einem Produktivbetrieb realistisch in Ihren Projektplan ein.

Für Ihre Projektplanung sind folgende offene Ausbaustufen vom Stand `2026-12-04` entscheidend (vollständige Übersicht in der [Einführung](../README.md)):

- **Kein Produktivbetrieb und offene Cloud-Live-Prüfungen:** Live-Cloud-Prüfungen des aktuellen Kernstands, des Berechtigungsspeichers, des Normendienstes und große Lasttests stehen noch aus.
- **Externer Zeuge im Live-Betrieb:** Der unabhängige Nachweisprüfer rechnet Prüfpunkte und pseudonyme Rechte-Ketten offline nach und wartet auf seinen Live-Betrieb im getrennten Prüfkonto.
- **Navigation und Signal-Drosselung:** Die einheitliche Navigationsleiste über alle Oberflächen und die Drosselung verdeckter Fristensignale folgen vor dem Vollbetrieb.
- **Betriebsmodus B und offene Restpunkte:** Betriebsmodus B, vollautomatische KI-Regelsynthese und einzelne Versions-Abgleiche bleiben bewusst offen.

Alle technischen Details und das vollständige Prüfungs-Verzeichnis dokumentiert das [Architekturhandbuch im Anhang B.6–B.7](../../architecture-book/chapters/appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries).

## Kernaussagen für die Praxis

- **Klare Rollen statt Nacharbeit:** Product Owner, Fachbereich, Betriebsrat und IT-Entwicklung tragen getrennte, verbindliche Verantwortung im Prozess.
- **Bewusste Auswahl spart Aufwand:** Nutzen Sie das Fünf-Punkte-Raster für regelstarke, prüfpflichtige Abläufe statt für freie Abstimmungen.
- **Sechs Pflichtfragen vor Baubeginn:** Klären Sie Schichten, Risikoklasse, Haltepunkte, Vertretungsgrenzen, Datenschutzklasse und Kostenbudget immer vorab.
- **Schutz im Kern schlägt Papierregeln:** Pflichtenprüfung, Prüftor, isolierte Werkbank und Live-Befugnisprüfung blockieren Einführungsfehler technisch.
- **Protokoll-zuerst bei Fremdsystemen:** Verbinden Sie eigene und Partner-Systeme offen über das Föderationsprotokoll und begrenzen Sie Sonderbrücken auf Microsoft 365.
- **Handlungsfähig ohne KI:** Starten Sie Pilotvorhaben in Betriebsmodus C oder A und planen Sie offene Ausbaustufen ehrlich ein.
