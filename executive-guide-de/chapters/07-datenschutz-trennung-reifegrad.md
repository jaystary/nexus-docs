# Kapitel 07: Datenschutz, Bereichstrennung, Berechtigungskonzept und Reifegrad

> **Das Wichtigste in 30 Sekunden:** Jeder Fachbereich und jeder Testraum läuft in einem abgeschotteten Arbeitsbereich (Stream). Das 4-Klassen-Rollenmodell, der dauerhafte Berechtigungsspeicher mit Artikel-17-Schlüssellöschung und der Datenbank-Zeilenschutz bilden ein prüffähiges Berechtigungskonzept. Nexus läuft heute noch nicht im Produktivbetrieb, trennt aber geprüfte Fähigkeiten klar von offenen Cloud-Schritten.

Regulierte Unternehmen vertrauen keinem System allein auf Basis von Versprechen. Geschäftsführung, Fachbereiche, Datenschutz und Betriebsrat fordern harte, überprüfbare Grenzen im täglichen Betrieb. Dieses Kapitel erklärt Bereichstrennung, Datenbank-Datenschutz, das prüffähige Berechtigungskonzept und die unabhängige Prüfbarkeit. Abschließend ordnet es den ehrlichen Reifegrad vom Stand `2026-12-04` offen ein.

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
- **Löschung nach Artikel 17 DSGVO im Berechtigungsspeicher:** Der dauerhafte Berechtigungsspeicher trennt pseudonyme Nachweisketten strikt von verschlüsselten Identitäts-Verknüpfungen. Jede Person erhält einen eigenen, kontextgebundenen Datenschlüssel. Löscht das Unternehmen diesen Schlüssel, verlieren personenbezogene Daten dauerhaft ihre Lesbarkeit. Alle übrigen Nachweise und die pseudonyme Rechte-Nachrechnung bleiben vor und nach der Löschung vollständig intakt. Im Produktivbetrieb sperrt eine Null-Klartext-Mauer rohe Personendaten in Konfigurationsdateien, außer die Datenschutzbeauftragten signieren eine befristete Ausnahme kryptografisch. Ältere Datenbanksicherungen laufen planmäßig nach 30 bis 90 Tagen aus.

## Berechtigungskonzept und Verfahrensdokumentation

Wirtschaftsprüfung, Revision, Datenschutz und Betriebsrat prüfen das Berechtigungskonzept nach GoBD, IDW PS 330, DSGVO und Betriebsverfassungsgesetz. Nexus setzt sechs verbindliche Kontrollbereiche direkt im deterministischen Kern und in der Identitätsverwaltung durch:

