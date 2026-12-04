# Nexus verstehen: Unternehmensprozesse algorithmisch denken, sicher ausführen und lückenlos beweisen

*Leitfaden für Product Owner, Fachbereiche und Geschäftsführung*

## Vorwort

Regulierte Unternehmen steuern Personal, Verträge, Zeiten, Einkäufe und Budgets unter strengen gesetzlichen und betrieblichen Vorgaben. Prüfer stellen bei jeder wichtigen Entscheidung drei klare Fragen. Sie verlangen Nachweise zu verantwortlicher Person, gültiger Regelversion am Stichtag und maßgeblichen Fakten.

Herkömmliche IT-Systeme verfehlen diesen Anspruch häufig. Sie verstreuen Geschäftsregeln über Formulare, Skripte und Handbücher. Unkontrollierte KI-Werkzeuge erhöhen das Risiko zusätzlich. Ihre Antworten schwanken und gefährden sensible Daten.

Nexus löst dieses Problem mit einem klaren Grundprinzip: Code rechnet, Regeln entscheiden und der Kern protokolliert jeden Schritt. Der zentrale, branchenneutrale Kern führt jeden Vorgang deterministisch aus und prüft jede Befugnis live. KI-Assistenten arbeiten streng außerhalb dieser Steuerung und bereiten nur vor. Menschen prüfen kritische Entscheidungen und geben sie allein frei.

Dieses Handbuch richtet sich an Product Owner, Fachbereiche und Geschäftsführung. Es erklärt Geschäftslogik, Entscheidungswege, Risikogrenzen und Prüfnachweise ohne Entwicklerjargon. Alle Kennzahlen und Ausbaustufen stimmen exakt mit dem geprüften Stand vom `2026-12-04` im [Architekturhandbuch](../architecture-book/README.md) überein.

**Wichtige Einordnung vorab:** Nexus läuft heute noch nicht im Produktivbetrieb. Belegt sind Offline-Beweise, automatisierte Tests gegen echte Datenbanken und ein Cloud-Probelauf auf einem früheren Stand.

### Geprüfte Kennzahlen auf einen Blick (Stand `2026-12-04`)

| Bereich | Geprüfter Stand | Geschäftliche Bedeutung |
|---|---|---|
| **Fähigkeiten** | Alle 22 Fähigkeiten fest gebunden | Alle 22 Fachabläufe inklusive `Regelwerk-Pflege` bestehen alle Tests und liegen gebunden vor. |
| **Regelwerke** | 48 signierte Regelversionen | 10 gesetzliche, 6 tarifliche und 32 betriebliche Versionen bilden den geprüften Regelbestand ab. |
| **Schichten** | 4 strenge Vorrangstufen | Gesetz schlägt Tarif, Tarif schlägt Betrieb und Betrieb schlägt Vertrag. |
| **Rollenklassen** | 4-Klassen-Rollenmodell (`B1`–`B4`) | Nexus trennt Grundausstattung, Fachrollen, Mitbestimmung (`B3A`), Aufsicht (`B3B`) und Infrastruktur (`B4`) mathematisch geprüft. |
| **Risikoklassen** | 4 Stufen (0 bis 3) | Das Prüftor bewertet jede Änderung ohne KI von 0 (Entwurf) bis 3 (Grundsatzänderung). |
| **Datenschutzklassen** | 5 Stufen | Nexus trennt Daten von öffentlich über normal, vertraulich und streng-vertraulich bis besonders nach Artikel 9 DSGVO. |
| **Freigabe & Zweitfaktor** | Hardware-Zweitfaktor & Originalanzeige | Kritische Haltepunkte prüfen Hardware-Signatur, Benutzerprüfung, neutrale Voreinstellung und Pflichtbegründung direkt gegen den Kern. |
| **Fristen-Horizont** | 3 Frühwarnstufen (`T-30`, `T-7`, `T-0`) | Der Frühwarndienst meldet kommende Regel-, Vertrags- und Schlüsselfristen vor und am Stichtag. |
| **Betriebsmodi** | Modi A, B und C | Betriebsmodus A erfordert menschliche Bestätigung. Betriebsmodus B dient als Zielbild (noch nicht freigegeben). Betriebsmodus C arbeitet komplett ohne KI. |

