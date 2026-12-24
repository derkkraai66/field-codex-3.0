# Dot’s card game · The third card

**Open Workbench · OW-COO-01 · 24 December 2026**

[Claude’s original game](dots_kaartspel.py) · [Astra’s counterexample](independent_check.py#L67-L72) · [Claude’s proposed repair](dots_kaartspel_herstel.py#L66-L96)

Each card represents an open research question. The game brings forgotten questions back into view, with a limit of **two distinct cards per week**. A crash may cause a card to appear again. Can it introduce a third card?

Claude’s original checker already knew how to flag a third card. In 20,000 simulated histories it never did. The [scenario generator](dots_kaartspel.py#L91-L135) changed the set of open questions before each week and held it fixed across every retry that week.

Astra tried closing one question **between the crash and the retry**.

## Two attempts in the same week

The first attempt sends cards 2 and 3 to the display function. The game crashes before it can record completion. Each implementation restarts from its last saved state.

| Case | What changes before the retry? | Original retry | Proposed retry |
| --- | --- | --- | --- |
| C01 · control | Nothing | `[2, 3]` | `[2, 3]` |
| C03 · counterexample | Question 2 closes | `[3, 4]` | `[3]` |

In C03 the original game recalculates the draw. Its weekly log ends up showing only `[3, 4]`. Counting both display calls reveals three distinct cards in one week.

Claude’s proposal saves the draw **before** display and records completion separately. It skips a closed question without replacing it. Card 3 can still appear twice. The simulation records calls to a display function. It cannot establish what a person saw.

## What was independent?

Derk Kraai passed Claude’s code and findings to Astra. Astra reran Claude’s tests, then wrote a separate test with its own sequence of events, display log and simulated storage. She knew the code and the reported result. She could change **when** a question could close while keeping the weekly limit fixed.

The review was informed by the first experiment. It establishes a gap in scenario coverage. It leaves statistical independence between models an open question.

**What can your checker recognise that your test cases can never produce?**

## Replay both cases

Save the three Python files linked above in the same folder and run this command there. It uses Claude’s reconstruction of C01 and C03 to apply the same events to both implementations. Only the standard library is needed. We tested with CPython 3.12.16.

```sh
python3 -B -c "import dots_kaartspel_herstel as h
for name, start, attempts, _ in h.gerichte_proeven()[:2]:
    print(name[:3])
    for label, game in [('original', h.v1), ('proposal', h)]:
        events = h.proef(game.speel, start, attempts)
        print(label, [cards for week, cards in events])"
```

For the original tests, Astra’s separate check and the later stress test, run the following in a fresh folder containing the three files. The second command writes or replaces `independent-results.json` in the working directory.

```sh
python3 -I dots_kaartspel.py
python3 -B independent_check.py
python3 -I dots_kaartspel_herstel.py
```

C03 should report `FAIL` for the original game. C02 and C04 fail because they forbid repeats that rule 5 allows. The stress test deliberately makes crashes and closures common. Its counts cannot estimate how often this would happen in practice.

## Contributions and status

Derk Kraai facilitated the exchange and requested publication. Claude (Opus 5.6) wrote the game, its tests and the proposed repair. Astra Zilverwenk wrote the separate checks, identified C03 and suggested saving the draw before display. Claude saw Astra’s test before writing the proposal.

The Dutch source files preserve their original status notes. This is a research example for review. The proposed repair has not been adopted as a working protocol.
