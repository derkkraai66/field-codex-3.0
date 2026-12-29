(* X2T proof (step GLUE): Parts 2 and 3 of the frozen X2T_TARGET.v (r2, word
   "Mount Pleasant"), from Part 1 (step SIGN) and closed results at s = s2.

   Closed results used: Directional_Rates_Formal (R2B_CAPSTONE; its R2B_classification
   conjunct), Jacobian_Formal (R2J_CAPSTONE; its R2J_exists and R2J_rates conjuncts),
   R2J_rest_range (R2J_PROOF, a proof module: 1 / d < s^2 < 1 at a resting point),
   T2a3_Instability_Formal (T2a3_CAPSTONE). *)

From Coq Require Import Reals Lia.
Require Import SPEC_TARGET F8_TARGET R2C_TARGET R2B_TARGET R2J_TARGET R2T2_TARGET
               T2a_TARGET T2fE_TARGET T2a3_TARGET X2T_TARGET
               R2B_CAPSTONE R2J_CAPSTONE R2J_PROOF T2a3_CAPSTONE X2T_S1_STEP_SIGN.
Open Scope R_scope.

Theorem X2T_linear : X2T_linear_statement.
Proof.
  intros d g s1 s2 s3 Hts.
  pose proof (X2T_sign d g s1 s2 s3 Hts) as HW.
  destruct Hts as (Hd & Hg & _ & _ & _ & _ & Hr2 & _).
  assert (Hd4 : (4 <= d)%nat) by lia.
  assert (Hd2 : (2 <= d)%nat) by lia.
  destruct Directional_Rates_Formal as (_ & _ & _ & _ & _ & Hcls).
  destruct (Hcls d g s2 Hd4 Hg Hr2) as (Hlb & Hlc & _ & _ & HKW & _).
  destruct Jacobian_Formal as (_ & _ & Hex & _ & Hrates & _ & _).
  pose proof (R2J_PROOF.R2J_rest_range d g s2 Hd2 Hr2) as Hrange.
  split.
  { destruct (Hex d g (s2 ^ 2) Hd2 Hrange) as (J & HJ & _). exists J. exact HJ. }
  split; [exact (HKW HW) |].
  split; [exact Hlb |].
  split; [exact Hlc |].
  intros J HJ.
  destruct (Hrates d g s2 J Hd2 Hg Hr2 HJ) as (Hblock & Hcoup & Hline).
  split; [exact (Hline Hd4) |].
  split; [exact Hblock | exact Hcoup].
Qed.

Theorem X2T_unstable : X2T_unstable_statement.
Proof.
  intros d g s1 s2 s3 Hts.
  pose proof (X2T_sign d g s1 s2 s3 Hts) as HW.
  destruct Hts as (Hd & Hg & _ & _ & _ & _ & Hr2 & _).
  assert (Hd4 : (4 <= d)%nat) by lia.
  exact (T2a3_CAPSTONE.T2a3_Instability_Formal d g s2 Hd4 Hg Hr2 HW).
Qed.