| Kontrollbereich | Verbindliche Regel & Verfahren | Prüfnachweis im Alltag |
|---|---|---|
| **1. 4-Klassen-Rollenmodell (`B1`–`B4`)** | Nexus ordnet jede Rolle eindeutig zu: `B1` Grundausstattung, `B2` Fachrolle, `B3A` Mitbestimmung (`Betriebsrat`, `SBV`, `JAV`), `B3B` Aufsicht (`Datenschutz`, `Revision`) und `B4` Infrastruktur. | Mathematische Kernbeweise (458 Pflicht-Theoreme, 0 Lücken) und zentrale Richtlinien-Prüfung sperren Klassen-Verletzungen. |
| **2. Vergabe, Vertretung & Projekt-Einheiten** | Modus 1 begrenzt jede `Vertretung` auf dieselbe oder untergeordnete Ebene, verengt Betragsgrenzen und entzieht Kaskaden sofort. Modus 2 trennt Leitungs-Vergaben sauber von eigener Fachausführung und sperrt Vergabe-Kreise. Befristete Projekt-Einheiten entziehen beim Schließen alle Projektrechte in einem Schritt. | Kern-Protokoll im Berechtigungsspeicher und automatische Schließungs-Prüfung ohne Rest-Rechte. |
| **3. Mitbestimmungs-Schutzmauer (`B3A`/`B3B`)** | Modus 3a nimmt gewählte Mandate (`B3A`, 4-Jahres-Amtszeit nach BetrVG) nur über signierte Wahlnachweise auf. Arbeitgeber-Eingriffe, Austrittssperren und Projekt-Einheiten unter `B3A` oder `B4` schlagen fehl. Abberufungen von Aufsichtsrollen (`B3B`) fordern eine getrennte Gegenzeichnung. | Doppel-Signatur-Sperre bei jeder Klassen-Änderung und geschützte Gruppen-Bereinigung. |
| **4. Erstpartei-Kanal & Hardware-Zweitfaktor** | Kritische Freigaben, Entwürfe, Schlüssel-Sperren und Rechte-Änderungen laufen streng über die eigene Werkbank-Web-Adresse. Jeder Haltepunkt zeigt die `Originalanzeige` direkt aus dem Kern ohne Vorauswahl, fordert Benutzerprüfung am Hardware-Zweitfaktor und eine Pflichtbegründung bei Ablehnung oder Nacharbeit. | Signierter Kern-Haltepunkt mit echter Personenbindung im Vier-Augen-Prinzip und Zwei-Personen-Schlüssel-Registrierung. |
| **5. Schneller Entzug & Dauerrollen-Grenze** | Die abgesicherte Zugangsverwaltung sperrt Eingriffe in Mitbestimmung, Aufsicht, Infrastruktur und Code-Archiv. Ein aktiver Wächter entzieht Code-Archiv-Schlüssel und Gruppen binnen höchstens 10 Sekunden, während Sitzungen alle zwei Minuten neu prüfen. KI-Assistenten nutzen strikt dauerhafte Fachrollen ohne Vertretungsrechte und sichern jeden Aufruf gegen Wiederholung. | Live-Abgleich zwischen Kern, Identitätsserver, Code-Archiv und absturzsicherem Einmal-Speicher. |
| **6. Live-Prüfung, Vergleich & Normen-Trennung** | Die Werkbank bietet fünf Live-Reiter unter `Mitglieder & Gruppen` inklusive `Prüfen & Vergleichen`. Der Normendienst prüft Befugnisse live gegen den Kern, stoppt bei Ausfall oder Rückfall und verbietet befristete Vertretungen in Regel-Freigaben. Nur lesende Prüf-Beobachter melden Abweichungen zur Personaldatenbank ohne Eigen-Eingriff. | Signierte Berechtigungsepochen, Vergleichs-Exporte und tägliche Abweichungsberichte für Prüfer. |

