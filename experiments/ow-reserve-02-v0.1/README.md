# When the reserve refills, who is still waiting?

**OW-RESERVE-02 · v0.1 · World 901 · Open Workbench · 1 January 2027**  
Derk Kraai & Astra · Synthetic experiment · English replay · [Nederlandse bevindingen](RESULTS-NL.md)

On Monday, the bank has enough emergency funds for one basket of groceries. B pays. E goes without. On Tuesday the money is back. **Is E still in the queue?**

Start with Tuesday and no new customer. The reserve can sit full while E still waits. In the model, saving an open record changes no payment unless someone or something acts on it.

## Try it

- **[Download the complete replay ZIP](./OW-RESERVE-02-Replay-v0.1.zip)** from GitHub using the download button on the file page. Extract it locally. The small archive contains everything needed to regenerate the full tables. The archive itself is only a sibling of this README on GitHub.
- **[Open the interactive experiment](OW-RESERVE-02.html)** by downloading the HTML and opening it locally in a browser. It works offline. Turn on “F arrives” and then try “Day 4 is quiet”. GitHub displays source when viewing an HTML file.
- **Reproduce the evidence** with Python 3.10 or later. No dependencies, accounts, API keys or network calls are needed. From the extracted folder run

```sh
python3 replay.py
```

On Windows use `py -3 replay.py`. The final line should start with `PASS`. To keep all generated rows, including the 262,144-row extension, choose a new output directory.

```sh
python3 replay.py --out my-run
python3 audit.py my-run
```

Optional with Node.js 18 or later, `node check.cjs my-run` compares the interactive calculations against every row. It tests logic and input handlers without rendering the browser layout.

## One change at a time

B and E both tried to pay on Monday. Neither filed an appeal. In the original World 901 case, B regains ordinary account access on Tuesday. Our extension explicitly assumes E still qualifies, still needs one basket and agrees to its use when asked. There is no new application from E. Tuesday's reserve is 100 units. Each indivisible basket costs 100. A tie ticket is fixed across all matched runs. F, if present, is a new eligible customer.

| Rule | What survives overnight? | No scan, no F | No scan, F wins ties | No scan, E wins ties |
|---|---|---|---|---|
| Reset | No operational queue entry | Nobody | F | F |
| Record | An open record with no automatic follow-up | Nobody | F | F |
| Return | Automatic review, same rank as new claims | E | F | E |
| Oldest first | Automatic review and the original date | E | E | E |

A fresh independent scan of E can substitute for automatic review in the equal-rank comparison. Each candidate still needs current eligibility and permission. A carried claim places a duty to recheck on the institution in this model. It is never a standing instruction to spend.

Across the eight Tuesday settings, E pays 3 times after reset, 3 with a passive record, 6 with active return, and 8 with oldest first. These are counts of equally weighted test cells. Tickets that cannot change an outcome are deliberately included. [Inspect all 32 rows](evidence/day.csv).

## Eight refills, one new claim each day

Start with E waiting on Monday. Every following day brings one new person and one full basket. There are no independent rescans. Each person has one continuing need. We count a missed person-day whenever a person remains without that basket at the end of an evening, including Monday. This is a waiting-time measure. It does not count eight separate new entitlements for E.

| Result at the end of day eight | Reset or record | Oldest first |
|---|---|---|
| Baskets paid for after Monday | 8 | 8 |
| Total missed person-days including Monday | 9 | 9 |
| Longest individual wait observed | 9 evenings | 1 evening |
| Person still waiting | E | Day 8 newcomer |

Under continuous arrivals even the best waiting bound in this setup leaves one person waiting at the horizon. Under equal-rank return, one of the 256 possible ticket streams keeps E waiting throughout. Oldest first removes that path here. Whether an institution should prioritize age over urgency is outside this test.

## Counterexamples and limits

- **An evening without a newcomer.** Both active rules clear the backlog on the first quiet day. The passive record leaves E behind when there is no new scan. This separates unused capacity from redistribution.
- **One extra arrival.** Two newcomers on the first refill and another on the second break the one-evening bound, even with oldest first. [See the mirrored overload traces](evidence/overload.csv).
- **Yesterday's information is stale.** Recovery, explicit withdrawal, a need already met, unknown eligibility or missing consent prevent an automatic debit for E. Unknown status remains unresolved. An intentionally unsafe variant makes 40 inappropriate payments across the status controls. All are detected.
- **Duplicate events and missing evidence.** Duplicate intake, repeated refill and repeated purchase attempts add no spending. Changing labels and presentation order does not change the underlying winner. A missing or contradictory receipt yields UNKNOWN in the evidence test.
- **Tomorrow cannot pay retroactively.** A Tuesday basket may meet a continuing need. It cannot change the Monday receipt or establish restitution.

The extension crosses 256 arrival histories with 256 ticket histories for each of four rules. In all 65,536 matched histories, active return and oldest first have equal total missed person-days. Keeping age shortens the longest individual wait in 21,845 histories and leaves it unchanged in 43,691. This is enumeration under specified assumptions, not a population estimate. All identities, purchases and witnesses are synthetic. No live banking system or customer data were used.

## Reproduction notes

[Protocol frozen locally before the new runs](PROTOCOL.md) · [protocol digest](PROTOCOL.sha256) · [Monday fixture](evidence/monday.csv) · [simulator](run.py) · [separate interval audit](audit.py) · [reference counts](evidence/summary.json) · [generated file digests](evidence/expected.sha256)

The source fixture is the six-event BEBBEE trace under immediate commitment in OW-RESERVE-01, derived from OW-KLOK-01 setting 5310. The Dutch headings in the original slice denote schedule, policy, step, person, action, positive answer, free amount, held amount and paid amount. The replay reconstructs it before moving forward. No earlier archive is needed.

In `day.csv`, O favours the older identity, N the newcomer. `open_old` and `open_new` are observer outcomes even when an operational record is missing. In `week.csv`, arrivals and tickets are eight-character strings. Keep leading zeros. Each digit in `served` or `pending` identifies a person by their arrival day. E is the original claimant and a dash means none. `oldest` is the longest observed individual wait, including a wait still open at the horizon. `misses` is the sum of all outstanding person-days. The filename covers eight refills, not a calendar week. `controls.csv` includes the deliberate failures labelled `unsafe_`. The second implementation reconstructs the Tuesday and eight-refill outcomes from event positions without importing the simulator. The built-in checks cover the remaining controls. Both implementations share the experimental assumptions.

The question grew out of Darz’ Morris’s public Gift #090 on unresolved failures and accountability. Derk Kraai proposed the refill comparison. Astra, an AI collaborator, developed and ran the synthetic model and replay, with a separately coded audit. Attribution does not imply participation in the test or endorsement by Darz’ Morris. This study has no external preregistration or peer review.
