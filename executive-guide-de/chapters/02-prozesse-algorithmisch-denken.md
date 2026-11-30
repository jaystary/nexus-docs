# Kapitel 02: Was es bedeutet, Prozesse algorithmisch zu denken

> **Das Wichtigste in 30 Sekunden:** Ein algorithmischer Prozess ersetzt lose Handbücher und reine Stichprobentests durch ein ausführbares, mathematisch prüfbares Geschäftsmodell. Zwei unabhängige Regelbeweiser prüfen jede Regeländerung vor dem Produktivstart auf Lücken, Widersprüche und Schichtgrenzen. Der Kern führt alle 21 gebundenen Fähigkeiten eindeutig aus, erzwingt menschliche Freigaben und sichert lückenlose Nachweise.

## Der Paradigmenwechsel: Vom Wiki-Prozess zum prüfbaren Geschäftsmodell

Viele regulierte Unternehmen steuern ihre Kernabläufe noch riskant. Ein Fachbereich beschreibt den Ablauf in einem Wiki. Ein IT-Team übersetzt diesen Text danach in Formulare, Einzelfallskripte und Abfragen. Vor dem Start prüft das Team zehn Beispiele als Stichprobentest. Danach hofft die Organisation, dass Sonderfälle keinen Schaden anrichten.

Dieses Muster scheitert unter gesetzlicher Aufsicht regelmäßig. Ändert der Gesetzgeber einen Grenzwert, veralten Wiki, Formular und Abrechnung versetzt. Niemand sieht auf einen Blick, welche Regel heute wirklich gilt. Im Streitfall suchen Teams tagelang nach E-Mails und Freigaben.

Algorithmisches Prozessdenken dreht dieses Vorgehen um. Geschäftsregeln liegen nicht mehr als unverbindliche Prosa neben der Software. Sie bilden ein eindeutiges, ausführbares Geschäftsmodell. Ein klares Grundprinzip trägt diese Architektur: Code rechnet, Regeln entscheiden und der Kern protokolliert jeden Schritt.

Der zentrale Kern steuert jeden Vorgang (Lauf) deterministisch und prüft jede Befugnis live. Das gemeinsame Fachmodell beschreibt verbindlich alle Datenobjekte, 43 fachliche Aktionen, fünf Datenschutzklassen und feste Wertelisten. Auf dieser Basis liegen heute 21 gebundene Fähigkeiten aus 22 beschriebenen Fachabläufen geprüft vor. Sie steuern unter anderem Arbeitszeit, Arbeitsvertrag, Abwesenheit, Krankmeldung, Vertragsfrist, Kostenrechnung und Rechnung.

Die fachlichen Entscheidungen liegen nicht im Programmcode verstreut. Nexus verwaltet derzeit 40 signierte Regelversionen, davon 10 gesetzliche und 30 betriebliche. Im Zielbild der `Regelwerk-Pflege` steuern Product Owner, Recht und Fachbereiche Regeländerungen direkt über vier Haltepunkte. Mathematische Regelbeweiser prüfen das gesamte Regelwerk bereits heute vor jedem Produktivstart vollständig.

## Durchgerechnetes Beispiel: Von der Prosa-Regel zum algorithmischen Prozess

Was bedeutet algorithmisches Prozessdenken ganz konkret ohne Programmierkenntnisse? Ein einfaches Alltagsbeispiel zur gesetzlichen Pausenregel macht den Unterschied sofort greifbar.

**Unverbindlicher Prosa-Satz im Wiki:** „Bei langen Arbeitstagen machen Mitarbeitende angemessene Pausen, außer die Teamleitung stimmt kurzfristig etwas anderes ab.“

Dieser Satz lässt fünf zentrale Fragen offen: Ab welcher Stunde gilt „lang“? Wie viele Minuten sind „angemessen“? Darf eine Teamleitung eine gesetzliche Pause streichen? Wer sieht den Eintrag? Und wie belegt das Unternehmen die Prüfung nach drei Jahren?

Algorithmisches Denken zerlegt denselben Ablauf in sechs eindeutige Bausteine:

