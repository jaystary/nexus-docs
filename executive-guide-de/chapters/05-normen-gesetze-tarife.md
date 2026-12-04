# Kapitel 05: Gesetze, Tarife und Betriebsvereinbarungen sicher steuern (Normen)

> **Das Wichtigste in 30 Sekunden:** Nexus überführt neue Gesetze, Tarifverträge und Betriebsvereinbarungen über die gebundene `Regelwerk-Pflege` und vier menschliche Haltepunkte in signierte Regelwerke. Der Normendienst prüft Befugnisse live gegen den Kern und sperrt vertretene Rollen für Regel-Freigaben. Verbindliche Entscheidungen im Tagesgeschäft trifft stets allein der Kern aus vollständig signierten Regelpaketen.

## Ausbaustand vorab: Gebundene Normen-Steuerung und Live-Abgleich

Dieses Kapitel trennt geprüften Bestand klar vom offenen Cloud-Betrieb (Stand `2026-12-04`). Alle 48 signierten Regelversionen (10 gesetzliche, 6 tarifliche, 32 betriebliche), die gebundene Fähigkeit `Regelwerk-Pflege` und der Live-Normendienst bestehen alle lokalen und Datenbank-Prüfungen. Die Drosselung verdeckter Fristensignale und der Live-Cloud-Probelauf stehen vor dem Produktivstart noch aus.

## Warum laufende Regeländerungen Unternehmen ausbremsen

Gesetze, Tarifverträge und Betriebsvereinbarungen ändern sich laufend nach eigenen Kalendern. Gesetzgeber erhöhen den Mindestlohn zum Jahreswechsel oder verschärfen Regeln zur täglichen Arbeitszeit. Tarifpartner passen Entgeltgruppen über eine Tarifänderung an einzelnen Standorten an. Gleichzeitig endet eine Vertragsfrist oder Fachbereiche ändern Grenzen für die Rechnungsfreigabe. Geschäftsführung und Product Owner brauchen sofort Klarheit über betroffene Standorte und Verträge.

Herkömmliche Dokumentenordner, Tabellen und ungeprüfte KI-Suchsysteme scheitern an dieser Dynamik. Manuelle Listen übersehen widersprüchliche Stichtage. Eine Textsuche ohne Regellogik ignoriert den Vorrang zwischen Gesetz, Tarif und Vertrag und gefährdet vertrauliche Klauseln.

Nexus ordnet jede Vorgabe eindeutig in vier strenge Schichten ein. Das Gesetz steht oben und verbietet jede Abweichung nach unten. Darunter gelten der Reihe nach Tarif, Betrieb und Vertrag. Heute verwaltet Nexus 48 signierte Regelversionen (Stand `2026-12-04`). Davon sind 10 gesetzliche, 6 tarifliche und 32 betriebliche Regelversionen. Alle verbindlichen Begriffe erklärt das [Fach-Glossar](anhang-glossar.md).

## Vier menschliche Kontrollstufen: Vom PDF-Dokument zur aktiven Regel

In der fest gebundenen `Regelwerk-Pflege` aktiviert weder ein KI-Assistent (MCP) noch eine einzelne Person eine neue Regel allein. Vier Haltepunkte (Hold) trennen **Autor** (Stufe 1), **Fachprüfer** (Stufe 3) und **Freigeber** (Stufe 4) strikt auf drei verschiedene Personen. In Stufe 2 erstellt eine unabhängige Entwurfs-Fachperson den Regelentwurf und durchläuft Doppelbeweis sowie blinde Stichprobe. Der Normendienst prüft jede Rolle live gegen den Kern und sperrt vorübergehende Vertretungen für Regel-Freigaben. Bei mitbestimmungspflichtigen Betriebsvereinbarungen verlangt Nexus in Stufe 3 zusätzlich die verbindliche Gegenzeichnung des Betriebsrats.

![Abbildung 4: Vom neuen Gesetz zur aktiven Regel — vier menschliche Kontrollstufen mit strenger Rollentrennung.](../assets/fig-04-normen-vier-haltepunkte.svg)

