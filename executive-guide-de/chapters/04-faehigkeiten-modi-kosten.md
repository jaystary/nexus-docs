# Kapitel 04: Von der Fachanforderung zur geprüften Unternehmens-Fähigkeit

> **Das Wichtigste in 30 Sekunden:** Product Owner und Fachbereiche gestalten Prozesse in Nexus als geprüfte Fähigkeiten auf einem gemeinsamen Fachmodell. Der Kern steuert 21 gebundene Fähigkeiten und neun Routine-Prüfungen sicher über die Betriebsmodi A und C. Ein sichtbares Kostenbuch ordnet jeden Euro direkt zu und schützt Budgets mit harten Monatsgrenzen.

## Wie Product Owner in Nexus arbeiten

In vielen Unternehmen zerfällt eine Fachanforderung in Einzeltickets. Entwickler verteilen Geschäftsregeln über Formulare, Skripte und Handbücher. Niemand übersieht danach alle Fristen, Sonderfälle und Rechte.

Nexus dreht diese Arbeitsweise um. Fachbereich und Entwicklung pflegen gemeinsam klare Fähigkeiten auf einem verbindlichen **Fachmodell**. Dieses Fachmodell beschreibt alle Datenobjekte, 43 fachliche Aktionen, Rollen, Fristen, sechs Referenzkataloge und fünf Datenschutzklassen zentral.

Die fünf Datenschutzklassen reichen von `öffentlich` über `normal`, `vertraulich` und `streng-vertraulich` bis zu `besonders` (Artikel 9 DSGVO). Für jede Fähigkeit bestimmt der Product Owner Datenobjekte und Befugnisse eindeutig. Keine zweite Fähigkeit ändert denselben Bestand direkt.

Dabei gilt ein klares Prinzip: Code rechnet, Regelwerke entscheiden und der Kern protokolliert jeden Schritt. Bei Gesetzes- oder Tarifänderungen ändert sich allein das signierte Regelwerk. Der Rechenbaustein bleibt unverändert.

**Praxisbeispiel Tarifänderung und Mindestlohn:** Der gesetzliche Mindestlohn steigt, oder ein Tarifvertrag ändert Zuschläge. Im Zielbild der `Regelwerk-Pflege` pflegt der Fachbereich die neue Regelversion ohne Programmänderung in der passenden Schicht. Dabei gilt die Rangfolge: `Gesetz` schlägt `Tarif`, `Tarif` schlägt `Betrieb`, `Betrieb` schlägt `Vertrag`. Zwei unabhängige mathematische Regelbeweiser prüfen zwölf Regelpflichten auf Lücken, Rechen- und Zahlengrenzen sowie Widersprüche. Erst bei null offenen Befunden öffnet das Prüftor die Freigabe. Nexus verwaltet 40 signierte Regelversionen, davon 10 gesetzliche und 30 betriebliche.

Vor jeder Freigabe prüft Nexus Datenschutz, Vier-Augen-Prinzip und KI-freien Betrieb automatisch. Ein 90-Tage-Testsimulator der Entwicklung prüft das Zusammenspiel über drei Monatsabschlüsse ohne echte Produktivdaten.

![Abbildung 7: Organisations-, Rechte- und Fähigkeitsmodell — Steuerung von Fähigkeiten, Bestand und Strukturkarte mit harten Schutzgrenzen für Personendaten und Befugnis.](../assets/fig-07-organisations-und-rechte-modell.svg)

Abbildung 7 zeigt, wie Fachmodell, Organisation, Rollen, Regelwerke und Identitäten Fähigkeiten, Bestand und Strukturkarte steuern, während harte Grenzen Personendaten und Befugnis abschirmen.

### Checkliste für Product Owner

Befolgen Sie sechs Schritte bei jeder Fähigkeit:

