# How old is my yes?

**OW-SAMEN-03 · Open Workbench · v0.1 · 2 January 2027**  
Derk Kraai & Astra · Deterministic simulation with fictional adult participants

Noor and Bo both want to keep working together. Noor has enough credits to fund three of their next five sessions. What happens when she values a session highly and still says no to paying for it today?

[Download the English interactive](https://raw.githubusercontent.com/derkkraai66/field-codex-3.0/main/experiments/ow-samen-03-v0.1/replay.html) · [Download the full replay](https://raw.githubusercontent.com/derkkraai66/field-codex-3.0/main/experiments/ow-samen-03-v0.1/OW-SAMEN-03-Replay-v0.1.zip) · [Nederlands](Bevindingen.md) · [Nederlandse kijkproef](https://raw.githubusercontent.com/derkkraai66/field-codex-3.0/main/experiments/ow-samen-03-v0.1/kijk.html)

Save the HTML file and open it locally in your browser. Both language versions work offline. If the link shows the source, download the file or extract the ZIP and open **replay.html**.

## A five-day counterexample

The agreement gives permission for one payment at a time. Both people want to continue. Noor starts with six credits. A session costs two. In the first example, treating a high valuation as permission predicts four of her five answers correctly.

| Day | Value to Noor | Permission to pay | Current permission | Act on high value |
|---|---:|---|---|---|
| 1 | 3 | Yes | Paid | Paid |
| 2 | 1 | No | Pause | Pause |
| 3 | 3 | No | Pause | **Charged despite refusal** |
| 4 | 3 | Yes | Paid | Paid |
| 5 | 3 | Yes | Paid | **No credits left** |

Both ledgers close at zero after three payments. The day-three error also prevents Noor from acting on her day-five yes.

Try changing only the value on day three. Then restore it and change only her answer. Increase the budget to see which consequences disappear and which remain.

## The question we took to the workbench

Misty Mae Durfee and Monte White, [The Law of Choice & Consequence](https://doi.org/10.5281/zenodo.25898425), v1.0, pp. 44–45 and 56, discuss voluntary interdependence and ask readers to challenge the assumptions. We explore one part of that question. Can a system tell whether someone still authorizes a particular contribution from the value they place on continuing the relationship?

This is our model and interpretation. The synthetic choices and results are ours.

## Two separate comparisons

**When does a change in value change the best plan?** Each day has a value of 1, 2 or 3 relative to working alone, before deducting the contribution. Unspent credits retain their value. We enumerate all 26 affordable subsets and keep every tie. At a fixed price of two, compare all 1,215 pairs of schedules differing in just one day's value. In 360 pairs no single plan stays optimal for both. In 855 at least one plan does. This is a hindsight calculation with a stipulated scoring rule. It never issues a payment instruction.

**Which payments would each rule make?** Cross all 243 valuation sequences with all 243 reply sequences. Each day the reply is yes, no or no answer. The four rules receive identical inputs and identical starting budgets. The table counts events across 59,049 five-day sequences per rule.

| Rule | Payments | Despite no | Without an answer | Later authorized payments displaced |
|---|---:|---:|---:|---:|
| Current yes only | 95,499 | 0 | 0 | 0 |
| Value of 3 | 95,499 | 31,833 | 31,833 | 2,646 |
| Keep using the first yes | 140,211 | 29,646 | 29,646 | 14,580 |
| Wants to stay, therefore pays | 177,147 | 59,049 | 59,049 | 36,450 |

The first two totals match by construction because the input grid is balanced. A later payment counts as displaced only when the current-yes rule could still pay for that day and the other rule had exhausted its budget after at least one unauthorized charge.

## Try to break it

- **Hold the wish to continue constant.** Change the valuation and the reply separately. They can diverge in either direction.
- **Fund a session another way.** Bo offers a separate, one-day contribution. Noor can decline payment and still participate. Bo bears the cost.
- **Keep access open.** Compare a pause with a rule that excludes Noor after her first refusal. In both cases she retains her own copy.
- **Make the predictor better.** In an exploratory follow-up, high value matches permission four days out of five. Each of two overlapping blocks has 1,215 sequences. In each, 33 later yeses are displaced. The blocks must not be added together.
- **Keep the record identical.** A freely given yes and a yes given under assumed pressure can produce identical records. In this model, the record alone cannot distinguish them.

These are logical tests with constructed inputs, not rates of human behaviour. No minors, real transactions or live services were involved. The one-session authorization is an assumption. A freely chosen recurring mandate would need its own scope, expiry and withdrawal tests.

## Reproduce

Extract the ZIP, enter the folder and run with Python 3.10 or later.

```sh
python3 replay.py
```

The standard library is sufficient. With Node.js 18 or later the replay also checks the interface calculations. The second implementation reads the same specification. It checks consistency, with no claim of external empirical validation.

| Evidence | Files |
|---|---|
| Original locally fixed design in Dutch | [Protocol](PROTOCOL.md) · [Hashes](VOORAF.sha256) · [Four synthetic rows from OW-SAMEN-02](bron02.csv) |
| Computation | [Model](proef.py) · [Separate checker](check.py) · [Controls](controle03.py) |
| Main results | [Totals](totalen.json) · [Optimal plans](voorkeur.csv) · [Single changes](wissels.csv) · [Examples](getuigen.csv) |
| Sensitivity analysis | [Later design](AANVULLING.md) · [Results](gevoeligheid.json) · [Cases](vier_van_vijf.csv) |
| Verification | [Audit](audit.txt) · [File manifest](SHA256SUMS) · [Dutch guide](README-NL.md) |

The full payment table is in the ZIP as **uitvoering.csv**. Read the five-character sequences as text. J means yes, N means no and ? means no answer. Each 1 in an output string marks a payment on that day.

The protocol preserves its original private preparation status. This public edition adds an English guide and interactive, updates the release labels and clarifies the default budget. The design, input rows, model and measured outcomes are unchanged.

**Question for reviewers** — If the same yes appears in both records, what would you need to observe about the consequences of saying no?
