(* BURES-2a proof (step LIMIT): Part 2 of the frozen BURES2a_TARGET.v (r2, word "Chex Flex").
   For d >= 2, every real g and every logarithm Lf p (S_matlog, 0 < p < 1),
   Re F_00 / sqrt p -> BURES2a_C d as p -> 0 from the right.

   Route, as in the frozen header. Write s = sqrt p and t = F8_t_of (INR d) = 1/(d - 1).
   (1) rate_eq: for 0 < p < 1, by R2_tangent (at index 0, R2_dir is 1) and R2_identity,
       rate = 4 (1 - p) (s Q(s,t) - g s F3L_L(s,t)). Only values 0 < p < 1 are used.
   (2) sQ_eq: for 0 < s < 1, s Q(s,t) = E(s,t) = 1 + (B + s A Bp)/T^2 (T > 0 there, T_pos).
       E is continuous at s = 0 (E_cont) with E(0,t) = 1 + t^2/(2 + t^2)^2 (E_0).
       No value of s Q at s = 0 is used.
   (3) F3L_split: for 0 < p < 1, s F3L_L(s,t) = s ln p - s ln(t (1 - p)).
       sqrt_ln_lim: s ln p -> 0 as p -> 0+ (through Coquelicot's is_lim_div_ln_p, with y = sqrt(1/p) -> +oo).
       N_cont: p -> s ln(t (1 - p)) is continuous at 0 (t > 0), with value 0 there.
   (4) BURES2a_limit: on (0, 1) the rate equals Ac p - Bc p (s ln p), with Ac, Bc continuous at 0;
       the limit is Ac 0 - Bc 0 * 0 = 4 (1 + t^2/(2 + t^2)^2), and t^2 = BURES2a_B0 d gives BURES2a_C d.

   Closed results used: R2_tangent, R2_identity (R2_PROOF, published v1.9); definitions from SPEC_TARGET,
   R2_TARGET, F3_C3_FULL (u, A, B, Bp, T, Q, F), F3L_REPAIRED (F3L_L), F8_TARGET (F8_t_of);
   Coquelicot and the Coq standard library for limits, continuity, sqrt and ln. *)

From Coq Require Import Reals Lra Lia Psatz.
From Coquelicot Require Import Coquelicot.
Require Import SPEC_TARGET LEM2_TARGET F3_C3_FULL F3L_REPAIRED F8_TARGET R2_TARGET R2_PROOF BURES2a_TARGET.
Open Scope R_scope.

(* (1) the rate on (0, 1), through R2_tangent and R2_identity *)
Lemma rate_eq d g Lf p : (2 <= d)%nat -> 0 < p < 1 -> S_matlog d (M_coaxial d p) (Lf p) ->
  BURES2a_rate d g Lf p =
  4 * (1 - p) * (sqrt p * Q (sqrt p) (F8_t_of (INR d)) - g * (sqrt p * F3L_L (sqrt p) (F8_t_of (INR d)))).
Proof.
  intros Hd Hp HL. unfold BURES2a_rate.
  assert (H0 : (0 < d)%nat) by lia.
  rewrite (R2_tangent d g p (Lf p) Hd Hp HL 0%nat 0%nat H0 H0).
  unfold S_diag, R2_dir. simpl.
  rewrite (R2_identity d g p Hd Hp).
  assert (Hs : 0 < sqrt p) by (apply sqrt_lt_R0; lra).
  assert (Hpp : p = sqrt p * sqrt p) by (rewrite sqrt_sqrt; lra).
  replace (4 * p) with (4 * (sqrt p * sqrt p)) by (rewrite <- Hpp; ring).
  field. lra.
Qed.

(* (2) the rational expression E, equal to s Q for 0 < s < 1 *)
Definition E (t s : R) : R := 1 + (B s t + s * A s * Bp s t) / (T s t) ^ 2.

Lemma T_pos s t : s < 1 -> 0 < T s t.
Proof. intros Hs. unfold T, A, B. nra. Qed.

Lemma sQ_eq t s : 0 < s < 1 -> s * Q s t = E t s.
Proof.
  intros Hs. unfold E, Q. assert (HT := T_pos s t (proj2 Hs)). field. lra.
Qed.

Lemma E_cont t : continuous (E t) 0.
Proof.
  apply (@ex_derive_continuous R_AbsRing R_NormedModule (E t) 0).
  unfold E, T, A, B, Bp, u. auto_derive. nra.
Qed.

Lemma E_0 t : E t 0 = 1 + t ^ 2 / (2 + t ^ 2) ^ 2.
Proof. unfold E, T, A, B, Bp, u. assert (0 < 2 + t ^ 2) by nra. field. lra. Qed.

(* (3) the logarithmic term *)
Lemma F3L_split t p : 0 < t -> 0 < p < 1 ->
  sqrt p * F3L_L (sqrt p) t = sqrt p * ln p - sqrt p * ln (t * (1 - p)).
Proof.
  intros Ht Hp. unfold F3L_L, F.
  assert (Hsq : sqrt p ^ 2 = p) by (simpl; rewrite Rmult_1_r, sqrt_sqrt; lra).
  assert (Hss : sqrt p * sqrt p = p) by (rewrite sqrt_sqrt; lra).
  rewrite Hsq, Hss. unfold Rdiv.
  rewrite ln_mult, ln_Rinv; try (apply Rinv_0_lt_compat); nra.
Qed.

(* sqrt p * ln p -> 0 as p -> 0+ *)
Lemma sqrt_ln_lim : filterlim (fun p => sqrt p * ln p) (at_right 0) (locally 0).
Proof.
  apply filterlim_ext_loc with (fun p => -2 * (ln (sqrt (/ p)) / sqrt (/ p))).
  - exists (mkposreal 1 Rlt_0_1). intros p _ Hp.
    assert (Hs : 0 < sqrt p) by (apply sqrt_lt_R0; lra).
    assert (Hl : ln p = 2 * ln (sqrt p)).
    { rewrite <- (sqrt_sqrt p) at 1 by lra. rewrite ln_mult by lra. ring. }
    rewrite sqrt_inv, ln_Rinv by lra. rewrite Hl. field. lra.
  - replace (locally 0) with (locally (-2 * 0)) by (f_equal; ring).
    apply (filterlim_comp _ _ _ (fun p => ln (sqrt (/ p)) / sqrt (/ p)) (fun z => -2 * z) _ (locally 0)).
    + apply (filterlim_comp _ _ _ (fun p => sqrt (/ p)) (fun y => ln y / y) _ (Rbar_locally p_infty)).
      * apply (filterlim_comp _ _ _ Rinv sqrt _ (Rbar_locally p_infty)).
        -- exact filterlim_Rinv_0_right.
        -- exact filterlim_sqrt_p.
      * exact is_lim_div_ln_p.
    + apply (continuous_mult (fun _ => -2) (fun z => z)); [apply continuous_const | apply continuous_id].
Qed.

(* sqrt p * ln (t (1 - p)) is continuous at 0 when t > 0 *)
Lemma N_cont t : 0 < t -> continuous (fun p => sqrt p * ln (t * (1 - p))) 0.
Proof.
  intros Ht. apply (continuous_mult (fun p => sqrt p) (fun p => ln (t * (1 - p)))).
  - apply continuity_pt_filterlim. apply continuity_pt_sqrt. lra.
  - apply (@ex_derive_continuous R_AbsRing R_NormedModule (fun p => ln (t * (1 - p))) 0).
    auto_derive. nra.
Qed.

(* small limit tools *)
Lemma lim_plus {X} {F : (X -> Prop) -> Prop} {FF : Filter F} (f h : X -> R) (a b : R) :
  filterlim f F (locally a) -> filterlim h F (locally b) ->
  filterlim (fun x => f x + h x) F (locally (a + b)).
Proof.
  intros Hf Hh.
  eapply filterlim_comp_2; [exact Hf | exact Hh | exact (@filterlim_plus R_AbsRing R_NormedModule a b)].
Qed.

Lemma lim_mult {X} {F : (X -> Prop) -> Prop} {FF : Filter F} (f h : X -> R) (a b : R) :
  filterlim f F (locally a) -> filterlim h F (locally b) ->
  filterlim (fun x => f x * h x) F (locally (a * b)).
Proof.
  intros Hf Hh. eapply filterlim_comp_2; [exact Hf | exact Hh | exact (@filterlim_mult R_AbsRing a b)].
Qed.

Lemma cont_right (f : R -> R) : continuous f 0 -> filterlim f (at_right 0) (locally (f 0)).
Proof. intros Hc. eapply filterlim_filter_le_1; [apply filter_le_within | exact Hc]. Qed.

(* (4) Part 2 *)
Theorem BURES2a_limit : BURES2a_limit_statement.
Proof.
  intros d g Lf Hd HL.
  set (t := F8_t_of (INR d)).
  assert (Hx : 1 < INR d) by (apply lt_1_INR; lia).
  assert (Ht : 0 < t) by (unfold t, F8_t_of; apply Rdiv_lt_0_compat; lra).
  set (Ac := fun p => 4 * (1 - p) * (E t (sqrt p) + g * (sqrt p * ln (t * (1 - p))))).
  set (Bc := fun p => 4 * g * (1 - p)).
  (* on 0 < p < 1 the rate equals Ac p - Bc p * (sqrt p * ln p) *)
  apply filterlim_ext_loc with (fun p => Ac p - Bc p * (sqrt p * ln p)).
  - exists (mkposreal 1 Rlt_0_1). intros p Hb Hp.
    assert (Hp1 : p < 1).
    { unfold ball in Hb; simpl in Hb; unfold AbsRing_ball, abs, minus, plus, opp in Hb; simpl in Hb.
      apply Rabs_lt_between in Hb. lra. }
    rewrite (rate_eq d g Lf p Hd (conj Hp Hp1) (HL p (conj Hp Hp1))).
    fold t. rewrite (F3L_split t p Ht (conj Hp Hp1)).
    assert (Hs : 0 < sqrt p < 1).
    { split; [apply sqrt_lt_R0; lra|]. rewrite <- sqrt_1. apply sqrt_lt_1; lra. }
    rewrite (sQ_eq t (sqrt p) Hs). unfold Ac, Bc. ring.
  - (* the limit value is BURES2a_C d *)
    replace (BURES2a_C d) with (Ac 0 - Bc 0 * 0).
    2:{ unfold Ac, Bc. rewrite sqrt_0, E_0. unfold BURES2a_C, BURES2a_B0, t, F8_t_of.
        field. split; [lra | nra]. }
    unfold Rminus at 1.
    apply lim_plus.
    + apply cont_right. unfold Ac.
      apply (continuous_mult (fun p => 4 * (1 - p))
               (fun p => E t (sqrt p) + g * (sqrt p * ln (t * (1 - p))))).
      * apply (@ex_derive_continuous R_AbsRing R_NormedModule (fun p => 4 * (1 - p)) 0).
        auto_derive. easy.
      * apply (continuous_plus (fun p => E t (sqrt p)) (fun p => g * (sqrt p * ln (t * (1 - p))))).
        -- apply (continuous_comp sqrt (E t)).
           ++ apply continuity_pt_filterlim. apply continuity_pt_sqrt. lra.
           ++ rewrite sqrt_0. apply E_cont.
        -- apply (continuous_mult (fun _ => g) (fun p => sqrt p * ln (t * (1 - p)))).
           ++ apply continuous_const.
           ++ apply N_cont. exact Ht.
    + replace (- (Bc 0 * 0)) with (- Bc 0 * 0) by ring.
      apply filterlim_ext with (fun p => (- Bc p) * (sqrt p * ln p)); [intros p; ring|].
      apply (lim_mult (fun p => - Bc p) (fun p => sqrt p * ln p)).
      * apply cont_right. unfold Bc.
        apply (@ex_derive_continuous R_AbsRing R_NormedModule (fun p => - (4 * g * (1 - p))) 0).
        auto_derive. easy.
      * exact sqrt_ln_lim.
Qed.
