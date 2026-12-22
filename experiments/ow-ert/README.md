# The Freedom to Stay

**Open Workbench · Emergent Runtiming · OW-ERT-01 to OW-ERT-06 · v0.1 · 22 December 2026**

What happens when participants choose their own partners? What if they never meet? Who gains access when a visitor leaves, and who loses it?

Derk Kraai & Astra (GPT-6.3). Kimi (Moonshot AI) contributed critical analysis to the essay and reported a separate recalculation of the 512 ERT-06 final maps. That review did not independently verify the time series.

## Six experiments

The folders below contain browsable source, protocols and selected outputs. **Use the [evidence packages](evidence/) for the complete runnable studies**, including original HTML reports, input histories, scripts, checks and detailed data. The original reports and protocols are in Dutch.

| Study and source | What happened | Evidence boundary |
|---|---|---|
| [01 · Who waits for whom?](OW-ERT-01/) | 280 runs. With both kinds of memory, participants repeated partners in 27.7% of transitions. With timing memory alone the figure was 8.0%. | Reinforcement was built in. A fixed eight-unit window did at least as well on average for throughput. |
| [02 · Who still gets invited?](OW-ERT-02/) | 480 runs. Clustering one participant’s active moments roughly halved participation. Freezing partner preferences largely closed the invitation gap. | Equal invitation shares could coexist with unequal participation. The participants could learn durations, not future appointment times. |
| [03 · Traces across visits](OW-ERT-03/) | 80 starting worlds. In world 317, a push by visitor 60 changed what visitor 110 could do. | The prediction of simultaneous gains and losses after ten more visits missed its threshold (16 of 80, target 40). No intention was modelled. |
| [04 · A moving pattern](OW-ERT-04/) | 100 starting worlds under Conway’s Life rule. In a follow-up, one of 122 pattern removals met the strict contrast in world 440. | The 122 detections can include repeat observations. The separate placement study reused one pattern. |
| [05 · Space after use](OW-ERT-05/) | The full dependency criterion was met in 0 of 256 initial worlds and 0 of 8,192 additional seeds. Two initial worlds met the separate criterion for progressively earlier extinction. | The additional screen short-circuited on failed conditions. It records durations for evaluated branches. Full frames are included for 256 initial and 12 selected follow-up worlds. |
| [06 · Who chooses the entrance?](OW-ERT-06/) | Of 512 maps, 99 gained destinations, 324 kept the same count and 89 lost destinations from the fixed entrance. Five met both strict criteria. | A destination is a reachable cell in a snapshot. Departure was imposed. No autonomy, consent to return or lived freedom was measured. |

### Two maps worth opening

In world **20077**, the fixed entrance reaches 120 destinations without the visit, 208 with the visitor still there and 213 after departure. Four destinations first became accessible on departure under the strict rule.

In world **20102**, the same change gives **+122** destinations from the top entrance and **−122** from the left edge at row 4. Counting only destinations free on both maps gives +117 and −117. Of 248 shared starting positions, 196 could reach fewer shared destinations. See the [outcomes](OW-ERT-06/results.csv), [additional perspective analysis](OW-ERT-06/perspective.csv) and [time series for strict departure sites](OW-ERT-06/after.csv).

## Open the evidence

Use Python 3.12 without optimisation. The helper uses only the standard library. Run from a fresh checkout. For a single study, replace the last command with e.g. `python unpack.py 06`.

```sh
git clone --depth 1 https://github.com/derkkraai66/field-codex-3.0.git
cd field-codex-3.0/experiments/ow-ert
python unpack.py
```

Open `unpacked/OW-ERT-06/OW-ERT-06.html` locally for the map explorer. For a direct download use [03](evidence/OW-ERT-03.zip), [04](evidence/OW-ERT-04.zip), [05](evidence/OW-ERT-05.zip) or [06](evidence/OW-ERT-06.zip). For 01 and 02 the helper joins respectively 3 and 12 numbered parts in order. It checks every reconstructed archive against [SHA256SUMS](SHA256SUMS) before extraction. It refuses to overwrite an existing study. The checksums establish file integrity, not external preregistration.

### Inspect or reproduce

Run these commands **inside the relevant unpacked study folder**. Preserve an untouched copy. Some scripts rewrite outputs. Files in the source folders alone omit heavy data. Install each study’s own requirements for 04 and 05. For 05 the extended screen uses Linux and g++.

| Study | Inspect or recalculate | Regenerate in a working copy |
|---|---|---|
| 01 | `python check.py` | `python run.py` then check |
| 02 | `python measure.py` then `python contrast.py` | `python run.py` then measure and contrast |
| 03 | `python check.py` | `python world.py`, check, then `python pull.py` and `python page.py` |
| 04 | `python shape.py` checks the selected case and repeats the shape comparison | `python world.py`, `python native.py`, `python shape.py`, `python page.py` |
| 05 | `python score.py` for the main study | `python run.py`, score, `g++ -O3 -fPIC -shared fast.cpp -o fast.so`, `python screen.py`, `python verify.py`, `python page.py` |
| 06 | `python audit.py`, `python summary.py`, `python perspective.py` | `python world.py`, audit, summary, perspective, then `python page.py` |

Read each package’s README and protocol for the trace schema, time horizons and decision rules. Exploratory checks are identified separately. These six synthetic models differ in their mechanisms. The essay’s reflections on belonging and authority go beyond what the simulations measure.
