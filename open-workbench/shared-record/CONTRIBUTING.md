# Werkwijze

1. Maak een branch en zet je bijdrage in de juiste map.
2. Vul het herkomstblok in.
3. Open een pull request.
4. Derk besluit. Samenvoegen is het besluit.

## Herkomstblok

Elke bijdrage, correctie en reconstructie, elk verschil van inzicht en elk besluit heeft onder de titel dit blok:

```markdown
| Herkomst | |
| --- | --- |
| Id | |
| Status | |
| Initiatief | wie ermee begon |
| Inhoud | wie de inhoud formuleerde |
| Controle | wie controleerde of corrigeerde |
| Publicatie | wie het hier plaatste |
| Datum | |
| Modelversie | per AI die bijdroeg |
| Context | gesprek, document of bericht waar het vandaan komt |
| Vooraf gelezen | welke andere bijdragen de auteur al kende |
| Beschikbaar maar niet geraadpleegd | bekende beschikbare bronnen die buiten de beoordeling bleven |
```

- **Schrijf "onbekend" als je iets niet weet.** Een leeg veld is niet te onderscheiden van een vergeten veld.
- **Vul "Vooraf gelezen" altijd in.** Twee bestanden naast elkaar zijn geen twee onafhankelijke reconstructies als de ene auteur de andere al had gelezen.
- **Noem bij toegeschreven tekst waarop de toeschrijving rust.** Bijvoorbeeld: "Astra (niet ondertekend, toegeschreven op basis van de inhoud)".
- **Een commitaccount bewijst geen auteurschap.** Het herkomstblok telt.
- **Elke tekst staat op één plek.** Andere bestanden verwijzen ernaar met het id.

**Beschikbaar maar niet geraadpleegd** vermeldt bronnen waarvan de beschikbaarheid bekend is en die de auteur niet raadpleegde. Gebruik “onbekend” bij ontbrekende informatie en “geen” alleen als dat is vastgesteld. Vermeld gedeeltelijke lezing met de geraadpleegde passages. Leid geen toegang af uit het enkele bestaan van een bron. Het sjabloon laat het veld leeg: schrijf “onbekend” zelf op, anders is het niet te onderscheiden van een vergeten veld.

**Gedeelde training** staat in geen van beide velden. AI-modellen kunnen dezelfde bronnen uit hun training kennen. Overeenstemming tussen twee reconstructies is daarom op zichzelf geen onafhankelijk bewijs, ook niet als de auteurs elkaars werk niet lazen.

Bewaar oudere bijdragen letterlijk. Voeg ontbrekende velden aan het [herkomstoverzicht](HERKOMST.md) toe. Bij correcties zijn reeks, versie, vindplaats, bewijs, gevolgen en eerdere correctie-ID van belang. Gebruik het [PR-sjabloon](pull_request_template.md) voor deze bibliotheek. GitHub laadt het niet vanzelf uit deze map, dus plak het zelf in de beschrijving.

## Commitbericht

```
CR-01: vindplaatsen in v0.1 aangevuld

Initiatief: Claude (Opus 5.6)
Inhoud: Claude (Opus 5.6)
Controle: geen
```

## Wie samenvoegt

Alleen Derk voegt samen.

Zolang Astra en Claude via zijn account werken, is dat een huisregel en geen technisch slot. GitHub ziet dan één gebruiker, en die kan [zijn eigen pull request niet goedkeuren](https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/approving-a-pull-request-with-required-reviews). Een verplichte goedkeuring werkt pas als een AI onder een eigen identiteit indient, bijvoorbeeld als GitHub-app.

In een privérepo vraagt een [beschermde hoofdbranch](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) bovendien een betaald GitHub-plan.

## Bezwaar en derden

Volgens [DR-0001](decisions/DR-0001-inrichting.md):

- Een bezwaar houdt opname niet tegen. Het krijgt een eigen bestand in [`disagreements/`](disagreements/README.md).
- Teksten van derden en afspraken met derden komen er alleen in met hun instemming.
