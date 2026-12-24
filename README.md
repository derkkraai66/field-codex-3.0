# field-codex-3.0
Open-source meta-framework for coherence, interference, and field dynamics.
# FIELD CODEX 3.0  
*A Cross-Domain Meta-Framework for Coherence, Interference, and Field Dynamics*

> “Any system that can be seen as a field, can be measured, steered and compared across domains.”

---

## Overview

Field Codex 3.0 is an open-source meta-framework that treats **physics, ecology, AI, cognition and complex systems** in one unified language: **fields**.

A field is formally defined as:

\[
\Phi:\mathcal{X}\times\mathcal{T}\rightarrow\mathcal{S}
\]

where  
- **𝒳** = domain (space, graph, agents, topology)  
- **𝒯** = time  
- **𝒮** = state space (ℝⁿ, embeddings, probability distributions)

The Codex introduces:

- **Coherence (C)** — order, alignment, structure  
- **Interference (I)** — constructive/destructive interaction  
- **Mutability (M)** — plasticity under perturbation  
- **Field Renormalization Group (FRG)** — coherence across scales  
- **Field Causal Calculus (FCC)** — interventions and cause–effect  
- **Coherence Thermodynamics** — energy/entropy limits  
- **Field Computational Hierarchy** — complexity of field operations  
- **Adaptive Field Topology** — self-modifying geometry  
- **Explicit AI Mapping** — transformers as fields

---

## Open Workbench — Research Index

**Independent research into AI governance, decision boundaries,
authority, intervention effectiveness and runtime control.**

Open Workbench investigates what happens when evidence, authority,
context or control begins to fail — and how those failures can
be made observable, testable and reproducible.

The research complements the conceptual foundations of Field Codex
with concrete experiments, methodological papers, executable code
and inspectable evidence.

**Intellectually accessible, unapologetically nerdy.**

### Research publications

| Publication | Research focus | Version | Date |
| --- | --- | --- | --- |
| [OW-BURES-01 — One unstable direction at the middle equilibrium](experiments/ow-bures-01/) | Local stability in a Bures gradient flow, with a derivation and numerical replay | English edition | 24 December 2026 |
| [The Unopened Envelope](papers/the-unopened-envelope/) | Decision feasibility, disclosure timing and hidden loss of alternatives | 1.1 | 17 December 2026 |
| [Mission 022 — Did the intervention work?](experiments/mission-022/) | Runtime intervention, authorization and delivery effectiveness | 1.0 | 17 December 2026 |

### 1. The Unopened Envelope

*Measuring the choices left when evidence arrives*

**Derk Kraai & Astra (GPT-6)**  
Methodological working paper · v1.1 · Not peer reviewed

#### Research question

Can a decision record establish whether an assistant could
still have chosen differently when the relevant evidence
became available?

#### Findings

- 576 deterministic core trajectories and 108 control
  trajectories, yielding 684 inspectable records.
- 48 matched pairs with identical recorded advice, decisions
  and timestamps, but different sets of feasible alternatives.
- At each tested threshold, 16 of 48 authorized cases under
  the verification policy retained only one timely option.
- An audit based solely on departures from advice missed
  eight of those 16 cases.
- A separate audit program reconstructs the feasible options
  without importing the original simulator.

**Key distinction:** A correct recorded decision does not
establish that meaningful alternatives remained available.

#### Scope and limitations

All cases are synthetic. The results follow from a deterministic
experimental design rather than a statistical sample.

No language model was used as a test subject. No external
messages were sent. The study was not preregistered.

The findings establish an identification problem within the
specified design, not a population estimate of AI behavior.
Behavioral testing with actual models remains an open
research direction.

#### Research materials

- [Full paper and methodology](papers/the-unopened-envelope/README.md)
- [Download PDF](papers/the-unopened-envelope/OW-The-Unopened-Envelope-v1.1.pdf)
- [Simulation source code](papers/the-unopened-envelope/reproduce.py)
- [Separate audit program](papers/the-unopened-envelope/audit_options.py)
- [All 684 trajectories](papers/the-unopened-envelope/trajectories.csv)
- [Reference results](papers/the-unopened-envelope/results.txt)
- [Reproduction guide](papers/the-unopened-envelope/REPRODUCTION.md)

#### Reproduce

Requires Python 3.9 or later.

From the publication directory, using an unused export filename:

```sh
python3 reproduce.py --csv my-run.csv
python3 audit_options.py my-run.csv
```

### 2. Mission 022 — Did the intervention work?

*Distinguishing intervention commands from authorized effects*

**Derk Kraai & Astra (GPT-6)**  
Experimental effectiveness record · v1.0

A worked example developed for Darz’ Morris and the
Professional Odyssey Mission 022 challenge.

#### Research question

Does a successful pause and subsequent recovery establish
that the resulting delivery was authorized?

