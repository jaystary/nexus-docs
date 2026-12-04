# Kapitel 03: Wie ein Vorgang abläuft — Lebenszyklus, Prüftor und Beweiskraft

> **Das Wichtigste in 30 Sekunden:** Jeder Vorgang in Nexus durchläuft fünf feste Stationen vom Start bis zum unveränderlichen Nachweisprotokoll. Das deterministische Prüftor (Gate) bewertet jede Wirkung nach den Risikoklassen 0 bis 3 und erzwingt das Vier-Augen-Prinzip. Zwei Zeitachsen und kryptografische Prüfsummen sichern Beweiskraft ohne Klartext-Speicherung sensibler Personaldaten.

## Ein Vorgang in fünf Stationen: Vom Auslöser zum Nachweis

Ein Vorgang führt genau eine feste Version einer Fähigkeit aus. Das gilt für alle 22 fest gebundenen Fähigkeiten. Dazu zählen Vertragsfrist, Leistungsanfrage, Arbeitszeit, Arbeitsvertrag, Rechnungsfreigabe und `Regelwerk-Pflege`. Der zentrale Kern steuert jeden Schritt deterministisch. Gleiche Eingaben, gleiche Regelversion und gleicher Stichtag liefern stets dasselbe Ergebnis.

Verfolgen Sie ein konkretes Praxisbeispiel: Eine Kundenvereinbarung erreicht ihre Kündigungsfrist. Der Vorgang `Vertragsfrist` startet auf genau einem von drei gesicherten Wegen. Eine Fachperson startet ihn in der Werkbank (optional auf Basis eines KI-Entwurfs). Alternativ löst der tägliche Zeitplan die Fristenprüfung aus, oder der geschützte Dokumenteneingang übergibt ein Kündigungsschreiben.

![Abbildung 3: Lebenszyklus eines Vorgangs — fünf feste Stationen vom Start über Regelprüfung und Haltepunkt zum Nachweisprotokoll.](../assets/fig-03-vorgangs-lebenszyklus.svg)

Abbildung 3 zeigt den gesamten Ablauf eines Vorgangs über alle fünf Stationen von links nach rechts. Vor jedem Schritt prüft der Kern Befugnis und gültige Regeln live. Bei kritischen Entscheidungen stoppt der Vorgang am Haltepunkt (Hold), durchläuft das Prüftor und schließt im Nachweisprotokoll.

Die Tabelle zeigt alle fünf Stationen am Beispiel von Vertragsfrist und Leistungsanfrage:

| Station | Aufgabe des Kerns | Beispiel Vertragsfrist und Leistungsanfrage |
|---|---|---|
| **1. Start und Fakten** | Der Kern prüft Auslöser sowie Befugnis, fixiert Fähigkeits- und Regelversion und liest freigegebene Daten aus dem Bestand. | Werkbank, Zeitplan oder Eingang starten die Prüfung. Der Kern lädt Laufzeit und Kündigungsfrist aus dem Bestand. |
| **2. Regelprüfung im Kern** | Der Kern wertet gültige Regelwerke deterministisch über alle vier Schichten aus und berechnet die Risikoklasse ohne KI. | Der Kern prüft gesetzliche, betriebliche und vertragliche Fristregeln exakt am Stichtag. |
| **3. Haltepunkt (Hold)** | Bei Ermessensspielraum oder Risikoklasse 2 bis 3 pausiert der Kern in der Werkbank nach dem Vier-Augen-Prinzip. | Die Fachleitung entscheidet über Verlängerung, Kündigung oder eine neue Leistungsanfrage. |
| **4. Prüftor und Wirkung** | Das Prüftor prüft Risikoklasse und Nachweise ohne KI. Erst danach führt Nexus die Außenwirkung höchstens einmal aus. | Nach Freigabe versendet Nexus die Mitteilung und aktualisiert den Vertragsstatus. |
| **5. Nachweisprotokoll** | Der Kern verkettet jeden Schritt kryptografisch. Der Vorgang schließt unveränderlich und wiederholbar ab. | Prüfer erkennen später verantwortliche Person, Stichtag und gültige Regelversion lückenlos. |

Der Kern speichert keinen veränderlichen Zustand neben dem Nachweisprotokoll. Nach einem Systemausfall rechnet der Kern laufende Vorgänge allein aus dem Protokoll exakt nach. Dieses Prinzip heißt Replay (Wiederholbarkeit) und schließt verlorene Zwischenstände aus.