1. Benennen Sie den verantwortlichen Bereich und alle eigenen Datenobjekte eindeutig.
2. Stufen Sie jedes Datenfeld in eine der fünf Datenschutzklassen ein.
3. Trennen Sie feste Rechenschritte sauber von änderbaren Regeln im Regelwerk.
4. Legen Sie Risikoklasse (0 bis 3) und Vier-Augen-Prinzip pro Wirkung fest.
5. Prüfen Sie den vollständigen Ablauf im KI-freien Betriebsmodus C.
6. Geben Sie den Entwurf erst bei null offenen Prüfbefunden frei.

## Die 21 gebundenen Fähigkeiten im Überblick

Nexus beschreibt 22 Fähigkeiten, bindet 21 fest ein und prüft sie in Tests (Stand `2026-11-29`). Vier laufen als Entscheidungstabellen direkt im Kern, siebzehn als gekapselte Rechenbausteine ohne Netzzugang.

Die 22. Fähigkeit `Regelwerk-Pflege` steuert Regeländerungen im Zielbild über vier Haltepunkte und trennt Autor, Fachprüfer und Freigeber strikt. Sie besteht Offline-Prüfungen und wartet auf ihre Einbindung.

Die Tabelle ordnet alle 21 gebundenen Fähigkeiten denselben vier Geschäftsbereichen wie das Architekturhandbuch zu. Zwanzig tragen Risikoklasse 2, nur `verhandlung` trägt Risikoklasse 1.

| Bereich | Fähigkeit | Verantwortung | Fachlicher Zweck |
|---|---|---|---|
| **Personal, Abwesenheit, Krankmeldung & Zeit (7)** | Onboarding (`onboarding`) | Personalverwaltung | Steuert Eintritte über Personal, Vertrag, Arbeitsmittel und Zugang. |
| **Personal, Abwesenheit, Krankmeldung & Zeit (7)** | Personalstamm (`personal`) | Personalverwaltung | Pflegt Stammdaten, Organisationseinheiten, Qualifikationen und Stellen. |
| **Personal, Abwesenheit, Krankmeldung & Zeit (7)** | Abwesenheit (`abwesenheit`) | Personalverwaltung | Bearbeitet Urlaubs- und Abwesenheitsanträge sowie Urlaubskonten. |
| **Personal, Abwesenheit, Krankmeldung & Zeit (7)** | Krankmeldung (`krankmeldung`) | Personalverwaltung | Schützt Artikel-9-Gesundheitsdaten und prüft Entgeltfortzahlung. |
| **Personal, Abwesenheit, Krankmeldung & Zeit (7)** | Personalantrag (`personalantrag`) | Personalverwaltung | Steuert Anträge zu Teilzeit, Elternzeit und Mutterschutz. |
| **Personal, Abwesenheit, Krankmeldung & Zeit (7)** | Zeiterfassung (`zeit`) | Zeitwirtschaft | Prüft Arbeitszeitgesetz und schützt Arbeitszeiten vor Vorgesetzten. |
| **Personal, Abwesenheit, Krankmeldung & Zeit (7)** | Offboarding (`offboarding`) | Personalverwaltung | Beendet Zeiten, Verträge, Arbeitsmittel und Zugänge geordnet. |
| **Besetzung, Einsatz, Verträge & Fristen (8)** | Leistungsanfrage (`leistungsanfrage`) | Leistungsmanagement | Führt Anfragen zu Leistungsvereinbarung, Auftrag und Position. |
| **Besetzung, Einsatz, Verträge & Fristen (8)** | Besetzung (`besetzung`) | Einsatzplanung | Ordnet Kandidaten und Profile offenen Bedarfen zu. |
| **Besetzung, Einsatz, Verträge & Fristen (8)** | Verhandlung (`verhandlung`) | Leistungsmanagement | Führt das bisherige Verhandlungsmandat (Risikoklasse 1). |
| **Besetzung, Einsatz, Verträge & Fristen (8)** | Verhandlung Anbieter (`verhandlung-anbietend`) | Leistungsmanagement | Trennt die Anbieterseite und nutzt nur Preisdaten. |
| **Besetzung, Einsatz, Verträge & Fristen (8)** | Verhandlung Anfrager (`verhandlung-anfragend`) | Anfragende Stellen | Trennt die Anfragerseite und liest nur das eigene Mandat. |
| **Besetzung, Einsatz, Verträge & Fristen (8)** | Einsatzplanung (`einsatz`) | Einsatzplanung | Plant Kundeneinsätze und pflegt Einsatzzuordnungen. |
| **Besetzung, Einsatz, Verträge & Fristen (8)** | Arbeitsvertrag (`arbeitsvertrag`) | Personalverwaltung | Verwaltet Verträge, Entgelt, Mindestlohn und Kündigungsfristen. |
| **Besetzung, Einsatz, Verträge & Fristen (8)** | Vertragsfrist (`vertragsfrist`) | Leistungsmanagement | Überwacht Vertragsfristen und startet rechtzeitig Folgeprüfungen. |
| **Finanzen, Abrechnung, Budgets & Kalkulation (3)** | Kalkulation (`kalkulation`) | Geschäftsleitung | Berechnet Kostensätze, Sozialabgaben und Preislisten. |
| **Finanzen, Abrechnung, Budgets & Kalkulation (3)** | Kostenrechnung (`kostenrechnung`) | Rechnungswesen | Verwaltet Kostenstellen, Projektbudgets und Kostenbuchungen. |
| **Finanzen, Abrechnung, Budgets & Kalkulation (3)** | Rechnung (`rechnung`) | Rechnungswesen | Erstellt Rechnungen, steuert Mahnungen und bucht Zahlungen. |
| **Arbeitsmittel, Zugänge, Eingang & Steuerung (3 + 1)** | Arbeitsmittel (`arbeitsmittel`) | Systemverwaltung | Steuert Miete, Ausgabe und Rücknahme von Arbeitsmitteln. |
| **Arbeitsmittel, Zugänge, Eingang & Steuerung (3 + 1)** | Systemzugang (`zugang`) | Systemverwaltung | Vergibt und entzieht Systemzugänge über geprüfte Freigaben. |
| **Arbeitsmittel, Zugänge, Eingang & Steuerung (3 + 1)** | Dokumenteneingang (`dokument-eingang`) | Posteingang | Prüft Belege vor jeder KI und trennt Personendaten. |