| Baustein | Eindeutige Festlegung im Geschäftsmodell |
|---|---|
| **Zustände des Vorgangs** | `Entwurf` → `Regelprüfung` → `Haltepunkt (nur bei Sonderfall)` → `Abgeschlossen` oder `Sicherer Stopp`. |
| **Bedingungen (Schicht Gesetz)** | Über `6 Std.` Arbeitszeit erfordert mindestens `30 Min.` Pause. Über `9 Std.` erfordert mindestens `45 Min.` Pause. |
| **Eindeutiges Ergebnis** | Erfüllte Pflichtpause schließt den Tag in Risikoklasse 1 ab. Fehlende Pause erzeugt einen Hinweis und sperrt den Monatsabschluss. |
| **Ausnahme (`Abweichung`)** | Die Schicht `Gesetz` verbietet jede `Abweichung` ausnahmslos. Nur betriebliche Zusatzregeln erlauben befristete Ausnahmen mit Vier-Augen-Freigabe. |
| **Rolle und Datenschutz** | Mitarbeitende erfassen ihre Zeiten selbst. Direkte Vorgesetzte sehen Projektstunden für die Abrechnung, aber keine gesetzlichen Arbeitszeiten. |
| **Nachweis** | Das Nachweisprotokoll speichert Stichtag, Regelversion und Prüfsumme. Exporte zeigen nur Tagesdaten ohne minutengenaue Kontrolle. |

Genau das meint „Prozesse algorithmisch denken“: Kein Produktverantwortlicher schreibt Programmcode. Stattdessen legt der Fachbereich Zustände, Bedingungen, Ergebnisse, zulässige Ausnahmen, Rollen und Nachweise so genau fest, dass kein Sonderfall offen bleibt.

## Die sieben Kernprinzipien algorithmischen Prozessdenkens

Sieben klare Prinzipien unterscheiden einen algorithmischen Prozess in Nexus von klassischer Software und freien KI-Werkzeugen. Jedes Prinzip löst ein konkretes Haftungs- oder Steuerungsproblem.

### Prinzip 1: Explizite statt implizite Regeln

In vielen Betrieben steuert stilles Kopfwissen den Alltag. Mitarbeitende kennen Ausnahmen aus Gesprächen oder alten E-Mails. Der Satz „Das machen wir immer so“ ersetzt eine verbindliche Vorgabe. Verlässt eine Schlüsselperson das Team, verliert das Unternehmen die Kontrolle.

Algorithmisches Denken verlangt für jede Ausnahme eine ausdrückliche Bedingung. Jede Regel nennt Auslöser, Gültigkeitszeitraum, Datenquelle und eindeutiges Ergebnis. Unausgesprochene Gewohnheiten erhalten keinen Platz im Ablauf.

**Praxisbeispiel Arbeitszeit:** Das Unternehmen erfasst gesetzliche Arbeitszeiten und Projektstunden gemeinsam in einer Oberfläche. Das Regelwerk formuliert Höchstarbeitszeiten, Pausen und Ruhezeiten als explizite Bedingungen. Mitarbeitende tragen ihre Arbeitszeit selbst ein. Direkte Vorgesetzte sehen Projektstunden für die Abrechnung, aber keine geschützten gesetzlichen Arbeitszeitdaten. Das System schließt verdeckte Verhaltenskontrollen aus und prüft das Arbeitszeitgesetz nachvollziehbar.

### Prinzip 2: Vollständigkeit statt reiner Stichprobentests

Klassische Stichprobentests prüfen nur wenige Beispiele. Ein Testplan deckt vielleicht zwanzig typische Fälle ab. Bei zehntausend Kombinationen aus Tarifgruppe, Standort, Arbeitszeit und Stichtag bleiben tausende Randfälle offen. Dort entstehen teure Rückforderungen oder Bußgelder.

Nexus übertrifft klassische Stichprobentests durch die Pflichtenprüfung vor jeder Freigabe. Zwei unabhängige mathematische Regelbeweiser prüfen jedes Regelwerk über zwölf Regelpflichten. Sie durchsuchen den gesamten modellierten Fallraum nach jedem Gegenbeispiel. Eine zusätzliche Nutzungsprüfung erkennt unerreichbare Prozessschritte und ungenutzte Felder.

Findet ein Regelbeweiser eine Lücke, einen Widerspruch oder eine überschrittene Zahlengrenze, stoppt das Prüftor (Gate) die Freigabe. Ausnahmen für offene Regelpflichten erlaubt Nexus nicht. Beide Beweiser stimmen überein, bevor eine neue Version startet. Ergänzend sichert eine blinde Stichprobe Entwürfe gegen unerwartete Praxisfälle ab.

