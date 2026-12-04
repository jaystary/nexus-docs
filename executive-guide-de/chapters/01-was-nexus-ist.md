# Kapitel 01: Was Nexus ist — und was es bewusst nicht ist

> **Das Wichtigste in 30 Sekunden:** Nexus führt geregelte Unternehmensprozesse immer gleich aus, hält bei kritischen Entscheidungen für einen Menschen an und belegt jeden Schritt. Der zentrale Kern prüft jede Befugnis live und wendet signierte Regelwerke eindeutig an. Menschen behalten an verbindlichen Haltepunkten und am Prüftor jederzeit die volle Kontrolle. Nexus läuft heute noch nicht im Produktivbetrieb, sondern besteht Offline-Beweise, Datenbanktests und einen Cloud-Probelauf.

## Das Grundproblem im regulierten Unternehmensalltag

Regulierte Unternehmen steuern Personal, Arbeitszeiten, Verträge, Einkäufe und Rechnungen unter strengen Vorgaben. Gesetze, Tarifverträge, Betriebsvereinbarungen und Einzelverträge greifen täglich ineinander. Bei einer Prüfung stellen Revision, Wirtschaftsprüfer oder Betriebsrat drei klare Fragen. Sie verlangen Nachweise zur verantwortlichen Person, zur gültigen Regelversion am Stichtag und zu den maßgeblichen Fakten.

Bestehende Werkzeuge scheitern im Alltag regelmäßig an diesen drei Fragen. Drei Schwachstellen erzeugen hohe Haftungsrisiken und großen Prüfaufwand:

- **Verstreutes Wissen:** Geschäftsregeln stecken in PDF-Dokumenten, E-Mails, Tabellen und Köpfen einzelner Fachpersonen. Nach einer Tarifänderung übersehen Teams leicht betroffene Verträge oder Fristen.
- **Unsichtbare Software-Logik:** Klassische Software vergräbt Regeln tief in Formularen, Programmcode und Datenbanken. Fachbereiche können nicht mehr selbst prüfen, welche Regel am Stichtag greift.
- **Freie KI-Agenten:** Unkontrollierte KI-Werkzeuge raten bei Lücken, erfinden Ausnahmen und schwanken bei gleicher Anfrage. Im Ernstfall ändern sie Daten ohne Freigabe oder geben vertrauliche Personaldaten preis.

| Ansatz | Ort der Geschäftsregeln | Hauptrisiko bei Prüfungen |
|---|---|---|
| **PDFs, E-Mails, Tabellen** | Verstreut in Dateien und Köpfen | Teams nutzen veraltete Fassungen und übersehen Fristen. |
| **Klassische Software** | Versteckt in Programmcode und Masken | Fachbereiche können den Regelstand am Stichtag kaum nachweisen. |
| **Freie KI-Agenten** | Implizit in schwankenden Modell-Antworten | Ergebnisse weichen ab, und sensible Daten fließen ab. |
| **Nexus** | In signierten, geprüften Regelwerken | Der Kern entscheidet eindeutig und protokolliert jeden Schritt. |

## Was Nexus leistet: Eindeutige Ausführung mit oder ohne KI

Nexus löst dieses Grundproblem mit einem einfachen Prinzip. Code rechnet, signierte Regelwerke entscheiden, und der zentrale Kern protokolliert jeden Schritt. Diese Trennung macht jeden Vorgang nachvollziehbar, wiederholbar und prüffähig.

Drei feste Schutzprinzipien tragen jede Ausführung auf der Plattform:

- **Determinismus und Replay (Wiederholbarkeit):** Gleiche Eingaben, gleiche Regelversion und gleiches Datum liefern stets exakt dasselbe Ergebnis. Prüfer berechnen jeden Vorgang allein aus dem Nachweisprotokoll erneut.
- **Fail-Closed (Sicherer Stopp):** Bei fehlender Befugnis, Regelkonflikten oder Systemstörungen stoppt Nexus den Vorgang sofort. Das System verhindert jede ungeprüfte Änderung im Bestand.
- **Kontrollierte KI in drei Betriebsmodi:** Im **Betriebsmodus A** erstellt ein KI-Assistent (MCP, Schnittstelle für KI-Werkzeuge) Entwürfe. Eine berechtigte Fachperson bestätigt jeden Entwurf zwingend am Haltepunkt. **Betriebsmodus B** plant als Zielbild enge KI-Routine innerhalb kalibrierter Grenzen, hat aber noch keine Freigabe für den Einstieg. Im **Betriebsmodus C** führt der Kern alle Fähigkeiten komplett ohne KI aus. Bei Modellstörungen wechselt der Kern automatisch in Betriebsmodus C, sodass der Betrieb weiterläuft.

Die Praxisbeispiele zeigen, wie Nexus fünf typische Alltagsvorgänge absichert.

| Alltagsvorgang | Typisches Risiko heute | Steuerung durch Nexus |
|---|---|---|
| **Arbeitszeit** | Pausen- oder Höchstgrenzen-Verstöße fallen erst im Monatsbericht auf. | Der Kern prüft Einträge gegen das Arbeitszeitgesetz und sperrt unzulässige Abschlüsse. |
| **Mindestlohn** | Eine alte Vertragsvorlage unterschreitet neue gesetzliche Lohnuntergrenzen unbemerkt. | Das gesetzliche Regelwerk schlägt jeden Einzelvertrag und stoppt die Anlage sofort. |
| **Vertragsfrist** | Ein Team verpasst eine Kündigungsfrist in einer Leistungsvereinbarung. | Der Fristen-Horizont warnt rechtzeitig und öffnet einen Haltepunkt mit Vier-Augen-Prinzip. |
| **Rechnungsfreigabe** | Eine Person startet und bestätigt hohe Buchungen ohne Zweitprüfung. | Das Prüftor stuft das Risiko ein, erzwingt das Vier-Augen-Prinzip und signiert die Freigabe. |
| **Tarifänderung** | Ein neuer Tarifvertrag widerspricht bestehenden Betriebsvereinbarungen einzelner Standorte. | Mathematische Regelbeweiser decken Konflikte vor der Freigabe auf und wahren den Tarifvorrang. |

## Die vier Bausteine von Nexus im Überblick

Nexus teilt seine Verantwortung in vier abgegrenzte Bausteine. Jeder Baustein löst genau eine geschäftliche Aufgabe und begrenzt Risiken klar.

![Abbildung 1: Die vier Bausteine von Nexus — Normen, Unternehmens-Fähigkeiten, Nexus-Kern sowie Oberflächen und Arbeitsbereiche.](../assets/fig-01-gesamtueberblick.svg)

Abbildung 1 zeigt den Weg eines Geschäftsereignisses durch alle vier Bausteine von Nexus von links nach rechts. Geprüfte Normen speisen alle 22 gebundenen Unternehmens-Fähigkeiten. Der zentrale Nexus-Kern prüft Befugnis, Regeln sowie Haltepunkte und verbindet sich mit geschützten Oberflächen und Arbeitsbereichen.

### 1. Normen: Vom Gesetz und Tarif zur geprüften Regel

Der Baustein Normen überführt Gesetze, Tarifverträge und Betriebsvereinbarungen geordnet in maschinenlesbare Regelwerke. Vier strenge Schichten regeln den Vorrang eindeutig: Gesetz schlägt Tarif, Tarif schlägt Betrieb und Betrieb schlägt Vertrag. Niedrigere Schichten verengen höhere Vorgaben, brechen aber niemals zwingendes Recht.

Der Stand vom `2026-12-04` umfasst 48 signierte Regelversionen. Davon sind 10 gesetzliche, 6 tarifliche und 32 betriebliche Regelversionen. Vor jeder Freigabe führen zwei unabhängige mathematische Regelbeweiser die Pflichtenprüfung über zwölf Regelpflichten aus. Lückenprüfung und Widerspruchsprüfung blockieren fehlerhafte Entwürfe vor jedem Einsatz.