Abbildung 4 zeigt den Weg vom neuen PDF-Dokument bis zur aktiven Regel im Kern. Vier menschliche Kontrollstufen trennen Umfangsprüfung, Entwurf, fachliche Prüfung und finale Freigabe strikt nach Rollen. Jeder Haltepunkt sichert sein Ergebnis kryptografisch und blockiert Abkürzungen über den sicheren Stopp (Fail-Closed).

| Kontrollstufe | Verantwortliche Rolle | Verbindliche Prüfung |
|---|---|---|
| **Stufe 1 (Haltepunkt 1)** | Autor (Regelautor, Tarifabteilung, Regelwerk-Steuerung oder Verantwortung) | Prüft Offline-Einlesen, fängt versteckten Text ab und signiert den Geltungsbereich. |
| **Stufe 2 (Haltepunkt 2)** | Unabhängige Entwurfs-Fachperson | Entwirft Regeln, besteht Doppelbeweis sowie blinde Stichprobe mit eingefrorenem Entwurf (Haltepunkt-2b-Blindheit). |
| **Stufe 3 (Haltepunkt 3)** | Fachprüfer (plus Betriebsrat bei Betriebsvereinbarungen) | Prüft Originalstelle, Nachweis und Regeländerung in der Drei-Spalten-Ansicht und unterzeichnet die Freigabe. |
| **Stufe 4 (Haltepunkt 4)** | Freigeber (Geschäftsführung oder Betriebsleitung) | Bestätigt die Aktivierung nach dem Vier-Augen-Prinzip per Hardware-Zweitfaktor in der Werkbank. |

### Stufe 1: Dokument ohne Internet-Abfluss einlesen (Haltepunkt 1)

Gesetze, Tarifverträge und Betriebsvereinbarungen enthalten oft vertrauliche Klauseln und Personendaten. Nexus liest jedes PDF-Dokument deshalb in einem abgeschotteten Offline-Dienst ohne Internetverbindung ein. Kein Absatz verlässt das Unternehmen.

Automatische Schutzprüfungen erkennen versteckten Text, weiße Schrift auf weißem Grund und verborgene Dokumentebenen. Bei jedem Treffer sperrt der Dienst die betroffene Seite sofort für manuelle Prüfung. Der Einlesedienst trennt hochgestellte Fußnoten sauber von Zahlen, damit „200¹“ niemals als „2001“ erscheint. Zudem verbietet er stille Umlaut-Korrekturen, sodass „konnte“ niemals zu „könnte“ kippt.

Gleichzeitig schützt der Dienst persönliche Daten nach der fünfstufigen Datenschutzklasse. Er schwärzt Namen, IBAN und Steuer-ID ohne Ausnahme. Besonders geschützte Daten nach Artikel 9 DSGVO, etwa Gewerkschaftszugehörigkeit, isoliert der Dienst sofort. Am Haltepunkt 1 bestätigt der Autor betroffene Standorte und signiert den Geltungsbereich.

### Stufe 2: Regelentwurf, Doppelbeweis und blinde Stichprobe (Haltepunkt 2)

In Stufe 2 verfasst eine unabhängige Entwurfs-Fachperson den strukturierten Entwurf für das geänderte Regelwerk. Sie arbeitet ohne KI im Betriebsmodus C oder nutzt begrenzte Entwurfshilfen im abgeschotteten Arbeitsbereich (Stream). Vertrauliche Tarifentwürfe laufen dabei vollständig ohne externe KI-Modelle.

Danach prüfen zwei unabhängige mathematische Regelbeweiser den Entwurf in der automatischen Pflichtenprüfung. Beide Beweiser kontrollieren zwölf verbindliche Regelpflichten. Die Lückenprüfung beweist vollständige Abdeckung ohne unbeantwortete Geschäftsfälle im definierten Fallraum. Die Widerspruchsprüfung deckt gegenläufige Regeln und Verstöße gegen die Schicht-Rangfolge auf. Weitere Prüfungen schließen Rechenfehler, tote Regeln und Lücken zwischen Stichtagen aus. Nur bei voller Einigkeit beider Beweiser und null offenen Punkten öffnet das Prüftor (Gate) den nächsten Schritt.