![Abbildung 2: Stichprobentest vs. mathematische Vollständigkeit — warum ein Regelbeweis jeden Sonderfall findet.](../assets/fig-02-stichprobe-vs-beweis.svg)

Abbildung 2 zeigt den Unterschied zwischen klassischer Prüfung und mathematischer Vollständigkeit. Ein Stichprobentest prüft einzelne Punkte und übersieht Lücken zwischen den Beispielen. Die beiden unabhängigen Regelbeweiser prüfen hingegen den gesamten definierten Fallraum vor dem Produktivstart und finden jeden Grenzfall innerhalb des Modells.

**Praxisbeispiel Mindestlohn:** Der Gesetzgeber erhöht den Mindestlohn zum Jahreswechsel. Gleichzeitig gelten Entgeltgruppen, Teilzeitmodelle, Zuschläge und Übergangsfristen. Ein klassischer Stichprobentest prüft drei Vollzeitverträge und meldet fälschlich grünes Licht. Lückenprüfung und Widerspruchsprüfung in Nexus rechnen sämtliche Kombinationen durch. Sie entdecken ein Teilzeitmodell mit Sonderzuschlag unterhalb der gesetzlichen Grenze. Das Prüftor stoppt die Freigabe, bis der Fachbereich die Lücke schließt.

### Prinzip 3: Erzwungene Regel-Hierarchie in vier Schichten

Regulierte Unternehmen arbeiten stets mit mehreren Regelquellen. Gesetze, Tarifverträge, Betriebsvereinbarungen und Einzelverträge greifen täglich ineinander. In klassischen Systemen überschreibt eine späte Datenbankänderung leicht eine höhere Vorgabe.

Nexus verankert die rechtliche Rangfolge fest im Kern. Vier strenge Schichten ordnen jedes Regelwerk eindeutig von oben nach unten. **Gesetz schlägt Tarif, Tarif schlägt Betrieb und Betrieb schlägt Vertrag.** Niedrigere Schichten konkretisieren höhere Regeln nur innerhalb enger Grenzen oder ausdrücklich erlaubter Spielräume.

Verletzt eine Betriebsregel eine höhere Schicht, blockiert das Prüftor diese Version vor dem Start. Eine `Abweichung` gegen gesetzliche Regeln verbietet Nexus technisch ausnahmslos. Auch vertrauliche Tarifregeln schützt der Kern vollständig. Sieht eine Fachperson einen vertraulichen Tarif nicht, prüft der Kern dennoch gegen den gesamten signierten Regelbestand. Bei einem Konflikt zeigt die Normen-Linse keinen geschützten Tariftext, sondern meldet eine Eskalation an die Tarifabteilung.

**Praxisbeispiel Tarifänderung:** Eine Tarifrunde hebt das Mindestentgelt für eine Standortgruppe an. Gleichzeitig plant ein Fachbereich eine Betriebsvereinbarung mit abweichender Zulagenstaffel. Der Regelbeweiser erkennt den Vorrang der Schicht Tarif sofort. Das Prüftor blockiert die widersprüchliche Betriebsregel und schützt bestehende Verträge vor unzulässiger Unterzahlung.

### Prinzip 4: Determinismus und Wiederholbarkeit (Replay)

Prüfer, Betriebsräte und Gerichte stellen nach Jahren dieselbe Frage. Welche Fakten und welche Regelversion begründen eine Entscheidung am Stichtag? Klassische Systeme überschreiben Stammdaten und alte Formeln. Später rechnet niemand den damaligen Zustand nach.

Nexus erzwingt Determinismus in jedem Vorgang. Gleiche Fakten, gleiche Regelversion und gleiches Datum erzeugen exakt dasselbe Ergebnis. Zum Start eines Vorgangs friert der Kern Fähigkeits- und Regelversion ein. Spätere Regeländerungen verändern keinen offenen Vorgang.

Zudem speichert der Kern jeden Schritt unveränderlich im Nachweisprotokoll. Durch Replay (Wiederholbarkeit) berechnet der Kern jeden abgeschlossenen Vorgang aus diesem Protokoll erneut. Das Ergebnis stimmt heute, in fünf Jahren und vor Gericht exakt überein.