Die fest gebundene Fähigkeit `Regelwerk-Pflege` trennt Autor, Fachprüfer und Freigeber strikt über vier Haltepunkte. Bei mitbestimmungspflichtigen Betriebsregeln zeichnet der Betriebsrat am dritten Haltepunkt mit. Der Live-Normendienst prüft Befugnisse direkt gegen den Kern und sperrt vertretene Rollen für Regel-Freigaben. Ein täglicher Fristen-Horizont meldet auslaufende Gesetze, Verträge und Schlüssel in drei Stufen (`T-30`, `T-7`, `T-0`).

### 2. Unternehmens-Fähigkeiten: Alle 22 Geschäftsabläufe fest gebunden

Auf dem neutralen Kern ruht das verbindliche Fachmodell des Unternehmens. Es definiert alle Datenobjekte, 54 fachliche Aktionen und fünf Datenschutzklassen von öffentlich bis besonders nach Artikel 9 DSGVO. Alle Abteilungen sprechen damit dieselbe präzise Geschäftssprache.

Abgegrenzte Fähigkeiten (Capabilities) setzen dieses Modell um. Am geprüften Stand vom `2026-12-04` bindet Nexus alle 22 Fähigkeiten fest ein und prüft sie in Tests:

- **Personal, Abwesenheit, Krankmeldung und Zeit (7):** Onboarding, Personalstamm, Abwesenheit, Krankmeldung, Personalantrag, Arbeitszeit und Offboarding.
- **Besetzung, Einsatz, Verträge und Fristen (8):** Leistungsanfrage, Besetzung, bisherige Verhandlung, getrennte Verhandlung (Anbieter und Anfrager), Einsatzplanung, Arbeitsvertrag und Vertragsfrist.
- **Finanzen, Abrechnung, Budgets und Kalkulation (3):** Kalkulation, Kostenrechnung und Rechnungsstellung mit festen Monatsbudgets.
- **Arbeitsmittel, Zugänge, Eingang und Regelsteuerung (4):** Arbeitsmittel, abgesicherte Systemzugänge, geprüfter Dokumenteneingang und die fest gebundene `Regelwerk-Pflege`.

### 3. Nexus-Kern: Zentrale Regel-, Rechte- und Beweismaschine

Der Kern ist die zentrale, branchenneutrale Steuerungslogik der Plattform. Er verwaltet alle Befugnisse im 4-Klassen-Rollenmodell (`B1` Grundausstattung bis `B4` Infrastruktur) und speichert jeden Berechtigungsstand dauerhaft und revisionssicher. Vor jedem Schritt prüft der Kern jede Befugnis live gegen aktuelle Rollen und befristete Vertretungen.

Vor jeder kritischen Wirkung bewertet das deterministische Prüftor (Gate) die Änderung ohne KI nach vier Risikoklassen:

- **Risikoklasse 0 (Entwurf):** Vorbereitende Schritte ohne dauerhafte Außenwirkung.
- **Risikoklasse 1 (umkehrbar):** Operative Änderungen mit geregelter Rücknahme im Zeitfenster.
- **Risikoklasse 2 (wesentlich):** Wichtige Freigaben, externe Wirkungen sowie sicherheitshalber jeder unbekannte Fall.
- **Risikoklasse 3 (Grundsatzänderung):** Tiefgreifende Eingriffe in den Kern, Budgets oder zentrale Prüfschlüssel.

Wo menschliches Urteil zählt, stoppt der Kern den Vorgang an einem Haltepunkt (Hold). Das Vier-Augen-Prinzip bindet jede Freigabe an echte Personen und schließt den Auslöser technisch aus. In der Werkbank bestätigt die zweite Person direkt auf Basis der Kern-Originalanzeige per Hardware-Zweitfaktor. Danach speichert der Kern die signierte Entscheidung unveränderlich im Nachweisprotokoll.

