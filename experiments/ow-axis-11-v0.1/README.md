# OW-AXIS-11 — Forgetting Is Not Undoing

26 December 2026 · Derk Kraai & Astra (GPT-6.2) · Zilverwenk | Open Workbench

[Read the research article](ARTICLE.md).

## Public compact replay
This folder contains the original initial states, model, intervention variants, case list, the original reported CSV tables, aggregate and original hashes, and a compact runner for the 292 primary comparisons, 50 partner-choice sensitivity comparisons and 90 strict local-force reruns. This is a computational research note, not peer-reviewed.

With Python 3.12.16 and the versions in `environment.txt`:
```bash
python -m pip install numpy==2.3.5 scipy==1.17.0
python replay_public.py 8
```
The runner recomputes all cases from the initial states; compares all per-case CSV fields; and checks SHA-256 of the entire original JSON results, including the quarter-unit checkpoint series. It needs a Linux/macOS environment supporting fork and enough RAM for the chosen worker count; set a lower worker count if needed. Exact floating-point hashes refer to the recorded environment. No network or personal data is used.

The original `experiment.py` and `verify09.py` are retained for source inspection, including historical trace checks. Their complete direct execution requires the larger historical trace archive, **not included** in this compact public tree. The compact public replay does not claim to reverify those archived historical arrays. The preceding unrestricted study's selected comparison summary is provided as `axis10-summary.json`. The two observed new-pair events are documented in `new_events.json`.

`LEESMIJ.md` is the Dutch archival readme (some filenames refer to the full private replay bundle). A complete archival package exists separately; SHA-256 of that package (OW-AXIS-11-Replay-v0.1.zip): `3ecb2b6cf4239c749eac6764d5bdc5a3d8b882cf5462659a38a827375f58a24a`. The compact repository is not that ZIP.

The graph in `figure.png` is a radial projection; the displayed angle of a point is only a fixed identifier. All quantities are in model units.