**Praxisbeispiel Vertragsfrist:** Ein Rahmenvertrag enthält eine feste Kündigungsfrist. Der Fristen-Horizont und ein wiederkehrender Zeitplan starten die Prüfung der Vertragsfrist automatisch. Der Kern prüft den Stichtag, dokumentiert die Freigabe und schließt den Vorgang ab. Zwei Jahre später bestreitet der Kunde die fristgerechte Mitteilung. Das Replay aus dem Nachweisprotokoll belegt exakt den damaligen Vertragsstand, die gültige Regelversion und die verantwortliche Person.

### Prinzip 5: Menschliche Verantwortung per Architektur

Automatisierung entbindet keine Führungskraft von ihrer Haftung. Trotzdem erlauben klassische Systeme riskante Abkürzungen. Eine Person legt eine Änderung an und gibt sie über weite Sonderrechte selbst frei. Oder eine Freigabe läuft formlos über eine Chat-Nachricht.

Nexus baut menschliche Verantwortung direkt in den Kern ein. Das Prüftor stuft jede Änderung deterministisch in vier Risikoklassen von 0 bis 3 ein. Klasse 0 deckt Entwürfe ab. Klasse 1 umfasst umkehrbare Routineänderungen. Klasse 2 schützt wesentliche Wirkungen wie Freigaben oder Buchungen. Klasse 3 gilt für Grundsatzänderungen. Unbekannte Objekte landen sicher in Risikoklasse 2.

Kritische Vorgänge pausieren zwingend an einem Haltepunkt (Hold). Nur eine berechtigte Person bestätigt diesen Haltepunkt in der Werkbank. Das Vier-Augen-Prinzip schließt den Auslöser technisch aus. Stets bestätigt eine zweite unabhängige Person die Freigabe. Kein regulärer Betriebszugang und kein Programm kann diese Sperre umgehen.

Besonders streng greift dieses Prinzip im Zielbild der `Regelwerk-Pflege`. Vier Haltepunkte trennen Autor, Fachprüfer und Freigeber strikt. Bei mitbestimmungspflichtigen Betriebsregeln zeichnet der Betriebsrat an Haltepunkt 3 mit. Erst an Haltepunkt 4 geben Geschäftsführung oder Betriebsleitung die Regel frei.

**Praxisbeispiel Rechnungsfreigabe:** Das Rechnungswesen startet eine Monatsrechnung auf Basis geprüfter Leistungsnachweise. Wegen der wesentlichen Außenwirkung greift Risikoklasse 2. Der Kern öffnet einen Haltepunkt in der Werkbank und sperrt den Auslöser für die Freigabe. Eine zweite befugte Person prüft Betrag und Nachweis und bestätigt die Freigabe kryptografisch protokolliert.

### Prinzip 6: Sicher anhalten statt still falsch rechnen

Viele Systeme verbergen Fehler hinter Standardwerten oder stillen Ausweichpfaden. Fehlt eine Befugnis oder fällt ein Dienst aus, rechnet der Ablauf mit falschen Daten weiter. Der Schaden fällt erst Monate später auf.

Nexus folgt dem Prinzip Fail-Closed (Sicherer Stopp). Fehlen Befugnisse, treten Regelkonflikte auf oder veraltet ein Regelstand, stoppt der Kern den Vorgang sofort. Er schreibt keine ungeprüften Daten in den Bestand.

Dasselbe Schutzprinzip steuert KI-Modelle über drei feste Betriebsmodi:

- **Betriebsmodus A:** Ein KI-Modell erstellt einen Vorschlag. Eine berechtigte Fachperson bestätigt diesen Vorschlag zwingend am Haltepunkt vor jeder Wirkung.
- **Betriebsmodus B (Zielbild, noch nicht freigegeben):** Ein geprüftes KI-Modell trifft später abgegrenzte Routine-Entscheidungen innerhalb kalibrierter Vertrauensgrenzen. Das Prüftor begrenzt das zulässige Risiko strikt.
- **Betriebsmodus C:** Der Kern führt alle Fähigkeiten vollständig ohne KI aus.

Fällt ein KI-Modell aus oder liefert es wiederholt Fehler, wechselt der Kern automatisch in Betriebsmodus C. Kritische Abläufe laufen ohne Unterbrechung weiter. Erst nach dokumentierter und signierter Störungsbehebung durch eine befugte Rolle kehrt der Betrieb zurück.

