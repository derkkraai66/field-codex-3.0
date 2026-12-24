(* Statements only, with no proofs: rung BURES-2a, the coaxial approach to the boundary.
   Version r2, DRAFT for review; to be fixed before any proof is written. r1 and r2 change
   comments only, after the reviews of r0 and r1; the Coq statements and their printed text
   are unchanged since r0.
   WHY. R2 (closed) shows that on the line of coaxial states diag(p, l, ..., l),
   l = (1 - p)/(d - 1), 0 < p < 1, the flow points along the line, and that the field's
   component along the line, its top-left entry, is Re F_00 = R2_v d g p (R2_tangent,
   R2_identity). As p -> 0+ these full-rank states approach the edge of the space of density
   matrices (the corner entry vanishes). This rung states how large Re F_00 is near that
   edge along this one family: Re F_00 behaves like C_d sqrt p, with the constant
       C_d = 4 (1 + B0 / (2 + B0)^2),   B0 = 1 / (d - 1)^2     (BURES2a_C, BURES2a_B0);
   by hand, C_2 = 4 (1 + 1/9) = 40/9.
   SETTING. Integer d >= 2, any real coupling g. The family is M_coaxial d p, 0 < p < 1
   (SPEC_TARGET.v), the coaxial line of R2. F = M_F; Re F_00 is the real part of its
   top-left entry (its imaginary part is 0 there, by R2_tangent). All statements are about
   full-rank states only.
   PART 1 (BURES2a_family_statement). For every 0 < p < 1 the state M_coaxial d p is a
   full-rank density matrix (S_density) and has a logarithm (S_matlog). So every member of
   the family, however small p is, lies inside the domain of the flow.
   PART 2 (BURES2a_limit_statement). For every logarithm Lf p of the states (0 < p < 1) in
   the sense of S_matlog, that is, built from a positive eigendecomposition (on the d x d
   block every such logarithm equals the diagonal logarithm R2_log, by R2_log_any; other
   branches of the complex matrix logarithm are not meant), the ratio Re F_00 / sqrt p
   (BURES2a_rate) tends to C_d as p -> 0 from the right
   (filterlim ... (at_right 0) (locally (BURES2a_C d))). Only values 0 < p < 1 enter.
   WHAT IT DOES NOT SAY. Nothing at p = 0, nor at any state that is not full rank. No
   extension of the flow F (the whole matrix field) to the edge, continuous or otherwise:
   Part 2 is a limit along this one family only, of one entry, divided by sqrt p. Nothing
   about other paths to the same edge point (the planned BURES-2b will investigate whether
   different paths to diag(0, 1) at d = 2 give different matrix-field limits; nothing about
   that is stated or proved here). Nothing about solutions over time: not that they exist,
   reach, leave or avoid the edge, nor how long that takes. No uniqueness or non-uniqueness
   for any equation extended to p = 0 (the by-hand remark 2c is not part of this rung).
   Nothing uniform in g or d is claimed; no rate of convergence of the ratio; no lower bound
   on the eigenvalues that holds for all small p; no physical system.
   CONSEQUENCES (DERIVED by hand, conditional on Part 2, not part of the statement). Since
   C_d > 0, Re F_00 > 0 for all sufficiently small p > 0: at these states the field points
   toward a larger corner entry. The instantaneous rate of change of the Bhattacharyya angle
   of the corner, theta = asin(sqrt p) (as in BURES-1b), in the direction of the field is
   Re F_00 / (2 sqrt (p (1 - p))), and it tends to C_d / 2 (20/9 for d = 2). Neither is a
   statement about solutions over time. The scalar function p -> R2_v d g p, separately
   extended by 0 at p = 0, is continuous at 0 from the right but not Lipschitz there (its
   ratio to p is unbounded). That is a remark about this scalar function only: it does not
   extend the matrix field F, and by itself it says nothing about uniqueness.
   ROUTE (not part of the statement; no proof is in this kit). Part 1: coax_density
   (MCOUNT_PROOF), and R2_log d p is a logarithm of M_coaxial d p by coax_diag, lam_pos and
   diag_matlog (MCOUNT_PROOF); this witness also shows the hypothesis of Part 2 can be met.
   Part 2: by R2_tangent, for any such logarithm, Re F_00 = R2_v d g p (R2_dir at 0 is 1);
   by R2_identity, with s = sqrt p and t = 1/(d - 1), for 0 < p < 1,
   Re F_00 / sqrt p = 4 (1 - s^2) (s Q(s, t) - g s F3L_L(s, t)). For 0 < s < 1, s Q(s, t)
   equals the rational expression E(s, t) = 1 + (B + s A Bp)/T^2. E is continuous at s = 0
   with value 1 + t^2/(2 + t^2)^2 (u(0) = -t, B(0) = t^2, A(0) = 2, T(0) = 2 + t^2, and
   t^2 = B0), so s Q(s, t) has that limit from the right; no value of s Q at s = 0 is used
   (in Coq that value is 0, since Q divides by s). For 0 < s < 1,
   s F3L_L(s, t) = 2 s ln s - s ln(t (1 - s^2)) -> 0 (if needed, 0 <= -s ln s <= 2 sqrt s,
   from ln x <= x - 1). Compose with sqrt at 0 from the right.
   NUMERICAL EVIDENCE (outside Coq; not a proof). Diagonal matrices, their diagonals built
   entry by entry from the SPEC definitions, d in {2, 3, 5, 10, 4223}, g in {-3, 0, 1, 5},
   p from 1e-2 down to 1e-12: the ratio approaches C_d in every case, within 5.5e-4 at
   p = 1e-12 (largest at d = 2).
*)
From Coq Require Import Reals.
From Coquelicot Require Import Coquelicot.
Require Import SPEC_TARGET.
Open Scope R_scope.

(* B0 = 1 / (d - 1)^2 and C_d = 4 (1 + B0 / (2 + B0)^2). *)
Definition BURES2a_B0 (d : nat) : R := 1 / (INR d - 1) ^ 2.
Definition BURES2a_C (d : nat) : R := 4 * (1 + BURES2a_B0 d / (2 + BURES2a_B0 d) ^ 2).

(* PART 1: the coaxial family is inside the domain for every 0 < p < 1. *)
Definition BURES2a_family_statement : Prop :=
  forall (d : nat) (p : R), (2 <= d)%nat -> 0 < p < 1 ->
    S_density d (M_coaxial d p) /\ exists L : S_mat, S_matlog d (M_coaxial d p) L.

(* The ratio Re F_00 / sqrt p at the coaxial state, with the chosen logarithm Lf p. *)
Definition BURES2a_rate (d : nat) (g : R) (Lf : R -> S_mat) (p : R) : R :=
  Re (M_F d g (M_coaxial d p) (Lf p) 0%nat 0%nat) / sqrt p.

(* PART 2: the ratio tends to C_d as p -> 0 from the right, for every logarithm Lf p in
   the sense of S_matlog. *)
Definition BURES2a_limit_statement : Prop :=
  forall (d : nat) (g : R) (Lf : R -> S_mat), (2 <= d)%nat ->
    (forall p : R, 0 < p < 1 -> S_matlog d (M_coaxial d p) (Lf p)) ->
    filterlim (BURES2a_rate d g Lf) (at_right 0) (locally (BURES2a_C d)).

Definition BURES2a_statement : Prop :=
  BURES2a_family_statement /\ BURES2a_limit_statement.
