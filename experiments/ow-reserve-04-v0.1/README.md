# Who has two hours?

Open Workbench · OW-RESERVE-04 · World 901 · v0.1 · 1 January 2027  
Derk Kraai & Astra · Synthetic scheduling exercise

Two people each have one hour free. Can they meet for an hour today?

**[Download the replay ZIP](https://raw.githubusercontent.com/derkkraai66/field-codex-3.0/main/experiments/ow-reserve-04-v0.1/OW-RESERVE-04-Replay-v0.1.zip)** · [See the 21 decisions](cases.csv) · [Read the original design in Dutch](PROTOCOL-NL.md)

Extract the ZIP and open **replay.html** in a browser. It works offline. Choose **Pair work**, then switch between **Parallel** and **Staggered**. Only B’s schedule changes. The number of free hours stays the same for each person. Watch what happens to the booking.

## How we got here

Crissy Lanier asked how to count the hours people spend quietly correcting upstream errors, in the discussion of Darz’ Morris’s Gift #092. This exercise uses her example of two hours in an eight-hour day as an assumption. Neither participant is being studied or presented as endorsing our model.

In [the previous checkout simulation](https://github.com/derkkraai66/field-codex-3.0/tree/87a71658dd61ca1f5ee3ee3cabce645872a13a14/experiments/ow-reserve-03-v0.1) a colleague could keep the customer’s receipt unchanged by picking up an extra lookup. We counted actions there. Here we add a second eight-hour schedule and explicit time constraints. All times and roles are invented.

## One day, one existing customer, three alternative requests

A and B each have six hours of existing duties before 15:00. They have two hours each left until 17:00. Customer E’s grocery case still qualifies and has funding and consent. There is no competing customer or extra scan. A broken transfer requires two separate one-hour checks. Either person can do either check. Both checks can run at once with different staff. A working transfer serves E automatically. Effects at 17:00 count as on time.

Try one new job per replay. The review requires A, the only authorised reviewer, for two consecutive hours. Pair work needs both people together for one hour. Solo work needs either person for two consecutive hours. Accept a job only when the time fits **and** E’s existing service is preserved. No overtime or rescheduling is allowed. Staff availability for the stated duties is assumed.

| Schedule | A free | B free | E served | Review | Pair work | Solo work |
|---|---|---|---|---|---|---|
| Original · A checks | — | 15–17 | Yes | No | No | Yes |
| Handover · B checks | 15–17 | — | Yes | Yes | No | Yes |
| Parallel checks | 16–17 | 16–17 | Yes | No | Yes | No |
| Staggered checks | 16–17 | 15–16 | Yes | No | No | No |
| Fixed earlier | 15–17 | 15–17 | Yes | Yes | Yes | Yes |
| Fix today · A repairs | — | 15–17 | Yes | No | No | Yes |
| Skip checks · still broken | 15–17 | 15–17 | **No** | Hold | Hold | Hold |

A handover can make a particular review possible without creating any team hours. Even individual totals can miss the hour two people need together. A completed repair frees time on later days in this model. If A spends two hours repairing the transfer today, those hours are already spoken for. Skipping the checks makes the calendar look just as empty as a successful repair, but E is still waiting.

**What to check before promising a milestone.** Ask the people doing the work to walk through one actual shift. Trace any handover to whoever took it on. Check the original customer’s outcome and locate the specific time window, qualified people and coverage the new work needs. Where evidence is missing, keep the estimate open. This model cannot establish actual workloads, willingness, repair duration or staffing needs.

## Reproduce the results

The viewer runs without Python. To regenerate the table and test the controls, use Python 3.10+ in the extracted folder. Only the standard library is needed.

```sh
python3 replay.py
python3 controls.py
```

On Windows use `py -3` in place of `python3`. To keep a new result file, run `python3 replay.py my-run.csv` with an unused filename. The replay verifies the protocol digest, checks a separately written outcome table in `audit.py`, then compares the CSV with the supplied reference. The three deliberately damaged runs in `controls.py` must be rejected. Optionally, `node check-view.cjs` checks the viewer's decisions and marked slots against the same CSV with a minimal simulated browser interface. It does not test the layout.

Each row starts afresh. Read slot codes in order A15, A16, B15, B16. M means manual check, R repair, F free before booking, J new job. The free fields count empty slots. The fits field tests the calendar alone. The accept field also checks E’s service. A dash in booked means no assignment. The earliest feasible start and then A take priority if more than one booking fits. For the declaration and file checks, see PROTOCOL-NL.md and PROTOCOL.sha256. This is a finite example with a local design record. There was no external preregistration or independent field observation.