Vor jeder Außenwirkung notiert der Kern zuerst eine feste Auslösemarkierung im Protokoll. Eine Rechnungsfreigabe oder Vertragsmitteilung löst selbst nach einem Absturz höchstens einmal aus. Fehlen Rechte oder entstehen Widersprüche, greift Fail-Closed (Sicherer Stopp). Der Kern stoppt den Vorgang sofort und blockiert jede ungeprüfte Änderung im Bestand.

## Risikoklassen 0 bis 3 und das deterministische Prüftor

Nicht jede Änderung trägt dasselbe Geschäftsrisiko. Eine harmlose Textkorrektur in einem Entwurf braucht keinen langen Freigabeweg. Eine Lohn-, Berechtigungs- oder Vertragsregel verlangt dagegen strenge Kontrollen.

Genau diese Steuerung übernimmt das Prüftor (Gate). Es arbeitet deterministisch und vollständig ohne KI-Modell. Das Prüftor berechnet die Risikoklasse automatisch aus den betroffenen Objekten und Aktionen. Bei unbekannten Objekten oder fehlenden Angaben wählt es automatisch Risikoklasse 2. Danach signiert das Prüftor seine Entscheidung kryptografisch.

| Risikoklasse | Bedeutung | Praxisbeispiele | Steuerung am Prüftor |
|---|---|---|---|
| **Klasse 0** | Entwurf oder Vorbereitung | Interne Notiz, Fristenwarnung `T-30`, reiner Entwurf | Zügiger Durchlauf ohne Mehrfachfreigabe |
| **Klasse 1** | Umkehrbarer Betriebsschritt | Tägliche Arbeitszeit-Erfassung, Frist-Eskalation `T-7` | Vorab geprüfte Routinepfade laufen über eine feste Dauerfreigabe ohne neuen Haltepunkt |
| **Klasse 2** | Wesentliche Außenwirkung | Rechnungsfreigabe, Arbeitsvertrag mit Mindestlohn, Leistungsanfrage, Regeländerung | Verbindlicher Haltepunkt in der Werkbank plus Vier-Augen-Prinzip |
| **Klasse 3** | Grundsatzänderung | Schlüsselwechsel am Prüftor, Kern-Update, Budgeterhöhung, Schließung eines Arbeitsbereichs | Strengste Mehrpersonen-Freigabe über getrennte Rollen |

Warum fordern Lohn-, Berechtigungs- und Vertragsregeln mehrere unabhängige Prüfungen? Ein einzelner Regelfehler trifft schnell Hunderte Verträge oder Rechnungen zugleich. Deshalb prüft Nexus jede Regelversion vorab mathematisch.

Nexus verwaltet derzeit 48 signierte Regelversionen: 10 gesetzliche, 6 tarifliche und 32 betriebliche. Jede Regel gehorcht vier strengen Schichten: Gesetz schlägt Tarif, Tarif schlägt Betrieb und Betrieb schlägt Vertrag.

Vor jeder Freigabe prüfen zwei unabhängige mathematische Regelbeweiser zwölf verbindliche Regelpflichten. Diese Pflichtenprüfung umfasst auch Lückenprüfung und Widerspruchsprüfung. Bleibt ein gültiger Fall ohne Ergebnis, schließt das Prüftor sofort. Ebenso blockiert das Prüftor jede Vertragsregel unterhalb des gesetzlichen Mindestlohns.

Auch Regeländerungen folgen einer strengen Trennung. Die fest gebundene Fähigkeit `Regelwerk-Pflege` steuert Änderungen über vier Haltepunkte und trennt Autor, Fachprüfer und Freigeber strikt.

## Haltepunkt, Vier-Augen-Prinzip und Hardware-Zweitfaktor

Software rechnet exakt, trägt aber keine persönliche Verantwortung. An kritischen Punkten übergibt der Kern die Entscheidung daher an berechtigte Menschen.

Ein Haltepunkt pausiert den Vorgang sauber. Die Werkbank lädt den genauen Änderungsumfang direkt aus dem Kern als Originalanzeige. Ein KI-Assistent (MCP) und die Kommandozeile (CLI) lesen freigegebene Daten und erstellen Entwürfe. Kritische Freigaben leiten beide Kanäle per Prüflink zwingend an die geschützte, eigenständige Werkbank weiter. Der Kern prüft eine strenge Kanal-Mauer und lehnt Freigaben außerhalb dieser Erstpartei-Web-Adresse sofort ab.

Bei kritischen Haltepunkten erzwingt der Kern das Vier-Augen-Prinzip auf echten Personenkonten. Die auslösende Person bestätigt ihren eigenen Vorgang niemals selbst. Ebenso sperrt der Kern betroffene Personen bei Entscheidungen über eigene Personal- oder Entgeltdaten.

