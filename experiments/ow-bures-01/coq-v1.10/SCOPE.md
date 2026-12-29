# What changed between v1.9 and v1.10?

The question that started our reconstruction was whether the middle equilibrium has exactly one growing direction. In our first reply, we credited §6, item 3 of v1.9 with the full answer. That wording skipped a hypothesis. The calculations in our earlier numerical replay are unchanged.

## 1. The conditional statement in v1.9

In the [v1.9 paper, page 8](https://zenodo.org/records/25585108/files/Dimension_Threshold_Proof_v1.9.pdf#page=8), §6, item 3 gives the linearized rates at a resting point. The two transverse rates are negative in the setting of interest. The radial rate is KW, where K is positive. The count of one positive eigenvalue therefore depends on W being strictly positive.

Item 2 describes motion along the coaxial line. The sign of velocity on either side of a root does not by itself force a nonzero derivative there. For example, the scalar field dx/dt = x³ points away from zero on both sides but has derivative zero at the origin.

## 2. How the middle root gets its sign

The [v1.10 sign proof](source/X2T_S1_STEP_SIGN.v) makes a useful step explicit. There are two turning points r₁ < r₂. The equilibrium curve decreases strictly on each outer branch, and W is positive strictly between the turns. Three ordered roots s₁ < s₂ < s₃ give the same coupling.

- If s₂ ≤ r₁, then s₁ and s₂ would lie on the same strictly decreasing branch and could not give the same coupling.
- If s₂ ≥ r₂, the same contradiction would apply to s₂ and s₃.

Thus r₁ < s₂ < r₂, so W(s₂,d) > 0. This argument uses the earlier shape results. The author’s [formal statement](source/X2T_TARGET.v) and [proof connecting the parts](source/X2T_S1_STEP_GLUE.v) show exactly where the sign is used.

## 3. Linear rates and nonlinear instability

The [X2T theorem](source/X2T_S1_CAPSTONE.v) combines the sign, the derivative and directional rates, and Lyapunov instability for the specified three-state setting. The eigenvalue count follows by combining these directions with the earlier basis results. The introductory comments in X2T_TARGET.v explicitly distinguish this counting argument from the clauses of X2T itself.

The instability proof uses the earlier escape theorem with the newly established sign. There are starting states arbitrarily close to X₂ whose solutions later leave a fixed neighbourhood. This permits other nearby solutions to converge to X₂.

Our local stable-manifold observation uses the classical stable manifold theorem outside this Coq replay. The global basin boundary and its curvature are separate research questions.

## 4. Which boundary does BURES-2a study?

The [second theorem](source/BURES2a_TARGET.v) concerns the boundary of the full-rank state space. Along the family diag(p, ℓ, …, ℓ) with ℓ = (1 − p)/(d − 1), p tends to zero from above. For each fixed integer d ≥ 2 and real coupling, the real part of the top-left entry of the field, divided by √p, tends to 4(1 + B₀/(2 + B₀)²), where B₀ = 1/(d − 1)². This gives 40/9 at d = 2.

This is a limit along a family of states. It gives no trajectory reaching p = 0 and no description of the boundary separating two basins of attraction.

## Source and credit

G. E. Nerik, [*Beyond the Initial Energy Threshold: Basin Entry and Bures Dissipation in a Matrix Gradient Flow*, v1.10](https://doi.org/10.5281/zenodo.25585108). The [twelve source files](source/) are byte-for-byte copies of the Coq additions in that release, provided for inspection under the [author’s MIT license](UPSTREAM-LICENSE.txt). Compilation requires the complete release. The interpretation above is by Open Workbench.