Drei Schutzbeispiele aus dem Alltag:

- **Arbeitszeit:** Mitarbeitende pflegen Arbeitszeit und Projektstunden in einer Ansicht der Werkbank. `Zeiterfassung` prüft das Arbeitszeitgesetz sofort und sperrt Arbeitszeiten für Vorgesetzte.
- **Vertragsfrist:** `Vertragsfrist` erkennt ablaufende Leistungsvereinbarungen frühzeitig und öffnet einen Haltepunkt in der Werkbank.
- **Getrennte Verhandlung:** Anbieter- und Anfragerseite arbeiten strikt getrennt. Keine Seite liest vertrauliche Personenprofile der Gegenseite.

## Neun zeitgesteuerte Routine-Prüfungen und Fristen-Horizont

Neun aktive Zeitpläne starten Pflichtprüfungen nach deutschem Kalender und Feiertagen. Sechs Sammelläufe verarbeiten bis zu 200 Fälle pro Schritt. Drei Zeitpläne prüfen Einzelfälle nach Frist-Vorlauf.

Abhängige Läufe warten zwingend auf erfolgreiche Vorläufe. Nexus sperrt Artikel-9-Gesundheitsdaten für Sammelläufe strikt.

| Routine-Prüfung | Takt und Art | Ziel-Fähigkeit | Vorbedingung und Zweck |
|---|---|---|---|
| **Zeit-Monatsabschluss** | Arbeitstag, Sammellauf | Zeiterfassung | Keine. Schließt monatliche Einsätze ab. |
| **Arbeitsmittel-Miete** | Arbeitstag, Sammellauf | Arbeitsmittel | Keine. Rechnet laufende Mieten ab. |
| **Rechnungs-Monatslauf** | Arbeitstag, Sammellauf | Rechnung | Nach Zeit-Monatsabschluss. Erstellt Monatsrechnungen. |
| **Kostenrechnungs-Abschluss** | Stichtag, Sammellauf | Kostenrechnung | Nach Zeit-Abschluss und Miete. Schließt Kostenstellen. |
| **Jährliche Entgeltprüfung** | Jahr, Sammellauf | Arbeitsvertrag | Keine. Prüft Mindestlohn und Entgelte. |
| **Kalkulations-Jahreslauf** | Jahr, Sammellauf | Kalkulation | Keine. Aktualisiert Kostensätze und Preislisten. |
| **Arbeitsvertrags-Fristen** | Vorlauf, Einzelfall | Arbeitsvertrag | Keine. Meldet Probezeit und Vertragsende. |
| **Rechnungs-Mahnung** | Vorlauf, Einzelfall | Rechnung | Keine. Prüft fällige Mahnstufen. |
| **Vertragsfrist-Prüfung** | Vorlauf, Einzelfall | Vertragsfrist | Keine. Warnt vor ablaufenden Verträgen. |