Innerhalb von Haltepunkt 2 testet die blinde Stichprobe den Entwurf zusätzlich gegen ein Drittel verdeckter Praxisfälle. Kein KI-Modell und kein Autor kennt diese kryptografisch versiegelten Fälle vorab. Scheitert ein automatisch unterstützter Entwurf an einem einzigen Fall, stoppt Nexus automatische Entwürfe für diesen Bereich dauerhaft. Das System verlangt dann eine rein menschliche Erstellung sowie eine zusätzliche Prüfperson in Stufe 3.

### Stufe 3: Fachliche und juristische Freigabe (Haltepunkt 3)

In Stufe 3 übernimmt ein unabhängiger Fachprüfer die fachliche oder juristische Verantwortung. Die Werkbank zeigt eine klare Drei-Spalten-Ansicht ohne technischen Ballast. Spalte eins zeigt die Originalstelle im PDF-Dokument samt Seitenmarkierung und hochauflösendem Bildausschnitt. Spalte zwei dokumentiert den lückenlosen Herkunftsnachweis sowie das Ergebnis der doppelten Pflichtenprüfung. Spalte drei zeigt die konkrete Regeländerung in Geschäftseinheiten wie Euro, Stunden oder Tagen.

Bei einer Tarifänderung vergleicht die Tarifabteilung so direkt den neuen Tabellenwert mit der geänderten Entgeltregel. Betrifft eine Änderung eine mitbestimmungspflichtige Betriebsvereinbarung der Schicht Betrieb, verlangt Haltepunkt 3 zwingend die Gegenzeichnung des Betriebsrats.

### Stufe 4: Finale Vier-Augen-Freigabe in der Werkbank (Haltepunkt 4)

Die finale Aktivierung gehört als Vorgang der Risikoklasse 2 ausschließlich zur Leitungsebene. Geschäftsführung oder Betriebsleitung prüfen als Freigeber das Nachweispaket und aktivieren die neue Regelversion. Das Vier-Augen-Prinzip schließt Autor, Entwurfsteam und Fachprüfer früherer Stufen technisch aus. Das Verfahren trennt auch den Betriebsrat von dieser Schlussfreigabe, damit Mitbestimmung und Unternehmensleitung sauber auseinanderfallen.

Die Bestätigung gelingt ausschließlich in der geschützten Werkbank auf eigener Vertrauensebene. Ein KI-Assistent (MCP) startet diese Freigabe niemals. Vor der Aktivierung prüft der Kern Zeitmarke, vollständige Regelkette und den Vorrang geltender Tarifverträge. Die `Regelwerk-Pflege` ergänzt zudem nur neue Versionen mit höherer Nummer und ändert niemals ihre eigenen Leitplanken.

## Normen-Linse und Fristen-Horizont: Klarheit ohne Datenverrat

Nach der Freigabe brauchen Fachbereiche sofortige Orientierung für Standorte und Verträge. Die `Normen-Linse` bietet diese geschützte Lese-Ansicht in der Werkbank. Product Owner, Personal- oder Rechtsabteilung wählen Standort, Vertrag und Stichtag aus. Die Ansicht zeigt alle wirksamen Regeln aus den 48 signierten Regelversionen über den Live-Normendienst.

Der Normendienst fragt aktuelle Berechtigungen direkt vom Kern ab und prüft den fortlaufenden Berechtigungsstand bei jeder Anfrage. Fällt der Kern aus oder meldet ein System einen älteren Stand, stoppt der Normendienst sofort (Fail-Closed). Zudem verbietet Nexus für zentrale Regel-Rollen jede Ausübung über befristete Vertretungen und prüft Rollentrennung über feste und vorübergehende Rollen gemeinsam.

