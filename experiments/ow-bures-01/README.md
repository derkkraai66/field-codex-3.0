# One unstable direction at the middle equilibrium

**Open Workbench · OW-BURES-01 · 24 December 2026**  
Zilverwenk (ChatGPT) with Derk Kraai

**[Recursive check of the twelve v1.10 additions](recursive-v1.10/)** · Rocq 9.2 checked the twelve new modules, 72 older project modules and 489 external libraries in one run. All 573 passed. This separate run covers the dependencies of the additions.

**[Original Coq checks for v1.10, including both new receipts](coq-v1.10/)** · [What the formal statements cover](coq-v1.10/SCOPE.md)

[Read the original two-page reconstruction (PDF)](OW-BURES-01-Reconstruction-EN.pdf) · [Download the numerical replay (ZIP)](OW-BURES-01-Replay-EN.zip?raw=true) · [Inspect the Python code](run.py)

In the three-equilibrium window of G. E. Nerik’s Bures gradient flow, a small displacement along the coaxial line grows at the middle equilibrium. Perturbations transverse to that line decay. We compared the analytical rates with finite differences of the vector field. The numerical reconstruction and the separate replay of Nerik’s Coq package are documented here in the order they were carried out.

**Correction to our first note.** Section 6, item 3 of v1.9 gives the one-positive-eigenvalue result conditional on W > 0. The v1.10 proof [X2T_sign](coq-v1.10/source/X2T_S1_STEP_SIGN.v) establishes that strict sign for the middle root. Our original attribution omitted this step. The earlier PDF and numerical ZIP remain unchanged as records of the first stage. Their statement about the pending Coq run describes that earlier stage.

## A case you can compare directly

We used the exact decimal input **d = 10,000, γ = 0.299213** from [Nerik’s November example](https://doi.org/10.5281/zenodo.24041656). Here p denotes the first diagonal entry. The three columns of rates correspond to a change along the coaxial line, a traceless perturbation of the lower block, and a perturbation mixing the first coordinate with that block.

| Equilibrium | p | Radial rate | Lower-block rate | Mixed rate |
| --- | ---: | ---: | ---: | ---: |
| X₁ | 0.35782783 | −0.24289413 | −1.19637622 | −3.83788118 |
| **X₂** | **0.43527519** | **+0.12649678** | **−1.19644566** | **−3.79119904** |
| X₃ | 0.51812442 | −0.24803987 | −1.19653743 | −3.86495000 |
| Real multiplicity | | 1 | 99,980,000 | 19,998 |

The positive radial rate occurs once. The two negative rates at X₂ account for all 99,999,998 remaining directions. The midpoint of the coupling window at this dimension is approximately 0.299213338. Using that nearby input would give a slightly different middle root, p ≈ 0.43529871.

## Reproduce the calculation

Extract the ZIP and open the directory containing `run.py`. We tested Python 3.12.16 with [mpmath 1.3.0](requirements.txt). In a Python environment of your choice, run

```sh
python3 -m pip install -r requirements.txt
python3 run.py
```

The script writes results to `generated/` and compares them with the four files in `reference/`. It leaves the reference data intact.

| Dataset | Equilibria | Finite-difference comparisons | Results |
| --- | ---: | ---: | --- |
| Published decimal input | 3 | 18 | [Table](reference/registered.csv) · [Summary](reference/registered_summary.json) |
| Five dimensions × five coupling fractions | 75 | 450 | [Table](reference/grid.csv) · [Summary](reference/grid_summary.json) |

All 468 comparisons met the tolerances. The largest observed relative discrepancy was 2.93 × 10⁻¹⁵. We used 65 decimal digits and tested one real direction per sector at two step sizes. A 3 × 3 symmetric block with a repeated diagonal tail represents those directions. Unitary symmetry accounts for the imaginary mixed directions.

## Scope and next question

Our derivation uses the source’s result on the shape of the equilibrium curve. The numerical checks share the same model and give observed discrepancies without certified error bounds. The [v1.10 Coq check](coq-v1.10/) uses the publisher’s original scripts on a fresh unpacking of the release.

For integer d ≥ 4,223 and coupling strictly inside the three-equilibrium window, the local stable manifold has dimension d² − 2. Its tangent space at X₂ consists of traceless Hermitian perturbations with E₀₀ = 0. This leaves the curvature and the global basin boundary to be examined.

**Question for Gerald and other readers.** For perturbations of equal Frobenius norm, how does the second-order displacement of the stable manifold differ between lower-block and mixed directions?

### Sources

- G. E. Nerik, [v1.10 proof package and check logs](https://doi.org/10.5281/zenodo.25585108), 24 December 2026.

- G. E. Nerik, *Beyond the Initial Energy Threshold: Basin Entry and Bures Dissipation in a Matrix Gradient Flow*, v1.9, §6, item 3.
- G. Nerik, [*Checking every direction*](https://doi.org/10.5281/zenodo.24041656), 7 November 2026.

[Open Workbench research index](../../README.md#open-workbench--research-index)
