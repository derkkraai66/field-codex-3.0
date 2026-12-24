(* X2T proof (step SIGN): Part 1 of the frozen X2T_TARGET.v (r2, word "Mount Pleasant"):
   W(s2, d) > 0 at the middle resting point of the open three-state window.

   Route: for d >= 4223 > dc, F8_regimes gives two zeros r1 < r2 of W with W > 0 strictly
   between them; F9_Gamma_shape gives Gamma strictly decreasing on both outer branches.
   s1 < s2 <= r1 would give Gamma(s2) < Gamma(s1); r2 <= s2 < s3 would give
   Gamma(s3) < Gamma(s2); both contradict Gamma(si) = g. So r1 < s2 < r2.
   The same pattern as the published T2fB_S1_STEP_STABLE.v (outer points).

   Closed results used: Dimension_Threshold_Formal (DIMENSION_THRESHOLD_CAPSTONE),
   dlo_bounds and INR_ge_4223 (MCOUNT_PROOF, a proof module, as in T2fB_S1_STEP_STABLE.v). *)

From Coq Require Import Reals Lra.
Require Import F8_TARGET F9_TARGET COR_TARGET DIMENSION_THRESHOLD_CAPSTONE
               MCOUNT_PROOF T2fE_TARGET X2T_TARGET.
Open Scope R_scope.

Theorem X2T_sign : X2T_sign_statement.
Proof.
  intros d g s1 s2 s3 Hts.
  destruct Hts as (Hd & _ & _ & Hs12 & Hs23 & [Hp1 Hgam1] & [Hp2 Hgam2] & [Hp3 Hgam3]).
  destruct DIMENSION_THRESHOLD_CAPSTONE.Dimension_Threshold_Formal
    as (Hthresh & _ & _ & _ & Hshape).
  destruct Hthresh as (dc & Hbr & Hreg).
  pose proof MCOUNT_PROOF.dlo_bounds as [_ Hdhi].
  pose proof (MCOUNT_PROOF.INR_ge_4223 d Hd) as HdR.
  assert (Hdc_lt_d : dc < INR d) by (destruct Hbr; lra).
  destruct (Hshape dc Hbr Hreg) as [_ Hshape_gt].
  destruct Hreg as (_ & _ & _ & Habove).
  destruct (Habove (INR d) Hdc_lt_d)
    as (r1 & r2 & Hr12 & Hpr1 & Hpr2 & Hwr1 & Hwr2 & _ & Hw_mid & _).
  destruct (Hshape_gt (INR d) r1 r2 Hdc_lt_d Hr12 Hpr1 Hpr2 Hwr1 Hwr2)
    as (Hdec_left & _ & Hdec_right).
  assert (Hr1_lt_s2 : r1 < s2).
  { destruct (Rle_or_lt s2 r1) as [Hle | Hlt]; [| exact Hlt].
    pose proof (Hdec_left s1 s2 Hp1 (conj Hs12 Hle)) as Hcontra. lra. }
  assert (Hs2_lt_r2 : s2 < r2).
  { destruct (Rle_or_lt r2 s2) as [Hle | Hlt]; [| exact Hlt].
    pose proof (Hdec_right s2 s3 Hp3 (conj Hle Hs23)) as Hcontra. lra. }
  exact (Hw_mid s2 (conj Hr1_lt_s2 Hs2_lt_r2)).
Qed.
