(* BURES-2a proof (step FAMILY): Part 1 of the frozen BURES2a_TARGET.v (r2, word "Chex Flex").
   For d >= 2 and 0 < p < 1, the coaxial state M_coaxial d p is a full-rank density matrix and has a
   logarithm. The logarithm is the diagonal one, R2_log d p = S_diag (ln (L2_lam d p i)).

   Closed results used: coax_density, coax_diag, lam_pos and diag_matlog (MCOUNT_PROOF, published v1.9).
   This also shows that the hypothesis of Part 2 can be met: Lf p := R2_log d p (lemma BURES2a_log_witness). *)

From Coq Require Import Reals.
Require Import SPEC_TARGET LEM2_TARGET R2_TARGET MCOUNT_PROOF BURES2a_TARGET.
Open Scope R_scope.

(* R2_log d p is a logarithm of M_coaxial d p, for every 0 < p < 1. *)
Lemma BURES2a_log_witness d p : (2 <= d)%nat -> 0 < p < 1 ->
  S_matlog d (M_coaxial d p) (R2_log d p).
Proof.
  intros Hd Hp. rewrite coax_diag. unfold R2_log.
  apply diag_matlog. intros i _. apply lam_pos; assumption.
Qed.

Theorem BURES2a_family : BURES2a_family_statement.
Proof.
  intros d p Hd Hp. split.
  - apply coax_density; assumption.
  - exists (R2_log d p). apply BURES2a_log_witness; assumption.
Qed.