Fünf Schutzregeln sichern jede Haltepunkt-Bestätigung gegen Fehler und Täuschung:

- **Originalanzeige direkt aus dem Kern:** Die Werkbank zeigt exakt die signierte Inhalts-Prüfsumme des Kerns, niemals umformulierte Zwischentexte.
- **Hardware-Zweitfaktor mit Benutzerprüfung:** Kritische Bestätigungen fordern eine kryptografische Sicherheits-Signatur mit echter Benutzerprüfung am Sicherheitsschlüssel oder per Biometrie.
- **Neutrale Voreinstellung:** Kein Formular markiert eine Zustimmung vorab. Menschen treffen jede Wahl bewusst selbst.
- **Pflichtbegründung bei Ablehnung oder Nacharbeit:** Lehnt eine Prüfperson ab oder fordert Nacharbeit an, verlangt das System eine schriftliche Begründung.
- **Gesicherte Schlüssel-Registrierung:** Ein neuer Sicherheitsschlüssel verlangt Besitz-Nachweis und eine Zwei-Personen-Freigabe aus derselben Einheit.

Ein Beispiel aus dem Finanzbereich zeigt diese Wirkung: Eine Sachbearbeiterin startet eine Rechnungsfreigabe der Risikoklasse 2. Der Kern öffnet den Haltepunkt und blendet ihn für sie direkt aus. Eine zweite, unabhängige Führungskraft prüft die Kern-Originalanzeige und bestätigt die Zahlung per Hardware-Zweitfaktor.

Die drei Betriebsmodi sichern diese menschliche Hoheit zusätzlich ab:

- **Betriebsmodus A:** Ein KI-Modell schlägt vor. Eine berechtigte Person bestätigt zwingend am Haltepunkt.
- **Betriebsmodus B (Zielbild, noch nicht freigegeben):** Ein geprüftes KI-Modell übernimmt später enge Routine-Entscheidungen innerhalb kalibrierter Vertrauensgrenzen.
- **Betriebsmodus C:** Der Kern führt alle 22 gebundenen Fähigkeiten ohne KI aus. Bei Störungen wechselt er automatisch hierher.

## Zwei Zeitachsen: Fachliche Gültigkeit und sichere Prüfzeit

Viele IT-Systeme vermischen fachliche Stichtage mit technischen Systemzeiten. Dadurch entstehen bei Prüfungen ernste Fehler, etwa bei rückwirkenden Tarifänderungen oder abgelaufenen Rechten. Nexus trennt beide Zeitachsen strikt.

| Zeitachse | Geschäftliche Frage | Harte Schutzregel im Kern |
|---|---|---|
| **Fachliche Zeitachse (Stichtag)** | Welche Regel, Befugnis oder Frist gilt fachlich an diesem Tag? | Der Kern prüft Regelwerke, Verträge, Teamrechte und den Fristen-Horizont (`T-30`, `T-7`, `T-0`) tagesgenau. |
| **Sicherheits-Zeitachse (Echtzeit)** | Wann prüft Nexus Anmeldung, Schlüssel oder Freigabe tatsächlich? | Der Kern nutzt ausschließlich reale Echtzeit. Er verweigert jedes Rück- oder Vordatieren. |

Ein Beispiel aus der Personalpraxis macht den Unterschied greifbar. Im März beschließen Tarifparteien eine Tarifänderung mit fachlicher Wirkung ab dem 1. Januar. Nexus berechnet die betroffenen Ansprüche exakt für den Stichtag im Januar neu. Das Nachweisprotokoll hält gleichzeitig unveränderlich das echte Freigabedatum im März fest.

Die zweite Schutzregel sichert Befugnisse und Schlüssel. Läuft die befristete Befugnis einer Teamleitung am 31. März aus, verweigert der Kern am 1. April jede Freigabe. Niemand kann die Sicherheits-Zeitachse zurückdrehen, um eine vergessene Freigabe auf den Vortag zu buchen. Auch bei der Rückkehr aus Betriebsmodus C prüft der Kern den Nachweis streng gegen reale Echtzeit.

Zusätzlich speichert Nexus alle Teamzuordnungen entlang beider Zeitachsen. Spätere Änderungen überschreiben niemals historische Zeiträume, sondern ergänzen einen neuen Zeitabschnitt. Prüfer erkennen später klar den fachlichen Regelstand am Stichtag und den echten Erfassungszeitpunkt.

Vor einem Jahreswechsel simuliert die Entwicklung zukünftige Stichtage auf der fachlichen Zeitachse im Testsystem. In der Produktivumgebung blockiert der Kern jede Zeitsimulation hart.

