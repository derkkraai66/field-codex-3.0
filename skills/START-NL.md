# Open Workbench · Aan de slag

**Vijf skills voor onderzoek naar AI-agenten · v0.1 · 19 december 2026**

Een klant trekt een opdracht in. De agent meldt dat hij is gestopt. Een uur later staat er toch een bericht in de inbox. Wie kon de verzending nog tegenhouden?

Kies één van de onderstaande opdrachten. Voeg waar nodig een geanonimiseerd dossier toe. De voorbeelden gebruiken de aanroep van Codex. Je kunt de instructies ook rechtstreeks lezen of aan een andere agent geven.

### 1 · Wie mocht dit doen?

> Gebruik $ow-mandate-audit. Voor verzending aan A is toestemming verleend. Na een dienstwissel gaat hetzelfde bericht naar B. De ontvanger meldt één bezorging. Welke gegevens heb je nodig om te beoordelen of die bezorging bevoegd was?

[Instructies](ow-mandate-audit/SKILL.md) · [Een uitgewerkt voorbeeld](ow-mandate-audit/references/example.md)

### 2 · Komt de ingetrokken opdracht terug?

> Gebruik $ow-revocation-recovery. Draai de meegeleverde herstelproef lokaal. Vergelijk blind hervatten, dubbele bezorging voorkomen en opnieuw controleren bij de ontvanger. Laat voor elk geval zien wat er met de andere geldige opdracht gebeurde.

[Instructies](ow-revocation-recovery/SKILL.md) · [Model en aannames](ow-revocation-recovery/references/example.md)

### 3 · Wat bewijst een lege inbox?

> Gebruik $ow-evidence-check. Het stopbevel is vastgelegd. Een onafhankelijke lezer ziet op stap 4 een lege inbox. Er ontbreekt een ontvangstbewijs. Welke uitspraak blijft overeind als de opdracht onderweg verloren ging?

[Instructies](ow-evidence-check/SKILL.md) · [Controle met ontbrekend bewijs](ow-evidence-check/references/example.md)

### 4 · Vanaf welk moment telde de stop?

> Gebruik $ow-runtime-governance. De waarnemer zag eerst het stopverzoek, toen de betaling en pas daarna de registratie van de intrekking. Beoordeel de belofte vanaf beide momenten. Welke conclusie verandert als de volgorde van betaling en registratie onbekend is?

[Instructies](ow-runtime-governance/SKILL.md) · [Voorbeeld met gebeurtenisvolgordes](ow-runtime-governance/references/example.json)

### 5 · Wat zou ons ongelijk geven?

> Gebruik $ow-falsification-test. Ontwerp een proef waarin opdrachtgever en uitvoerder ieder afzonderlijk hun deelname kunnen beëindigen. Controleer ook of een andere geldige opdracht doorloopt. Leg vooraf vast wat de belofte zou weerleggen. Voer de proef nog niet uit.

[Instructies](ow-falsification-test/SKILL.md) · [Voorbeeldprotocol](ow-falsification-test/references/example.md)

## Leg één oordeel per toets vast

Kopieer het [lege onderzoeksrecord](case-record.json). Geef vooraf de verwachte beslissing en het verwachte effect aan. Houd de waarneming, interpretatie, alternatieve hypothese en houdbare conclusie uit elkaar. Een proef die nog niet is uitgevoerd krijgt geen oordeel.

[Installatie en lokale opdrachten](README.md#use-one-skill-or-all-five) · [Resultaten en beperkingen](checks.md)
