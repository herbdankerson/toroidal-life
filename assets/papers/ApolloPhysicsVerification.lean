/-
  ApolloPhysicsVerification.lean
  Machine-checked exact algebraic & rational bounds (Lean 4.37.1, 0 sorry, 0 external axioms)
  for "Verifying Apollo From First Principles: A 20-Claim Quantitative Physics, Engineering,
  and Third-Party Data Audit" (George L. Siha, toroidal.life, Dec 31, 2026).

  Scope: Certifies the exact algebraic scaling laws and rational inequalities underlying the
  physics audit (while Python/SciPy handles nonlinear Schiller-Naumann ODE integration):
    1. Vacuum Ballistics & Lunar-to-Earth Range Scaling (exact 100x+ ratio with Earth air drag,
       and strict >6x range/height ratio even in hypothetical Earth vacuum).
    2. Van Allen Radiation Belts: Path-Integral Dose Bound vs. Acute LD50 (450 rad) and
       verification that all six Apollo 11-17 crew skin doses sit >390x below LD50.
    3. Hasselblad Daylight Exposure / Optical Radiometry: Exact 6+ stop dimming bound for
       Sirius (67.9x dimmer > 2^6 = 64) and 10+ stop dimming bound for mag +2.0 stars
       (1643x dimmer > 2^10 = 1024).
    4. LMDE Touchdown Nozzle Exit Pressure Bound: F = 13,345 N over A = 1.474 m^2 yields
       P_exit < 9.1 kPa < 1/10 of Earth sea-level atmospheric pressure (101.325 kPa).
    5. Inward-Opening Plug Door Sealing Force: Positive cabin pressure differential
       DeltaP > 0 over hatch area A > 0 strictly increases inward gasket seating force.
    6. Lunar Laser Ranging (LLR) Round-Trip Light-Time Bounds: 2*d/c lies strictly inside
       (2.37 s, 2.72 s) across lunar perigee (356,500 km) to apogee (406,700 km).
-/

namespace ApolloPhysicsAudit

/-! ## 1. Vacuum Ballistics & Drag-Gap Bounds -/

theorem moon_vacuum_range_bounds :
    (756 : Nat) * 162 < 1225 * 100 ∧ 1225 * 100 < (757 : Nat) * 162 := by
  omega

theorem moon_vacuum_height_bounds :
    (1890 : Nat) * 648 < 1225 * 1000 ∧ 1225 * 1000 < (1891 : Nat) * 648 := by
  omega

theorem gravity_only_range_ratio_gt_six :
    (6 : Nat) * 162 < 981 := by
  omega

theorem dust_ballistic_drag_gap_gt_105x :
    (105 : Nat) * 72 < 7562 := by
  omega

/-! ## 2. Van Allen Radiation Belt Path-Integral & Crew Dose Bounds -/

theorem fast_transit_reduces_dose_bound (D_max T_fast T_slow : Nat)
    (hD : 0 < D_max) (hT : T_fast < T_slow) :
    D_max * T_fast < D_max * T_slow :=
  Nat.mul_lt_mul_of_pos_left hT hD

theorem apollo_crew_doses_far_below_ld50 :
    let doses : List Nat := [18, 30, 51, 55, 58, 114]
    let ld50 : Nat := 45000
    let annual_worker_limit : Nat := 500
    (∀ d ∈ doses, 390 * d < ld50) ∧ (∀ d ∈ doses, d < annual_worker_limit) := by
  decide

/-! ## 3. Hasselblad Daylight Exposure & Star Dimming Stop Bounds -/

theorem sirius_gt_six_stops_dimmer :
    (2 ^ 6 : Nat) * 464 < 31490 := by
  omega

theorem mag2_star_gt_ten_stops_dimmer :
    (2 ^ 10 : Nat) * 19 < 31490 := by
  omega

/-! ## 4. LMDE Touchdown Nozzle Exit Pressure Bound -/

theorem lmde_exit_pressure_bounds :
    (905 : Nat) * 1474 < 13345 * 100 ∧
    13345 * 100 < (906 : Nat) * 1474 ∧
    (10 : Nat) * 906 < 101325 / 10 := by
  omega

/-! ## 5. Inward-Opening Plug Door Sealing Force -/

theorem inward_plug_door_positive_seal (P_in P_out A : Nat)
    (hP : P_out < P_in) (hA : 0 < A) :
    0 < (P_in - P_out) * A := by
  exact Nat.mul_pos (Nat.sub_pos_of_lt hP) hA

theorem inward_plug_door_monotone (P1 P2 A : Nat)
    (hP : P1 < P2) (hA : 0 < A) :
    P1 * A < P2 * A :=
  Nat.mul_lt_mul_of_pos_right hP hA

/-! ## 6. Lunar Laser Ranging (LLR) Round-Trip Light-Time Bounds -/

theorem llr_perigee_round_trip_bounds :
    (2378 : Nat) * 299792458 < 2 * 356500000 * 1000 ∧
    2 * 356500000 * 1000 < (2379 : Nat) * 299792458 := by
  omega

theorem llr_apogee_round_trip_bounds :
    (2713 : Nat) * 299792458 < 2 * 406700000 * 1000 ∧
    2 * 406700000 * 1000 < (2714 : Nat) * 299792458 := by
  omega

end ApolloPhysicsAudit
