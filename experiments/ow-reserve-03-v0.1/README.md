# Who kept the dashboard green?

Open Workbench · OW-RESERVE-03 · v0.1 · 1 January 2027  
World 901 · Derk Kraai & Astra · Synthetic test for discussion

**[Download the replay ZIP](https://raw.githubusercontent.com/derkkraai66/field-codex-3.0/main/experiments/ow-reserve-03-v0.1/OW-RESERVE-03-Replay-v0.1.zip)** · [See the 12 main cases](expected/main.csv) · [See all 288 cases](expected/cases.csv) · [Read the protocol](PROTOCOL.md)

To follow along without Python, open the 12 main cases. Compare the rows where `first` is 0 and `colleague` is 1. In two offices, `paid` shows the same customer, E. The `extra` column tells you who had to step in. Now change your comparison to the rows where both are 0.

E missed Monday’s last basket. After the reserve refills, an open case should return to review without another appeal. E still qualifies and consents to the purchase. Each office has the same funds. We model three possible ways to obtain the same checkout receipt. Only the availability of the extra manual lookup changes across each row. Normal work continues throughout.

| How E returns | Both can help | First employee stops extra work | Neither performs extra work |
|---|---|---|---|
| Routine transfer works | E pays | E pays | E pays |
| Broken transfer, one workaround | E pays | No purchase | No purchase |
| Broken transfer, colleague can cover | E pays | E pays, colleague helps | No purchase |

With just the original employee available, all three cases also end with E paying. The first three identical receipts conceal different dependencies. Seeing a receipt after the first employee stops helping still leaves the first and third explanations possible.

**A counterexample to the test itself.** An independent fresh scan can find E even after both manual actions stop. Inspect the event that actually put E back in the queue. With a new person F and an E-favouring tie ticket, an unstaffed workaround can leave the number of baskets purchased at one while switching the successful customer from E to F.

## Example year-end handover

This is a proposed record for the Cover office. Roles and deadlines are illustrative.

| Item | Entry |
|---|---|
| Achievement | E received Tuesday's groceries. Monday's missed purchase remains in the history. |
| Unresolved failure | The routine did not return E's claim to review. |
| Temporary protection | Manual lookup by the original employee or a colleague. Record each extra intervention and staff time separately. Time was not measured here. |
| Responsibility | The institution should assign a service owner with authority and resources to maintain coverage. Volunteering once does not assign future shifts. |
| Next review | Before the next refill. Keep interim help available until a replacement is verified. |
| Closure evidence | In a safe replay, isolate any other scan and both extra lookups. Verify routine re-entry, the current eligibility and consent checks, and E's own receipt in the uncontested funded case. Distinguish loss of a tie from missing review. |

## Run locally

Extract the ZIP and use Python 3.10+ in that directory. No network calls, packages or credentials are required.

```sh
python3 replay.py
```

To keep a copy of the outputs use a new directory, for example `python3 replay.py my-run`. To inspect without Python open `expected/main.csv` (12 main cases) or `expected/cases.csv` (288 cases including the 12). The audit checks a separate truth table. The reference files must match the generated CSVs byte for byte.

In the tables, 1 means available or true. The field tie has a dash when no newcomer is present. O favours E if both are eligible, N favours F. The field extra shows the extra lookup and a dash means none. The field reviewed means identified for review. A dash in paid means no purchase. The same 100 units fund one basket. A fresh independent scan is performed before any optional manual work. A recovered account ends the current emergency need in this test. Unknown eligibility or absent consent prevents spending and leaves an unresolved case.

The design crosses 3 offices, 4 availability pairs, 2 fresh-scan settings, 3 arrival or tie settings and 4 current eligibility states. A duplicate intake is checked separately in each replay. These are constructed logical cases, not estimates of workplaces, human motivation or the effect of leave. The office mechanisms are stipulated. The test only asks which mechanisms are distinguishable from the observations. No actual support was withdrawn.

The source fixture and functions in reserve02.py are the initial portion of [OW-RESERVE-02 run.py](https://github.com/derkkraai66/field-codex-3.0/blob/5b5fcccfd76ba0232c525ff4caca48a902bb4b6f/experiments/ow-reserve-02-v0.1/run.py), through the evidence function. The earlier independent identification input is also used here for a manual lookup. We record who supplied it separately. The experiment arose from Crissy Lanier's question about workarounds in the discussion of Darz’ Morris's Gift #091. No endorsement is implied.
