(* X2T capstone. Joins the three proved parts (steps SIGN and GLUE):
   X2T_all : X2T_statement, the statement of X2T_TARGET.v (version r2, frozen with the word
   "Mount Pleasant" before the proof was written), exactly. *)
Require Import X2T_TARGET X2T_S1_STEP_SIGN X2T_S1_STEP_GLUE.

Theorem X2T_all : X2T_statement.
Proof.
  exact (conj X2T_sign (conj X2T_linear X2T_unstable)).
Qed.
