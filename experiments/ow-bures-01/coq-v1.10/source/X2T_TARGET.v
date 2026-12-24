(* Statements only, with no proofs: rung X2T, the type of the middle resting
   state X2 in the open three-state window. Draft r2, 16 December 2026
   (r0 with comment-only edits after the blind S0 review; definitions unchanged).
   Nothing here is frozen; G decides the freeze.

   WHY. Version 1.9 lists among what it does not cover "no local stability type
   of X2". The outer resting states have W < 0 (T2fB_outer_stable). This rung
   states the matching facts for the middle resting state.

   SETTING. As in T2fE and T2fB: integer d >= 4223, coupling g > 0, and ordered
   physical resting points s1 < s2 < s3 named by T2fE_three_state d g s1 s2 s3.
   X2 = M_coaxial d (s2 ^ 2), with corner entry p2 = s2 ^ 2.
   NON-EMPTINESS OF THE SETTING (by hand, as in T2fB_TARGET.v; not part of these
   statements): for every integer d >= 4223 some g > 0 and ordered s1 < s2 < s3
   satisfy T2fE_three_state.

   PART 1 (sign). W(s2, d) > 0.
   PART 2 (linear type). A derivative J of the flow at X2 exists, and every such J
   has: the axis direction R2B_line d as an eigen-direction with rate
   R2C_K d s2 * W(s2, d) > 0; every block direction R2B_diag j k, R2B_re j k,
   R2B_im j k (1 <= j < k < d) with rate R2B_lb < 0; every coupling direction
   R2B_re 0 k, R2B_im 0 k (1 <= k < d) with rate R2B_lc < 0.
   PART 3 (instability). X2 is unstable in Lyapunov's sense, in exactly the form of
   T2a3_instability_statement with s = s2 (T2a_V is the squared Frobenius distance
   to the resting state).

   WHAT FOLLOWS BY HAND, NOT PART OF THESE STATEMENTS: with the closed
   R2B_span_statement, R2J_basis_statement and R2J_diagonal_statement, the axis,
   the d - 2 directions R2B_diag j (d - 1) with 1 <= j <= d - 2, and all R2B_re,
   R2B_im directions with 0 <= j < k < d form an eigenbasis of the real Hermitian
   traceless tangent space on the d x d block, of dimension d^2 - 1. Part 2 therefore
   gives one positive eigenvalue and d^2 - 2 negative eigenvalues, counted with
   multiplicity, and no zero eigenvalue on that tangent space.

   WHAT IT DOES NOT SAY. No linearization theorem is used or claimed: Part 3 is not
   derived from Part 2, and Part 2 speaks only of the derivative J (R2J_derivative),
   not of solutions. Part 3 gives starts arbitrarily close to X2 whose solutions,
   each on some interval (a, b) around the start time, later leave a fixed neighbourhood
   of radius r; it gives no explicit r, no existence for all later time, and does not
   say that every nearby solution leaves, how many leave, how fast, which outer resting
   state they approach, or where they go (the same exclusions as T2a3). No stable or
   unstable manifold, no basin boundary, no claim that X2 separates the basins, no
   description or rate of the solutions that approach X2, no count of the starts that
   converge to X2, no bound uniform in d or g, nothing at the window edges, nothing for
   d < 4223 or g <= 0, nothing about rank-deficient matrices, nothing about any
   physical system. Part 3 does not conflict with T2fM of version 1.9: some starts
   other than X2 do converge to X2; Part 3 says only that some nearby starts leave. *)

From Coq Require Import Reals.
Require Import SPEC_TARGET F8_TARGET R2C_TARGET R2B_TARGET R2J_TARGET
               R2T2_TARGET T2a_TARGET T2fE_TARGET.
Open Scope R_scope.

Definition X2T_sign_statement : Prop :=
  forall (d : nat) (g s1 s2 s3 : R),
    T2fE_three_state d g s1 s2 s3 -> 0 < F8_W s2 (INR d).

Definition X2T_linear_statement : Prop :=
  forall (d : nat) (g s1 s2 s3 : R),
    T2fE_three_state d g s1 s2 s3 ->
    (exists J, R2J_derivative d g (s2 ^ 2) J) /\
    0 < R2C_K d s2 * F8_W s2 (INR d) /\
    R2B_lb d g (s2 ^ 2) < 0 /\
    R2B_lc d g (s2 ^ 2) < 0 /\
    (forall J, R2J_derivative d g (s2 ^ 2) J ->
       R2J_eigen d J (R2C_K d s2 * F8_W s2 (INR d)) (R2B_line d) /\
       (forall j k, (1 <= j)%nat -> (j < k)%nat -> (k < d)%nat ->
          R2J_eigen d J (R2B_lb d g (s2 ^ 2)) (R2B_diag j k) /\
          R2J_eigen d J (R2B_lb d g (s2 ^ 2)) (R2B_re j k) /\
          R2J_eigen d J (R2B_lb d g (s2 ^ 2)) (R2B_im j k)) /\
       (forall k, (1 <= k)%nat -> (k < d)%nat ->
          R2J_eigen d J (R2B_lc d g (s2 ^ 2)) (R2B_re 0 k) /\
          R2J_eigen d J (R2B_lc d g (s2 ^ 2)) (R2B_im 0 k))).

Definition X2T_unstable_statement : Prop :=
  forall (d : nat) (g s1 s2 s3 : R),
    T2fE_three_state d g s1 s2 s3 ->
    exists r : R, 0 < r /\
      forall (eps t0 : R), 0 < eps ->
        exists (rho0 : S_mat) (rho : R -> S_mat) (a b t : R),
          S_density d rho0 /\
          0 < T2a_V d s2 rho0 /\ T2a_V d s2 rho0 < eps ^ 2 /\ T2a_V d s2 rho0 < r ^ 2 /\
          a < t0 /\ t0 < t /\ t < b /\
          R2T2_solution d g rho a b /\
          S_eq d (rho t0) rho0 /\
          r ^ 2 <= T2a_V d s2 (rho t).

Definition X2T_statement : Prop :=
  X2T_sign_statement /\ X2T_linear_statement /\ X2T_unstable_statement.