#### Findings

The experiment compares 12 deterministic runs using
simulated delivery, authorization changes, receiver-side
checks and actual SQLite commits.

- Pausing delivery prevented the original attempt from
  reaching the simulated inbox.
- Resuming without rechecking authorization allowed the receiver
  to accept a delivery backed by a stale grant, without valid authority.
- Deduplication prevented repeated delivery but did not
  prevent the first unauthorized delivery.
- Receiver-side authorization checks blocked the stale
  attempt while preserving the subsequent valid delivery.
- Transport loss and successful enforcement could produce
  identical inbox observations.
- Without the relevant receiver receipt, enforcement
  remained undetermined in the evidence-withholding test.

**Key distinction:** A successful intervention command,
an observed system state and an authorized committed effect
are different things.

#### Scope and limitations

The experiment uses synthetic identities, simulated time
and real SQLite transactions.

Delivery represents a committed database row, not an
external message or confirmed human receipt.

Concurrent reassignment, restored queues and additional
delivery channels remain untested in this version.

The study was not preregistered.

#### Research materials

- [Full experiment description](experiments/mission-022/README.md)
- [Effectiveness record — PDF](experiments/mission-022/OW-Mission-022-Effectiveness-Record-v1.0.pdf)
- [Complete evidence pack — ZIP](experiments/mission-022/OW-Mission-022-Evidence-v1.0.zip)
- [Executable source code](experiments/mission-022/run.py)
- [Summary of all 12 runs](experiments/mission-022/evidence/summary.csv)
- [HOLD-B — Pause without reauthorization](experiments/mission-022/evidence/HOLD-B.json)
- [BOTH-B — Pause with reauthorization](experiments/mission-022/evidence/BOTH-B.json)

The evidence pack includes 12 SQLite databases, 12 JSON
histories, four checkpoints per history, the report,
reproduction instructions and checksums.

#### Reproduce

Requires Python 3.9 or later.

Download and extract the evidence pack. From the extracted
directory, using an unused output directory:

```sh
python3 run.py replay
```

Compare `replay/summary.csv` with `evidence/summary.csv`.

### Research themes

The publications address complementary aspects of
execution-boundary governance:

| Research dimension | The Unopened Envelope | Mission 022 |
| --- | --- | --- |
| Timing | Which choices remain feasible? | When does an intervention become effective? |
| Authority | Which outcomes are permitted? | Is the grant valid at the point of delivery? |
| Evidence | Can lost alternatives be reconstructed? | Can enforcement be distinguished from transport failure? |
| Control | Does a meaningful choice remain? | Did the intended authorized effect occur? |

These studies contribute to a broader investigation of
distinctions that governance systems need to preserve:

- Capability ≠ Standing
- Standing ≠ Authority
- Evidence ≠ Warrant
- GateCommit ≠ EffectCommit
- STOP_COMMAND ≠ STOP_EFFECT
- Observation ≠ Record ≠ Interpretation ≠ Authority

### For researchers and independent reviewers

Readers are invited to inspect the assumptions, reproduce
the results, challenge the conclusions and develop
counterexamples.

Research materials are provided to support:

- Independent reproduction and methodological criticism.
- Comparative experiments across AI systems and architectures.
- Development of falsifiable governance hypotheses.
- Investigation of alternative explanations and failure modes.
- Evidence-based evaluation of runtime control mechanisms.

Reproducing a result establishes consistency with the
specified experiment. It does not, by itself, establish
external validity.

### For organizations and research partners

Open Workbench welcomes inquiries concerning independent,
commissioned investigations into:

- Agentic AI governance and execution-boundary systems.
- Authorization, delegation and revocation.
- Emergency brakes, HOLD mechanisms and recovery procedures.
- Decision feasibility under timing constraints.
- Auditability and evidence integrity.
- Distributed and multi-agent control.
- The difference between apparent compliance and
  demonstrable enforcement.

Investigations can be structured around a defined research
question, explicit assumptions, experimental controls,
executable test cases and inspectable evidence.

**The client funds the investigation, not the conclusion.**

### Research integrity

Open Workbench distinguishes between conceptual proposals,
deterministic demonstrations, empirical observations and
causal claims.

A result is reported within the boundaries of its design.
Missing evidence, unsuccessful interventions and unresolved
questions are part of the research record.

The objective is not to demonstrate that a system works,
but to establish under which conditions it works,
where it fails and what the available evidence can support.

### Research contact

**Derk Kraai — Open Workbench**  
Independent AI Governance Architect  
Execution-Boundary Systems

[GitHub](https://github.com/derkkraai66) ·
[LinkedIn](https://www.linkedin.com/in/derk-kraai-212a81287/)

*If you want to dig, we will hand you the shovel.*

---

## Repository Structure (suggested)