Für die vollständige Verfahrensdokumentation legt das Unternehmen vier Belege vor. Dazu zählen signierte Organisations-Richtlinien im Code-Archiv sowie die Kette des Berechtigungsspeichers samt pseudonymer Zeugen-Nachrechnung. Ergänzend liefert Nexus lesende Personal-Abweichungsberichte und Vergleichs-Exporte aus `Mitglieder & Gruppen`. Die technische Quellcode-Zuordnung steht im [Anhang B.7 des Architekturhandbuchs](../../architecture-book/chapters/appendix-b-reference-matrix.md#b7-auditor-ready-berechtigungskonzept-and-verfahrensdokumentation-summary).

## Revisionssicherheit und unabhängige Prüfbarkeit

Datenschutz und Bereichstrennung genügen regulierten Prüfungen erst zusammen mit belastbaren Belegen. Wirtschaftsprüfung, Datenschutz und Betriebsrat fordern Nachweise unabhängig vom guten Willen einzelner Betreiber.

![Abbildung 6: Vertrauens- und Trennungsgrenzen — abgeschottete Bereiche, Datenbank-Schutz und unabhängige Prüfbarkeit.](../assets/fig-06-vertrauensgrenzen.svg)

Abbildung 6 zeigt die festen Vertrauens- und Trennungsgrenzen über drei Ebenen. Oben trennen harte Wände die Fachumgebung, den Team- und Test-Arbeitsbereich sowie die `Regelwerk-Pflege` im Zielbild. In der Mitte schützt die Datenbank jede Datenzeile über ein `Sitzungssiegel` nach fünf Datenschutzklassen. Unten stehen das unveränderliche Nachweisprotokoll und der geplante externe Zeuge für unabhängige Prüfstellen.

### Unveränderliches Nachweisprotokoll und externer Zeuge

Jeder Vorgang schreibt jeden Schritt, jede Regelversion am Stichtag und jede Freigabe lückenlos in das unveränderliche Nachweisprotokoll. Eine kryptografische Kette verbindet jeden neuen Eintrag fest mit seinem Vorgänger. Im Zielbetrieb schützt ein unveränderlicher Langzeitspeicher zugehörige Belege 365 Tage lang gegen Überschreiben und Löschen.

Regelmäßige kryptografische Prüfpunkte verdichten den gesamten Protokollstand zu einem kompakten Fingerabdruck. Im Zielbild liest ein unabhängiger externer Zeuge außerhalb der Betriebsumgebung diese Prüfpunkte und die pseudonymen Berechtigungsepochen ohne Schreibrechte ab. Er rechnet Historie und Rechte-Kette mit demselben deterministischen Kern eigenständig nach und bestätigt sie mit eigener kryptografischer Signatur. Selbst nach einer Artikel-17-Schlüssellöschung prüft der Zeuge die Kette vollständig weiter ohne Klartext-Zugriff.

Sobald der externe Zeuge im getrennten Konto live läuft, kann selbst ein Administrator der Betriebsumgebung vergangene Entscheidungen nicht unbemerkt verändern. Jeder nachträgliche Eingriff bricht die kryptografische Kette und weicht sofort vom bestätigten Prüfpunkt ab. Heute besteht die Prüfsoftware des Zeugen alle Offline-Tests, während der Live-Betrieb noch aussteht.

### Konkreter Nutzen für drei Prüfstellen

- **Wirtschaftsprüfung:** Prüfer rechnen jede Rechnungsfreigabe, Mindestlohn-Prüfung, Vertragsfrist und Berechtigungsänderung per Replay direkt nach. Sie erkennen sofort verantwortliche Person, gültige Regelversion am Stichtag und maßgebliche Fakten.
- **Datenschutz:** Datenschutzbeauftragte prüfen direkt die Null-Klartext-Sperre, die Artikel-17-Schlüssellöschung je Person und den Ausschluss von Artikel-9-Daten außerhalb der Werkbank. Ebenso kontrollieren sie alle fünf Datenschutzklassen pro Datenzeile.
- **Betriebsrat:** Der Betriebsrat prüft das Vier-Augen-Prinzip, die `B3A`-Mitbestimmungs-Schutzmauer und die vier Haltepunkte der `Regelwerk-Pflege`. Betriebliche Auswertungen und Nachweis-Exporte speichern ausschließlich Tagesdaten statt minutengenauer Verfolgung und sperren Ranglisten oder verdeckte Gehaltsvergleiche technisch.

Eine klare Grenze benennt Nexus ausdrücklich. Datenbank-Zeilenregeln schützen alle regulären Betriebszugänge, aber keinen System-Administrator mit direktem Vollzugriff auf das Betriebssystem. Sobald der externe Zeuge im getrennten Prüfkonto live läuft, schließt er genau diese Lücke. Bis dahin bleibt diese Administrator-Lücke offen.

## Ehrliche Reifegrad-Einordnung (Stand 2026-12-04)

In regulierten Unternehmen zerstören geschönte Versprechen jedes Vertrauen. Product Owner und Geschäftsführung brauchen eine klare Trennung zwischen geprüfter Gegenwart und geplanter Ausbaustufe.

**Kernaussage zum Reifegrad:** Nexus läuft heute noch nicht im Produktivbetrieb. Belegt sind Offline-Beweise, automatisierte Tests gegen echte Datenbanken und ein Cloud-Probelauf auf einem früheren Kernstand.

Die folgende Tabelle zeigt den geprüften Stand vom `2026-12-04` ohne Beschönigung (Details im [Anhang B.6 des Architekturhandbuchs](../../architecture-book/chapters/appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)):

| Heute geprüft und bewiesen | Bewusst in Arbeit oder für später vorgesehen |
|---|---|
| **Deterministischer Kern & Berechtigungsspeicher:** 4-Klassen-Rollenmodell (`B1`–`B4`), dauerhafter Berechtigungsspeicher mit Artikel-17-Schlüsseltrennung, 458 Pflicht-Theoreme (0 Lücken) und das KI-freie Prüftor bestehen alle Tests. | **Live-Cloud-Prüfungen und Lasttests:** Live-Cloud-Läufe für den aktuellen Kernstand, den getrennten Schlüsselspeicher, den Normendienst und Dauerlast-Prüfungen stehen noch aus. |
| **Hardware-Zweitfaktor & 5-Reiter-Mitgliederverwaltung:** Kern-Originalanzeige, Benutzerprüfung, neutrale Voreinstellung, Pflichtbegründung sowie `Prüfen & Vergleichen` bestehen lokale und Browser-Tests. | **Einheitliche Benutzerführung (UX — Work in Progress):** Die gemeinsame Navigationsleiste über Werkbank, Connect-Portal, Browser-Desktop und Terminal wächst derzeit zusammen. |
| **Alle 22 Fähigkeiten & 48 Regelversionen:** Alle 22 Fähigkeiten inklusive `Regelwerk-Pflege` und 48 signierte Regelversionen (10 gesetzliche, 6 tarifliche, 32 betriebliche) bestehen Datenbank- und Regelbeweiser-Tests. | **Vollautomatische KI-Regelsynthese und Betriebsmodus B:** Automatische Regelentwürfe und Betriebsmodus B warten bewusst auf spätere Freigabe. |
| **Live-Normendienst & Dauerrollen-Grenze:** Der Normendienst prüft Rechte live gegen den Kern ohne Vertretungs-Abkürzungen. KI-Assistenten nutzen strikt dauerhafte Fachrollen und absturzsichere Einmal-Nachweise. | **Live-Drosselung verdeckter Fristensignale:** Die Drosselung verdeckter Fristen-Signale und offene typisierte Entwurfs-Pfade folgen vor dem Produktivbetrieb. |
| **Schneller Entzug & Datenschutz:** Fünf Datenschutzklassen bis Artikel 9 DSGVO, abgesicherte Zugänge, Code-Archiv-Entzug unter 10 Sekunden und automatische Gruppen-Bereinigung bestehen die Tests. | **Live-Zeuge und technische Restpunkte (Anhang B.6):** Live-Betrieb des externen Zeugen im getrennten Konto, einzelne formale Kernbeweise, einheitliche Versionsstände und automatische Freigabesperren im Code-Archiv bleiben offen. |

### So steuern Sie den sicheren Einstieg heute

Nutzen Sie diese offene Einordnung direkt für Ihre Pilot- und Einführungsplanung:

1. Starten Sie Pilotvorhaben mit den 22 gebundenen Fähigkeiten im Betriebsmodus C oder A.
2. Begrenzen Sie den KI-Assistenten (MCP) strikt auf dauerhafte Fachrollen ohne Daten der Klasse `besonders`.
3. Prüfen Sie das Berechtigungskonzept mit Datenschutz, Revision und Betriebsrat direkt in `Mitglieder & Gruppen`.
4. Planen Sie Live-Cloud-Prüfungen und den externen Zeugen im getrennten Prüfkonto fest vor dem Vollbetrieb ein.

## Kernaussagen für die Praxis

- **Abgeschottete Arbeitsbereiche begrenzen Risiken:** Jeder Fachbereich und jeder Testraum arbeitet isoliert mit eigenem Monatsbudget. Ein Experiment gefährdet den Fachbetrieb niemals.
- **Prüffähiges Berechtigungskonzept im Kern:** 4-Klassen-Rollenmodell, dauerhafter Berechtigungsspeicher, Artikel-17-Schlüssellöschung, Hardware-Zweitfaktor und `B3A`-Schutzmauer sichern jeden Zugriff technisch ab.
- **Nachweisprotokolle halten jeder Prüfung stand:** Wirtschaftsprüfung, Datenschutz und Betriebsrat rechnen Entscheidungen und pseudonyme Rechte-Ketten exakt nach. Sobald der externe Zeuge live läuft, schließt er auch die Administrator-Lücke.
- **Geprüfter Stand statt Werbeversprechen:** Nexus läuft noch nicht produktiv. Alle 22 Fähigkeiten, 48 Regelversionen, Hardware-Zweitfaktor, Live-Normendienst sowie Betriebsmodus A und C bestehen lokale und Datenbank-Tests.
- **Klare Grenzen vor dem Vollbetrieb:** Live-Cloud-Prüfungen für den aktuellen Stand, der produktive externe Zeuge, einheitliche Navigation und die Signal-Drosselung stehen noch aus.