### Offene Ausbaustufen und Grenzen (verbindliche Gesamtübersicht)

Dieses Handbuch trennt geprüfte Fähigkeiten ehrlich von offenen Ausbaustufen. Die folgende Übersicht fasst alle wesentlichen offenen Grenzen vom Stand `2026-12-04` zusammen:

- **Kein Produktivbetrieb und offene Cloud-Live-Prüfungen:** Live-Cloud-Prüfungen für den aktuellen Kernstand, den Berechtigungsspeicher mit Schlüsseltrennung und große Lasttests stehen noch aus.
- **Live-Betrieb des externen Zeugen:** Die unabhängige Prüfsoftware besteht Offline-Prüfungen inklusive pseudonymer Rechte-Nachrechnung. Ihr Live-Betrieb im getrennten Prüfkonto steht noch aus.
- **Einheitliche Benutzeroberfläche (UX — Work in Progress):** Die Werkbank bietet 5 Reiter für Berechtigungen, Originalanzeige mit Hardware-Zweitfaktor und Live-Normendienst. Die einheitliche Navigationsleiste über alle Oberflächen wächst weiter zusammen.
- **Weitere technische und konzeptionelle Grenzen:** Betriebsmodus B, vollautomatische KI-Regelsynthese und die Drosselung verdeckter Fristensignale bleiben offen. Auch einzelne formale Kernbeweise, einheitliche Versionsstände und automatische Freigabesperren im Code-Archiv warten noch.