**Praxisbeispiel Rechnungsfreigabe bei Störung:** Am Monatsende bricht die Verbindung zum KI-Dienst ab. Der Kern aktiviert sofort Betriebsmodus C und vermerkt den Wechsel im Nachweisprotokoll. Arbeitszeit, Kostenrechnung und Rechnung laufen regelbasiert weiter. Statt eines KI-Vorschlags sendet der Kern den Vorgang direkt in die Werkbank. Alle Rechnungen verlassen das Unternehmen pünktlich und korrekt geprüft.

### Prinzip 7: KI bereitet vor, Mensch entscheidet

Sprachmodelle lesen unstrukturierte Dokumente schnell und fassen lange Texte zusammen. Für rechtsverbindliche Entscheidungen im Kern eignen sie sich nicht. Ihre Antworten schwanken zwischen Durchläufen und liefern keinen mathematischen Beweis.

Nexus trennt Vorbereitung und Entscheidung strikt. Der KI-Assistent (MCP) arbeitet außerhalb der Steuerungslogik innerhalb fester Leitplanken. Er liest nur freigegebene Daten, erstellt Entwürfe und markiert Auffälligkeiten. Prüftor, Risikoklassen und gesetzliche Regeln bleiben frei von KI.

Fünf Datenschutzklassen von öffentlich bis besonders nach Artikel 9 DSGVO schützen sensible Daten. Arbeitsbereiche (Streams) mit vertraulichen oder höheren Daten schließen externe KI-Modelle aus. Berührt ein Entwurf eine kritische Wirkung, übergibt der KI-Assistent den Vorgang über einen Prüflink zwingend an die Werkbank. Dort entscheidet ein befugter Mensch.

**Praxisbeispiel Dokumenteneingang und Vertragsfrist:** Täglich treffen Kundenverträge und Personalbelege im Dokumenteneingang ein. Ein signiertes Eingangs-Regelwerk prüft jeden Eingang vor jedem KI-Aufruf. Persönliche oder besonders geschützte Gesundheitsdaten leitet der Kern ohne KI direkt an einen Haltepunkt der Personalverwaltung. Bei regulären Kundenverträgen extrahiert der KI-Assistent Laufzeit und Kündigungsfrist als ungeprüften Entwurf. Eine Fachperson prüft diese Angaben in der Werkbank gegen das Original und bestätigt die Übernahme.

## Drei Prozesswelten im direkten Vergleich

Die Tabelle zeigt Product Ownern und Geschäftsführung den Unterschied zwischen klassischen Systemen, freien KI-Agenten und Nexus.

| Dimension | Klassisches ERP / Ticket-Workflow | Freier KI-Agent | Algorithmischer Prozess in Nexus |
|---|---|---|---|
| **Regelquelle** | Verstreut über Wikis, Code, Formulare und Abfragen. | Unverbindliche Textanweisungen und Trainingswissen. | 40 signierte Regelversionen (10 gesetzliche, 30 betriebliche) in vier Schichten. |
| **Sonderfälle** | Klassische Stichprobentests übersehen Randfälle bis zum Schaden. | Modell improvisiert und vergisst Ausnahmen. | Zwei unabhängige Regelbeweiser prüfen den definierten Fallraum vor dem Produktivstart. |
| **Widerspruchsprüfung** | Manuelle Durchsicht mit hohem Risiko. | Keine verlässliche Prüfung. Modell glättet Konflikte sprachlich. | Automatische Lücken- und Widerspruchsprüfung über zwölf Regelpflichten. |
| **Haftung / Freigabe** | Häufig per E-Mail, Ticket oder weiten Sonderrechten. | Hohe Gefahr unbeaufsichtigter Aktionen ohne Haftung. | Prüftor (Risikoklassen 0–3), Werkbank-Haltepunkte, Vier-Augen-Prinzip. |
| **Nachweis vor Gericht** | Mühsame Rekonstruktion aus veränderbaren Tabellen. | Nicht reproduzierbar, weil Antworten schwanken. | Unveränderliches Nachweisprotokoll mit exaktem Replay am Stichtag. |
| **Änderungsgeschwindigkeit** | Langsam durch Code-Änderungen und Testzyklen. | Schnell, aber unkalkulierbar und nicht prüffest. | Schnell und sicher durch Trennung von Code, Regelwerk und Fristen-Horizont. |