Zusätzlich prüft der **Fristen-Horizont** täglich Gesetzes-, Tarif-, Vertrags- und Schlüsselfristen rein lesend. Er meldet Fristen in drei Stufen: 30 Tage vorher (`T-30`), sieben Tage vorher (`T-7`) und am Stichtag (`T-0`). Die fachliche Zeitachse steuert Verträge und Regeln. Die getrennte Sicherheits-Zeitachse prüft kryptografische Schlüssel.

## Betriebsmodi A, B und C im Unternehmensalltag

KI-Modelle und KI-Assistenten (MCP) arbeiten strikt außerhalb der Kernsteuerung. Kein KI-Modell betritt das Prüftor, die Risikoklassen-Einstufung oder gesetzliche Entscheidungen über Personen. Drei Betriebsmodi regeln den Einsatz.

| Betriebsmodus | Rolle und aktueller Status | KI-Grenzen und Schutz | Zuständigkeit |
|---|---|---|---|
| **Betriebsmodus A** | Geprüfter Modus mit Bestätigung | KI erstellt Vorschläge auf Risikoklasse 0 ohne Werkzeuge. Eine Fachperson bestätigt jede Wirkung am Haltepunkt. | Fachbereich bestätigt in der Werkbank. Sensible Vorgänge fordern Vier-Augen-Prinzip. |
| **Betriebsmodus B** | Zielbild (noch nicht freigegeben) | Kalibrierte KI entscheidet später eng begrenzte Routinefälle innerhalb gemessener Vertrauensgrenzen und enger Risikoklassen. | Fachleitung und Prüftor setzen Grenzen. Blinde Stichproben prüfen Qualität. |
| **Betriebsmodus C** | Geprüfter KI-Stillstand | Alle KI-Modelle stehen kontrolliert still. Alle 21 Fähigkeiten laufen deterministisch über Regelwerke und Haltepunkte weiter. | Betriebsführung schaltet um. Bei Störungen rastet der Kern automatisch ein. |

Betriebsmodus C stoppt allein alle KI-Modelle, nicht den Geschäftsbetrieb.

**Praxisbeispiel Rechnungsfreigabe bei Modellstörung:** Am Monatsende fällt ein externes KI-Modell aus. Nach der vorläufigen Fehlerschwelle von drei Fehlern in 90 Sekunden wechselt der Kern automatisch in Betriebsmodus C. `Rechnung` verarbeitet alle Leistungsnachweise deterministisch weiter und legt offene Rechnungsfreigaben in die Werkbank. Keine Rechnung bleibt liegen. Keine ungeprüfte Zahlung verlässt das Unternehmen.

In vertraulichen und strengeren Arbeitsbereichen (Streams) sperrt Nexus externe KI-Modelle dauerhaft. Die Rückkehr aus Betriebsmodus C folgt vier festen Schritten:

1. Die Betriebsführung behebt die Ursache und prüft das Modell.
2. Eine berechtigte Betriebsrolle signiert einen Störungsabschluss mit eindeutiger Vorgangsnummer kryptografisch.
3. Das Prüftor prüft Rolle, Signatur und Zeitfrist über die Sicherheits-Zeitachse.
4. Ohne gültigen Nachweis verweigert der Kern die Rückkehr sofort (Fail-Closed).

## Kosten- und Budgettransparenz pro Fähigkeit

Oft verschwinden Cloud- und KI-Ausgaben in einem undurchsichtigen IT-Gemeinkostenblock. Nexus ersetzt diese Intransparenz durch ein sichtbares **Kostenbuch** in der Werkbank. Jeder Arbeitsbereich (Stream) und jede Fähigkeit bucht ihren Verbrauch auf einer klaren Abrechnungseinheit. Ein täglicher Abgleich rechnet Rechenzeit, Speicher und KI-Verbrauch auf acht Nachkommastellen gegen die Cloud-Rechnung ab.

Ungenutzte Grundlast weist das Kostenbuch als Gemeinkosten aus. Personennamen speichert es niemals und verhindert so jede unzulässige Leistungskontrolle.

Über `Kostenrechnung` setzt das Unternehmen harte Monatsbudgets pro Projektbudget-Element und Arbeitsbereich ohne Übertrag:

- **Ab 80 % Monatsbudget:** Der Budgetwächter warnt das zuständige Team einmalig ohne Personennamen.
- **Unvollständige Kostendaten:** Nexus sperrt vorsorglich KI-Aufrufe, während der Regelbetrieb weiterläuft.
- **Ab 100 % Monatsbudget:** Nexus sperrt KI-Aufrufe, schließt laufende Vorgänge ab und pausiert unkritische Dienste. Der Kern bewahrt Bestände und Nachweisprotokolle vollständig.
- **Budgeterhöhung (Risikoklasse 3):** Jede Erhöhung fordert ein frisches Vier-Augen-Prinzip. Eine zweite, unabhängige Person bestätigt den Antrag.

### Offene Ausbaustufen für dieses Kapitel

Für dieses Kapitel sind folgende offene Ausbaustufen wichtig (Gesamtübersicht in der [Einführung](../README.md)):

- **Regelwerk-Pflege:** Die 22. Fähigkeit besteht Offline-Prüfungen und wartet auf ihre Einbindung.
- **Betriebsmodus B:** Das Architekturmodell definiert diesen Modus, doch er wartet noch auf seine Freigabe.
- **Live-Cloud-Nachweise:** Der Budget-Abgleich besteht Offline-Prüfungen. Live-Cloud-Läufe der Überwachung und des externen Zeugen stehen noch aus.
- **Zweitfaktor:** Phase 1 nutzt die `Freigabe-Kennung`. Der Hardware-Zweitfaktor wartet noch auf die Web-Schnittstelle.

## Kernaussagen für die Praxis

- **Fachmodell statt Einzeltickets:** Fachbereich und Entwicklung pflegen 21 gebundene Fähigkeiten und 40 signierte Regelversionen gemeinsam.
- **Klare Grenzen und Fristen:** Jede Fähigkeit verwaltet eigene Datenobjekte mit fester Risikoklasse. Neun Routine-Prüfungen und der Fristen-Horizont (`T-30`, `T-7`, `T-0`) wachen kalendergeführt.
- **Geschäftsbetrieb ohne KI-Abhängigkeit:** Betriebsmodus A und C bestehen die Prüfungen und sichern den Betrieb bei Störungen. Betriebsmodus B bleibt ein Zielbild.
- **Transparente Kosten mit Schutzstopp:** Das Kostenbuch rechnet exakt gegen die Cloud-Rechnung ab. Es warnt bei 80 % und bremst bei 100 %.
- **Vier-Augen-Schutz bis ins Budget:** Sensible Freigaben, Modus-Rückkehr und Budgeterhöhungen (Risikoklasse 3) fordern stets unabhängige Prüfer.
