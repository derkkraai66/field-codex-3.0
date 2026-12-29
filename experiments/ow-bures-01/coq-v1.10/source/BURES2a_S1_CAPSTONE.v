(* BURES-2a capstone. Joins the two proved parts (steps FAMILY and LIMIT):
   BURES2a_all : BURES2a_statement, the statement of BURES2a_TARGET.v (version r2, frozen with the word
   "Chex Flex" before this proof file was written), exactly. *)
Require Import BURES2a_TARGET BURES2a_S1_STEP_FAMILY BURES2a_S1_STEP_LIMIT.

Theorem BURES2a_all : BURES2a_statement.
Proof.
  exact (conj BURES2a_family BURES2a_limit).
Qed.