## Geschäftlicher Nutzen für Product Owner und Geschäftsführung

Algorithmisches Prozessdenken verbessert drei zentrale Steuerungsgrößen im regulierten Alltag messbar.

**Schnellere, sichere Regelanpassung:** Nexus trennt Rechenbausteine und Regelwerke klar. Fachbereiche ändern Schwellenwerte, Fristen und Tarifstaffeln künftig im Regelwerk, ohne die Kernsoftware umzubauen. Der Fristen-Horizont meldet kommende Vertrags-, Gesetzes- und Schlüsselfristen vor und am Stichtag (`T-30`, `T-7`, `T-0`). Zwei Regelbeweiser sichern jede neue Version vor dem Start ab.

**Messbares statt geschätztes Compliance-Risiko:** Führungskräfte verlassen sich nicht mehr auf punktuelle Handtests. Jede Änderung durchläuft dasselbe Prüftor mit klarer Risikoklasse 0 bis 3. Jede freigegebene Regelversion weist null offene Regelpflichten nach. Jede Datenbewegung achtet die fünf Datenschutzklassen und die Grenzen abgeschotteter Arbeitsbereiche (Streams).

**Weniger Personenabhängigkeit:** Explizite Regeln beenden gefährliches Kopfwissen. Product Owner, Recht, Betriebsrat und IT arbeiten am selben verbindlichen Fachmodell. Neue Mitarbeitende verstehen Abläufe rasch, weil Beschreibung und Ausführung übereinstimmen.

### Ehrliche Grenzen und offene Ausbaustufen

Vertrauen wächst durch Ehrlichkeit über offene Baustellen. Für dieses Kapitel sind folgende offene Punkte besonders wichtig (Gesamtübersicht in der [Einführung](../README.md)):

- Die 22. Fähigkeit `Regelwerk-Pflege` besteht Offline-Prüfungen und wartet auf ihre Einbindung.
- Die `Normen-Linse` zeigt Regelzusammenhänge bereits als Vorschau und wartet auf die Live-Anbindung an den Regelspeicher.
- In Phase 1 bestätigt die Werkbank Haltepunkte über eine `Freigabe-Kennung`. Der Hardware-Zweitfaktor folgt nach Phase 1.
- Der externe Zeuge rechnet Prüfpunkte offline nach und wartet auf seinen Live-Betrieb im getrennten Prüfkonto.

Zudem gilt eine klare Grenze jeder Technik. Mathematische Beweise schützen Regeln und Befugnisse innerhalb des beschriebenen Regel- und Fallraums. Sie ersetzen niemals menschliche Urteilskraft, rechtliche Bewertung oder verantwortliche Führung.

### So starten Sie im nächsten Fachgespräch

Nutzen Sie diese vier Schritte, wenn Sie einen Unternehmensprozess für Nexus bewerten:

1. Trennen Sie im Gespräch klar zwischen festem Prozessablauf und veränderlichen Geschäftsregeln.
2. Ordnen Sie jede Regel eindeutig einer der vier Schichten zu: Gesetz, Tarif, Betrieb oder Vertrag.
3. Legen Sie für jede kritische Wirkung die Risikoklasse und zwei unabhängige Freigaberollen fest.
4. Prüfen Sie, wie der Vorgang im Betriebsmodus C ohne KI sicher fertig läuft.

## Kernaussagen für die Praxis

- **Regeln statt Prosa:** Ein algorithmischer Prozess macht Zustände, Regeln und Ausnahmen eindeutig und schließt die Lücke zum Wiki.
- **Vollständigkeit vor dem Start:** Zwei unabhängige Regelbeweiser prüfen alle Kombinationen im Fallraum über zwölf Regelpflichten vor dem Produktivstart.
- **Rechtliche Rangfolge im Kern:** Nexus erzwingt die vier Schichten Gesetz, Tarif, Betrieb und Vertrag ohne Ausnahmen.
- **Beweisbarkeit und klare Haftung:** Determinismus, Replay, Risikoklassen 0–3, Haltepunkte und Vier-Augen-Prinzip sichern jeden Vorgang ab.
- **KI als Werkzeug, nie als Entscheider:** Der KI-Assistent (MCP) bereitet vor. Menschen entscheiden in der Werkbank. Betriebsmodus C sichert den Betrieb ohne KI ab.