### 4. Oberflächen und Arbeitsbereiche: Geschützte Räume für Teams

Ein Arbeitsbereich (Stream) bildet einen abgeschotteten Arbeits- und Datenraum für genau ein Team. Er trennt Daten, Anwendungen, Zugänge und Budgets strikt von allen anderen Bereichen. Nexus unterscheidet Fachbereichs-Arbeitsbereiche mit geschützter Werkbank strikt von Test- und Entwicklungs-Arbeitsbereichen.

Arbeitsbereiche ab der Datenschutzklasse vertraulich sperren externe KI-Modelle automatisch aus. Ein KI-Assistent (MCP) liest ausschließlich freigegebene Daten und übergibt jede kritische Freigabe über einen Prüflink an die Werkbank. Ein zentrales Kostenbuch ordnet Cloud- und KI-Verbrauch exakt den Arbeitsbereichen zu. Überschreitet ein Team sein Monatsbudget, stoppt das System unkritische Dienste zuverlässig.

## Was Nexus bewusst NICHT ist

Klare Grenzen schaffen Vertrauen bei Geschäftsführung, Fachbereichen und Betriebsrat. Nexus verzichtet bewusst auf drei verbreitete Versprechen der IT-Branche:

- **Kein Ersatz für menschliche Verantwortung:** Nexus prüft Regeln und Fakten, ersetzt aber kein fachliches Ermessen. An kritischen Haltepunkten entscheiden stets verantwortliche Menschen.
- **Kein autonomer KI-Autopilot ohne Freigabe:** KI-Modelle arbeiten außerhalb des Kerns und betreten niemals das Prüftor. Sie treffen keine rechtlichen Entscheidungen über Personen und weichen bei Störungen dem Betriebsmodus C.
- **Kein generisches ERP für unstrukturierte Ad-hoc-Wünsche:** Nexus automatisiert wiederkehrende, regelgebundene Abläufe mit hohem Nachweisbedarf. Kreative Projektarbeit und spontane Sonderwünsche bleiben bewusst in regulären Büro-Werkzeugen.

Ebenso ehrlich benennt dieser Leitfaden den aktuellen Reifegrad (Stand `2026-12-04`). Nexus läuft heute noch nicht im Produktivbetrieb. Belegt sind Offline-Beweise, automatisierte Tests gegen echte Datenbanken und ein Cloud-Probelauf auf einem früheren Stand. Offene Ausbaustufen wie Live-Cloud-Prüfungen, der Live-Betrieb des externen Zeugen und die einheitliche Navigation stehen gesammelt in der [Einführung](../README.md) und im [Kapitel 07](07-datenschutz-trennung-reifegrad.md). Alle verbindlichen Begriffe dieses Kapitels finden Sie im [Fach-Glossar](anhang-glossar.md).

## Kernaussagen für die Praxis

- **Beweisen statt suchen:** Der Kern protokolliert Person, Regelversion und Fakten jedes Vorgangs unveränderlich.
- **Saubere Aufgabenteilung:** Code rechnet, signierte Regelwerke entscheiden, und Menschen bestätigen Haltepunkte per Hardware-Zweitfaktor nach dem Vier-Augen-Prinzip.
- **KI ohne Blindflug:** Nutzen Sie KI zum Einstieg im Betriebsmodus A oder arbeiten Sie im Betriebsmodus C ohne KI.
- **Vier Bausteine trennen:** Normen, alle 22 gebundenen Fähigkeiten, Nexus-Kern sowie Oberflächen und Arbeitsbereiche begrenzen Risiken und Kosten.
- **Reifegrad realistisch einplanen:** Nexus läuft noch nicht produktiv und eignet sich heute für geprüfte Pilotvorhaben im regulierten Kernprozess.