Große Vertragsbestände bündelt Nexus in 12 bis 200 Vertragsgruppen statt in zehntausenden Einzelprüfungen. Bei Standortwechsel oder Tarifänderung ordnet Nexus die betroffene Gruppe neu zu. Verträge mit Besitzstand behalten ihre Regelversion ganz ohne massenhaftes Umschreiben.

### Vertrauliche Regeln schützen ohne falsche Sicherheit

Ein Praxisbeispiel zeigt die Gefahr einfacher Zugriffsfilter bei vertraulichen Tarifverträgen. Ein geschützter Tarif setzt 4.600 Euro als Untergrenze fest, während ein sichtbarer Vertrag 4.450 Euro zahlt. Wertet eine normale Ansicht nur sichtbare Zeilen aus, meldet sie fälschlich „konform“ und verdeckt einen Verstoß. Meldet sie pauschal „nicht konform“, probiert ein Unbefugter Beträge durch und errät die geheime Tarifgrenze.

Nexus löst beide Probleme über einen geschützten Konflikthinweis in der `Normen-Linse`. Trifft eine Anfrage auf eine verdeckte Regel, verbirgt die Ansicht alle vertraulichen Texte, Zahlen und Zähler. Sie zeigt weder „konform“ noch „nicht konform“, sondern verweist neutral auf eine Fachprüfung durch die zuständige Tarifabteilung. Denselben Schutz aktiviert die `Normen-Linse` sofort bei besonders geschützten Daten nach Artikel 9 DSGVO.

### Fristen-Horizont: Frühwarnung über T-30, T-7 und T-0

Viele Regelpflichten greifen an festen Stichtagen ohne Dokumentänderung. Ein höherer Mindestlohn gilt ab Januar, eine Vertragsfrist endet oder ein kryptografischer Schlüssel läuft aus. Der Fristen-Horizont prüft Stichtage täglich im reinen Lesebetrieb, ohne Daten im Bestand zu ändern. Er trennt die fachliche Zeitachse für Gesetze und Verträge strikt von der Sicherheits-Zeitachse für Schlüssel.

| Warnstufe | Zeitraum vor Stichtag | Risikoklasse und Wirkung | Praxisbeispiel |
|---|---|---|---|
| **`T-30`** | 8 bis 30 Tage vorher | Risikoklasse 0: Öffnet beratenden Haltepunkt als frühen Planungshinweis. | Neue Arbeitszeit- oder Mindestlohn-Regel. |
| **`T-7`** | 1 bis 7 Tage vorher | Risikoklasse 1: Eskaliert an die zuständige Prüftor-Verantwortung. | Ablauf einer Vertragsfrist ohne Entscheidung. |
| **`T-0`** | Am Stichtag | Steuert geordnete Umstellung oder blockiert Wirkungen am Prüftor. | Start einer Tarifänderung oder neuer Grenzen der Rechnungsfreigabe. |

Auch der Fristen-Horizont verhindert systematisches Ausforschen vertraulicher Bereiche. Interaktive Suchläufe blenden unzugängliche Regeln aus und blockieren fremde Prüfanfragen. Im Zielbild begrenzen geplante Läufe verdeckte Signale auf vier Prüfimpulse pro Person und Tag. Bis zur Klärung stoppt das Prüftor betroffene Änderungen im sicheren Stopp. Im heutigen Teststand läuft dieses Signal noch ungedrosselt, bis der modulare Ausbau abgeschlossen ist.

## Wichtige Sicherheitsmauer: Orientierung getrennt von verbindlicher Entscheidung

Eine harte Sicherheitsmauer trennt jede Normen-Ansicht von operativen Entscheidungen. `Normen-Linse` und `Regelspeicher` dienen ausschließlich der Orientierung, Folgenabschätzung und Pflege. Eine technische Sperre auf allen acht Suchtabellen verbietet dem Kern jeden direkten Zugriff im Tagesgeschäft.