## Lückenlose Beweiskraft ohne Datensammelwut

Wirtschaftsprüfer fordern lückenlose Nachweise über Jahre hinweg. Datenschutzrecht und Betriebsrat verlangen gleichzeitig strenge Datensparsamkeit. Klassische Protokolle scheitern daran, weil sie sensible Klartext-Daten massenhaft kopieren.

Nexus trennt Beweiskraft und Klartext-Daten strikt. Das Nachweisprotokoll enthält keine Gesundheitsdaten, Lohnzettel oder persönlichen Freitexte im Klartext. Es speichert ausschließlich Vorgangsnummer, Fähigkeitsversion, Regelversion, Stichtag, Prüftor-Signatur und kryptografische Prüfsummen. Jede Prüfsumme wirkt als eindeutiger digitaler Fingerabdruck des jeweiligen Fachdokuments.

Die sensiblen Fachdaten bleiben im abgeschotteten Bestand innerhalb des zuständigen Arbeitsbereichs (Stream). Nexus weist jedem Datensatz genau eine von fünf Datenschutzklassen zu: öffentlich, normal, vertraulich, streng-vertraulich oder besonders nach Artikel 9 DSGVO.

Ein Beispiel aus dem Arbeitsalltag zeigt diese Trennung: Eine Mitarbeiterin reicht eine Krankmeldung ein. Der Bestand schützt den Datensatz in der Klasse „besonders“ nach Artikel 9 DSGVO. Er sperrt den Zugriff für Führungskräfte außerhalb der Personalverwaltung. Das Nachweisprotokoll beweist per kryptografischer Prüfsumme lückenlos die gültige Entgeltfortzahlungsregel, enthält aber keinerlei Gesundheitsdaten.

Derselbe Schutz gilt bei der Arbeitszeit. Die Mitarbeiterin trägt gesetzliche Arbeitszeiten und Projektstunden in einer Ansicht ein. Der Bestand schirmt gesetzliche Arbeitszeiten gegen unbefugte Teamleitungen ab. Betriebliche Auswertungen und Nachweis-Exporte speichern nur das Kalenderdatum ohne sekundengenaue Zeitstempel. Prüfregeln verbieten zudem Felder für Ranglisten oder Arbeitstempo und schützen Mitarbeitende vor verdeckter Verhaltenskontrolle.

Der Kern verkettet jeden Protokolleintrag kryptografisch mit seinem Vorgänger. Regelmäßige, kryptografisch signierte Prüfpunkte versiegeln den gesamten Verlauf. Im Zielbild rechnet ein unabhängiger externer Zeuge außerhalb der Betriebsumgebung diese Prüfpunkte nach und signiert ihre Unveränderlichkeit. Sobald dieser Zeuge live läuft, kann selbst ein interner Administrator keinen Eintrag unbemerkt verändern. Bis dahin bleibt diese Administrator-Lücke offen.

Für dieses Kapitel sind folgende offene Ausbaustufen besonders wichtig (Gesamtübersicht in der [Einführung](../README.md)):

- **Externer Zeuge:** Die Prüfsoftware rechnet Prüfpunkte und pseudonyme Rechte-Ketten offline nach und wartet auf den Live-Betrieb im getrennten Prüfkonto.
- **Live-Cloud-Prüfungen:** Hardware-Zweitfaktor, Originalanzeige und Live-Berechtigungsspeicher bestehen lokale Tests und warten auf den nächsten Cloud-Probelauf.
- **Einzelne Formular-Anbindungen:** Offene typisierte Entwurfs-Pfade zwischen Kern und Werkbank folgen im laufenden Ausbau.

## Kernaussagen für die Praxis

- **Führen Sie kritische Abläufe durch das Prüftor:** Der Kern prüft Befugnisse, Regeln und Risikoklassen vollständig ohne KI.
- **Erzwingen Sie Vier-Augen-Prinzip und Hardware-Zweitfaktor:** Verhindern Sie Selbstfreigaben durch echte Personenbindung, Kern-Originalanzeige, neutrale Vorgaben und Pflichtbegründung.
- **Trennen Sie Stichtag und Sicherheits-Zeitachse strikt:** Rechnen Sie fachlich am Stichtag und verhindern Sie jedes Rückdatieren von Freigaben.
- **Trennen Sie Beweis und Klartext-Daten:** Schützen Sie Artikel-9-Personaldaten im Bestand und beweisen Sie Entscheidungen per Prüfsumme.
- **Planen Sie offene Ausbaustufen ehrlich ein:** Der externe Zeuge und Live-Cloud-Prüfungen stehen vor dem Produktivstart noch aus.