Den prüffähigen Gesamtüberblick bietet das [Berechtigungskonzept & die Verfahrensdokumentation in Kapitel 07](chapters/07-datenschutz-trennung-reifegrad.md#berechtigungskonzept-und-verfahrensdokumentation). Alle technischen Details dokumentiert das [Architekturhandbuch im Anhang B.6](../architecture-book/chapters/appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries) transparent. Jedes Kapitel greift nur die für sein Thema wichtigen Ausbaustufen auf.

## Lese-Pfade nach Rolle

Wählen Sie den Lese-Pfad für Ihre Aufgabe im Unternehmen:

- **Geschäftsführung (30–40 Min.):** Lesen Sie zuerst [Kapitel 01](chapters/01-was-nexus-ist.md) und [Kapitel 03](chapters/03-lebenszyklus-kontrolle-beweis.md) für Prüftor und Vier-Augen-Prinzip. Prüfen Sie danach [Kapitel 04](chapters/04-faehigkeiten-modi-kosten.md) für Betriebsmodi und Kostenbuch sowie [Kapitel 08](chapters/08-praxisleitfaden-po-und-fuehrung.md) für Führungs-Checklisten.
- **Product Owner (vollständig):** Lesen Sie alle acht Kapitel der Reihe nach von [Kapitel 01](chapters/01-was-nexus-ist.md) bis [Kapitel 08](chapters/08-praxisleitfaden-po-und-fuehrung.md). Halten Sie dabei das verbindliche [Fach-Glossar](chapters/anhang-glossar.md) griffbereit.
- **Recht, Compliance & Betriebsrat:** Starten Sie mit [Kapitel 03](chapters/03-lebenszyklus-kontrolle-beweis.md) über Prüftor, Zeitachsen und Beweiskraft sowie [Kapitel 05](chapters/05-normen-gesetze-tarife.md) über `Regelwerk-Pflege`. Lesen Sie danach die `Normen-Linse` in [Kapitel 06](chapters/06-mensch-und-ki-oberflaechen.md) und Datenschutz sowie Reifegrad in [Kapitel 07](chapters/07-datenschutz-trennung-reifegrad.md).
- **Brücke zur IT-Architektur:** Öffnen Sie das englischsprachige [Architekturhandbuch](../architecture-book/README.md) für technische Beweise und Cloud-Betrieb. Nutzen Sie die Übersetzungstabelle im [Fach-Glossar](chapters/anhang-glossar.md) und [Anhang B](../architecture-book/chapters/appendix-b-reference-matrix.md) für die Abstimmung mit Architekten.

## Sprach- und Stilregel (angelehnt an ASD-STE100)

Jedes Kapitel und der Anhang folgen kontrolliertem Fachdeutsch, angelehnt an die Prinzipien von ASD-STE100. Halten Sie diese zehn Regeln bei jeder Erweiterung ein:

1. Schreiben Sie klares, geschäftstaugliches Deutsch für Product Owner, Fachbereiche und Geschäftsführung.
2. Begrenzen Sie jeden beschreibenden Satz auf höchstens 25 Wörter, bevorzugt auf 12 bis 18 Wörter.
3. Begrenzen Sie jeden Handlungsschritt und jeden Glossar-Eintrag auf höchstens 20 Wörter.
4. Formulieren Sie genau eine Aussage pro Satz und vermeiden Sie Schachtelsätze sowie Semikolons.
5. Schreiben Sie konsequent im Aktiv und Präsens und nennen Sie stets den Handelnden.
6. Nutzen Sie für Checklisten und Handlungsanweisungen den klaren Imperativ.
7. Verwenden Sie jeden Begriff aus dem [Fach-Glossar](chapters/anhang-glossar.md) mit genau einer festen Bedeutung.
8. Beschreiben Sie technische Schutzprinzipien allein über ihre geschäftliche Wirkung, etwa kryptografische Signatur oder unveränderliches Nachweisprotokoll.
9. Verzichten Sie auf Werbefloskeln und benennen Sie offene Grenzen ebenso klar wie bewiesene Fähigkeiten.
10. Schließen Sie Geheimnisse, persönliche Dateipfade, Adressdaten, Kontonummern und echte Personendaten strikt aus.

## Inhaltsverzeichnis

### Teil I: Grundidee, algorithmisches Denken und Vorgangs-Lebenszyklus

- **Kapitel 01:** [Was Nexus ist — und was es bewusst nicht ist](chapters/01-was-nexus-ist.md).  
  Warum klassische Prozesse und unkontrollierte KI bei Prüfungen scheitern. Wie Nexus Vorgänge deterministisch ausführt und jeden Schritt beweist.
- **Kapitel 02:** [Was es bedeutet, Prozesse algorithmisch zu denken](chapters/02-prozesse-algorithmisch-denken.md).  
  Vom Wiki-Prozess zum prüfbaren Geschäftsmodell mit konkretem Pausenregel-Beispiel und sieben klaren Prinzipien. Warum zwei mathematische Regelbeweiser klassische Stichprobentests vor dem Produktivstart übertreffen.
- **Kapitel 03:** [Wie ein Vorgang abläuft — Lebenszyklus, Prüftor und Beweiskraft](chapters/03-lebenszyklus-kontrolle-beweis.md).  
  Fünf feste Stationen vom Start bis zum Nachweisprotokoll. Risikoklassen 0 bis 3, Haltepunkte, Vier-Augen-Prinzip, zwei Zeitachsen und datensparsame Beweiskraft.

### Teil II: Fähigkeiten, Normen und Zusammenarbeit von Mensch und KI

- **Kapitel 04:** [Von der Fachanforderung zur geprüften Unternehmens-Fähigkeit](chapters/04-faehigkeiten-modi-kosten.md).  
  Gemeinsames Fachmodell mit allen 22 gebundenen Fähigkeiten in vier Geschäftsbereichen und neun Routine-Prüfungen. Betriebsmodi A, B und C sowie Kostenbuch mit harten Monatsbudgets.
- **Kapitel 05:** [Gesetze, Tarife und Betriebsvereinbarungen sicher steuern (Normen)](chapters/05-normen-gesetze-tarife.md).  
  Vier Schichten und 48 signierte Regelversionen (10 gesetzliche, 6 tarifliche, 32 betriebliche). Gebundene `Regelwerk-Pflege` über vier Haltepunkte mit Live-Berechtigungsabgleich, Normen-Linse, Fristen-Horizont (`T-30`, `T-7`, `T-0`) und Sicherheitsmauer.
- **Kapitel 06:** [Wie Menschen und KI zusammenarbeiten (UX — Work in Progress)](chapters/06-mensch-und-ki-oberflaechen.md).  
  Das Mehr-Oberflächen-Modell trennt Werkbank (inkl. Hardware-Zweitfaktor und 5-Reiter-Mitgliederverwaltung), KI-Assistent (MCP mit Dauerrollen-Grenze), Arbeitsbereiche und Kommandozeile (CLI). Es erklärt zudem das offene Föderationsprotokoll samt Dokumentvorlagen, systemgeführter Ablage und M365-Brücke.

### Teil III: Datenschutz, Reifegrad und Praxisleitfaden

- **Kapitel 07:** [Datenschutz, Bereichstrennung, Berechtigungskonzept und Reifegrad](chapters/07-datenschutz-trennung-reifegrad.md).  
  Abgeschottete Arbeitsbereiche (Streams), fünf Datenschutzklassen bis Artikel 9 DSGVO, Artikel-17-Schlüssellöschung und prüffähiges Berechtigungskonzept & Verfahrensdokumentation. Unveränderliches Nachweisprotokoll, externer Zeuge (in Arbeit) und ehrlicher Reifegrad.
- **Kapitel 08:** [Praxisleitfaden für Product Owner und Geschäftsführung](chapters/08-praxisleitfaden-po-und-fuehrung.md).  
  Neue Rollenverteilung, Fünf-Punkte-Raster und sechs Pflichtfragen vor jeder neuen Fähigkeit. Fünf Stolpersteine, Protokoll-zuerst bei Fremdsystemen sowie sicherer Start im Betriebsmodus C.

### Anhang

- **Anhang:** [Verbindliches Fach-Glossar (Deutsch & Nexus-Begriffe)](chapters/anhang-glossar.md).  
  55 verbindliche Definitionen in kontrolliertem Fachdeutsch mit höchstens 20 Wörtern pro Eintrag. Enthält die Übersetzungstabelle zum Architekturhandbuch.

## Abbildungsverzeichnis

| Abbildung | Titel | Kapitel | Datei |
|---|---|---|---|
| Abbildung 1 | Die vier Bausteine von Nexus — Vom Gesetz zur geprüften Entscheidung | [Kapitel 01](chapters/01-was-nexus-ist.md) | [`assets/fig-01-gesamtueberblick.svg`](assets/fig-01-gesamtueberblick.svg) |
| Abbildung 2 | Stichprobentest vs. mathematische Vollständigkeit | [Kapitel 02](chapters/02-prozesse-algorithmisch-denken.md) | [`assets/fig-02-stichprobe-vs-beweis.svg`](assets/fig-02-stichprobe-vs-beweis.svg) |
| Abbildung 3 | Lebenszyklus eines Vorgangs mit menschlichem Haltepunkt und Nachweis | [Kapitel 03](chapters/03-lebenszyklus-kontrolle-beweis.md) | [`assets/fig-03-vorgangs-lebenszyklus.svg`](assets/fig-03-vorgangs-lebenszyklus.svg) |
| Abbildung 4 | Vom neuen Gesetz zur aktiven Regel — Vier Kontrollstufen mit Rollentrennung | [Kapitel 05](chapters/05-normen-gesetze-tarife.md) | [`assets/fig-04-normen-vier-haltepunkte.svg`](assets/fig-04-normen-vier-haltepunkte.svg) |
| Abbildung 5 | Mensch und KI im Zusammenspiel — Mehr-Oberflächen-Modell (Work in Progress) | [Kapitel 06](chapters/06-mensch-und-ki-oberflaechen.md) | [`assets/fig-05-mensch-und-ki-zusammenspiel.svg`](assets/fig-05-mensch-und-ki-zusammenspiel.svg) |
| Abbildung 6 | Vertrauens- und Trennungsgrenzen im Unternehmen | [Kapitel 07](chapters/07-datenschutz-trennung-reifegrad.md) | [`assets/fig-06-vertrauensgrenzen.svg`](assets/fig-06-vertrauensgrenzen.svg) |
| Abbildung 7 | Organisations-, Rechte- und Fähigkeitsmodell | [Kapitel 04](chapters/04-faehigkeiten-modi-kosten.md) | [`assets/fig-07-organisations-und-rechte-modell.svg`](assets/fig-07-organisations-und-rechte-modell.svg) |