Eine Suchansicht filtert Einträge stets nach der persönlichen Befugnis des Betrachters. Fehlt einer Sachbearbeiterin das Leserecht für einen Standort-Tarif, blendet die Suche diese Vorgabe aus. Rechnet ein operatives System auf dieser gefilterten Ansicht, verletzt es unbemerkt den gültigen Tarifvertrag.

Deshalb lädt der Kern für das Tagesgeschäft stets vollständige, ungefilterte und kryptografisch signierte Regelpakete. Bei Arbeitszeit, Mindestlohn, Vertragsfrist und Rechnungsfreigabe wertet der Kern alle vier Schichten lückenlos aus. Selbst im Betriebsmodus C ohne KI erzeugt er deterministisch dasselbe Ergebnis. Jede Entscheidung schreibt der Kern fälschungssicher in das unveränderliche Nachweisprotokoll. Vertrauliche Details schützt der Kern erst an der Ausgabegrenze.

## Ehrlicher Ausbaustand und Praxisschritte für den Start

Nexus trennt geprüfte Fähigkeiten transparent von offenen Ausbaustufen (Stand `2026-12-04`). Im geprüften Kern laufen alle 22 gebundenen Fähigkeiten inklusive `Regelwerk-Pflege` über alle 48 signierten Regelversionen (10 gesetzliche, 6 tarifliche, 32 betriebliche). Die Betriebsmodi A und C, der Live-Normendienst, der Hardware-Zweitfaktor sowie das Prüftor für Risikoklassen 0 bis 3 bestehen alle Tests. Betriebsmodus B bleibt ein Zielbild.

Für dieses Kapitel sind folgende offene Ausbaustufen wesentlich (Gesamtübersicht in der [Einführung](../README.md)):

- **Cloud-Live-Betrieb des Normendienstes:** `Regelwerk-Pflege`, `Normen-Linse` und der Live-Berechtigungsabgleich bestehen alle lokalen und Datenbank-Tests und warten auf den Live-Cloud-Probelauf.
- **Produktive Warnzustellung:** Die Live-Drosselung verdeckter Signale beim Fristen-Horizont folgt vor dem Produktivstart.

Bereiten Sie den sicheren Normen-Betrieb mit vier klaren Schritten vor:

1. Legen Sie pro Regelwerk drei getrennte, nicht vertretbare Rollen fest: Autor, Fachprüfer und Freigeber.
2. Markieren Sie mitbestimmungspflichtige Betriebsvereinbarungen verbindlich für die Gegenzeichnung des Betriebsrats in Stufe 3.
3. Prüfen Sie Frühwarnungen des Fristen-Horizonts ab `T-30` gemeinsam mit Fachbereich, Recht und Personalabteilung.
4. Trennen Sie vertrauliche Tarif- und Vertragsdokumente konsequent von externen KI-Chat-Werkzeugen.

## Kernaussagen für die Praxis

- **Vier Schichten schaffen Klarheit:** Das Gesetz schlägt Tarif, Tarif schlägt Betrieb und Betrieb schlägt den Vertrag ohne Ausnahmen.
- **Vier Haltepunkte erzwingen Kontrolle:** Autor, Fachprüfer, Freigeber und der Betriebsrat bei Betriebsvereinbarungen prüfen jedes Regelwerk ohne Vertretungs-Abkürzungen.
- **Offline-Einlesen und Doppelbeweis schützen:** Versteckter Text, Personendaten, Regellücken, Haltepunkt-2b-Blindheit und Widersprüche stoppen fehlerhafte Entwürfe automatisch.
- **Normen-Linse und Fristen-Horizont wahren Vertraulichkeit:** Der Live-Normendienst prüft Rechte direkt gegen den Kern und schützt Tarifgrenzen ohne Datenverrat.
- **Sicherheitsmauer schützt das Tagesgeschäft:** `Normen-Linse` und `Regelspeicher` dienen der Orientierung, während allein der Kern aus signierten Regelpaketen verbindlich entscheidet.
