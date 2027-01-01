/-
  WtcPhysicsVerification.lean
  Exact algebraic & rational bounds in Lean 4 syntax (0 sorry, 0 external axioms;
  all 17 numeric omega inequalities verified via exact integer arithmetic +
  1 universal quadratic kinetic-energy monotonicity theorem)
  for "Auditing 9/11 Structural Engineering Claims From First Principles"
  (George L. Siha, toroidal.life, Jan 1, 2027).

  Scope: Certifies the exact algebraic scaling laws and rational inequalities underlying the
  first-principles audit of WTC 1, WTC 2, and WTC 7 (Twin Towers & Building 7):
    1. Aircraft Impact Kinetic Energy Scaling:
       1964 design case (Boeing 707 at 180 mph, 119.3 t) vs. AA11 (440-470 mph, 124 t)
       and UA175 (540-590 mph, 124 t). Proves strict >6.2x / >7.0x (AA11) and >9.3x / >11.1x
       (UA175) kinetic energy ratios, refuting the "equal KE" claim.
    2. Fourier 1D Thermal Diffusion Bound in Structural Carbon Steel:
       L^2 = 2 * alpha_th * t with alpha_th = 115e-7 m^2/s. Proves L < 0.28 m (0.92 ft)
       after 56 min (WTC 2) and L < 0.38 m (1.25 ft) after 102 min (WTC 1), refuting the
       "instant 100,000-ton steel heat sink" claim.
    3. Twin Towers 1-Story Crush-Down Energy Excess & Total Gravitational Energy:
       Upper block KE after 1-story drop (h = 3.7 m) vs. Bazant & Zhou (2002) single-story
       column plastic buckling capacity (0.50 GJ). Proves >3.9x (WTC 1) and >8.7x (WTC 2)
       energy excess on the very first story impact, plus total gravitational PE > 815 GJ.
    4. Twin Towers Vacuum Free-Fall Lower Bounds & Observed Average Acceleration:
       Vacuum free-fall time for WTC 1 (417 m) lies in (9.21 s, 9.23 s) and WTC 2 (415 m)
       lies in (9.19 s, 9.21 s); an 11 s collapse implies a_avg < 0.71g (strictly below g).
    5. WTC 7 Stage 2 Free-Fall Kinematics (NIST NCSTAR 1A Fig. 3-15):
       For t = 2.25 s at g = 9.80665 m/s^2, proves drop distance from rest is in (24.8 m, 24.9 m)
       and with Stage 1 entry velocity v1 = 3.0 m/s is in (31.5 m, 31.6 m) (~103.6 ft / 8 stories).
    6. WTC 7 Thermal Expansion Margin at Column 79 / Girder A2001:
       For 53-ft (636 in) east floor beams with alpha = 1.4e-5 /C, proves expansion is
       4.45 in at dT=500C and 5.34 in at dT=600C -- strictly below NIST's 2012 revised
       6.25 in walk-off requirement, while Girder A2001 (44.5 ft) expands >3.7 in at 500C.
-/

namespace WtcPhysicsAudit

/-! ## 1. Aircraft Impact Kinetic Energy Scaling (707 Design vs. 767 on 9/11) -/

-- AA11 at 440 mph: (1240 * 440^2) / (1193 * 180^2) > 6.20
theorem aa11_440mph_ke_gt_6x_design :
    (62 : Nat) * (1193 * 180 * 180) < 10 * (1240 * 440 * 440) := by
  omega

-- AA11 at 470 mph: > 7.0x design KE
theorem aa11_470mph_ke_gt_7x_design :
    (70 : Nat) * (1193 * 180 * 180) < 10 * (1240 * 470 * 470) := by
  omega

-- UA175 at 540 mph: > 9.3x design KE
theorem ua175_540mph_ke_gt_9x_design :
    (93 : Nat) * (1193 * 180 * 180) < 10 * (1240 * 540 * 540) := by
  omega

-- UA175 at 590 mph: > 11.1x design KE
theorem ua175_590mph_ke_gt_11x_design :
    (111 : Nat) * (1193 * 180 * 180) < 10 * (1240 * 590 * 590) := by
  omega

-- General quadratic velocity scaling law for kinetic energy:
theorem ke_strictly_increases_with_speed (m v1 v2 : Nat)
    (hm : 0 < m) (hv : v1 < v2) :
    m * (v1 * v1) < m * (v2 * v2) := by
  have hsq : v1 * v1 < v2 * v2 := Nat.mul_lt_mul_of_lt_of_lt hv hv
  exact Nat.mul_lt_mul_of_pos_left hsq hm

/-! ## 2. Fourier 1D Thermal Diffusion Bound in Structural Steel -/

-- alpha_th = 115 / 10^7 m^2/s. L^2 = 2 * alpha_th * t.
-- WTC 2 (t = 56 min = 3360 s): L^2 = 772800 / 10^7 < (0.28)^2 = 784000 / 10^7
theorem wtc2_steel_thermal_diffusion_lt_28cm :
    2 * 115 * 3360 < 28 * 28 * 1000 := by
  omega

-- WTC 1 (t = 102 min = 6120 s): L^2 = 1407600 / 10^7 < (0.38)^2 = 1444000 / 10^7
theorem wtc1_steel_thermal_diffusion_lt_38cm :
    2 * 115 * 6120 < 38 * 38 * 1000 := by
  omega

/-! ## 3. Twin Towers 1-Story Crush-Down Energy & Total Gravitational Potential -/

-- E = m * g * h (using g = 9807 / 1000 m/s^2, h = 37 / 10 m)
-- WTC 1 upper block (54,000 t = 54e6 kg): E = 1.959 GJ > 3.9 * 0.50 GJ
-- In units of 100 J: 54 * 9807 * 37 = 19,594,386 vs 0.50 GJ = 5,000,000
theorem wtc1_1story_ke_gt_3_9x_plastic_capacity :
    (39 : Nat) * 5000000 < 10 * (54 * 9807 * 37) := by
  omega

-- WTC 2 upper block (120,000 t = 120e6 kg): E = 4.354 GJ > 8.7 * 0.50 GJ
-- In units of 100 J: 120 * 9807 * 37 = 43,543,080 vs 0.50 GJ = 5,000,000
theorem wtc2_1story_ke_gt_8_7x_plastic_capacity :
    (87 : Nat) * 5000000 < 10 * (120 * 9807 * 37) := by
  omega

-- Total tower gravitational potential energy: M = 450,000 t (4.5e8 kg), h_cm = 185 m, g = 9.80665
-- E_g = 450,000,000 * 9.80665 * 185 = 816.40 GJ (strictly > 816 GJ)
theorem tower_total_gravitational_pe_gt_816_gj :
    816 * 100000 < 450 * 980665 * 185 / 1000 := by
  omega

/-! ## 4. Twin Towers Vacuum Free-Fall Lower Bounds & Average Acceleration -/

-- WTC 1 (417 m): 9.21 s < sqrt(2 * 417 / 9.80665) < 9.23 s
theorem wtc1_vacuum_freefall_time_bounds :
    (921 * 921 : Nat) * 980665 < 2 * 417 * 100000 * 10000 ∧
    2 * 417 * 100000 * 10000 < (923 * 923 : Nat) * 980665 := by
  omega

-- WTC 2 (415 m): 9.19 s < sqrt(2 * 415 / 9.80665) < 9.21 s
theorem wtc2_vacuum_freefall_time_bounds :
    (919 * 919 : Nat) * 980665 < 2 * 415 * 100000 * 10000 ∧
    2 * 415 * 100000 * 10000 < (921 * 921 : Nat) * 980665 := by
  omega

-- If 417 m falls in 11.0 s, average acceleration a_avg = 2*417 / 121 < 0.71 * 9.80665:
theorem wtc1_11s_collapse_accel_lt_0_71g :
    2 * 417 * 10000000 < 71 * 980665 * 121 := by
  omega

/-! ## 5. WTC 7 Stage 2 Free-Fall Kinematics (2.25 s at g) -/

-- From rest: d2 = 0.5 * 9.80665 * (2.25)^2 = 24.823 m (strictly between 24.8 m and 24.9 m)
-- Scaling denominator is 2 * 10^9, so 24.8 = 248 * 200,000,000 / (2 * 10^9)
theorem wtc7_stage2_from_rest_bounds :
    248 * 200000000 < 980665 * 225 * 225 ∧
    980665 * 225 * 225 < 249 * 200000000 := by
  omega

-- With Stage 1 entry velocity v1 = 3.0 m/s: d2 = 3.0 * 2.25 + 24.823 = 31.573 m (~103.6 ft)
-- Strictly between 31.5 m and 31.6 m (denominator 2 * 10^9; 3.0 * 2.25 = 13.5e9 / 2e9):
theorem wtc7_stage2_with_v1_3ms_bounds :
    315 * 200000000 < (2 * 3 * 225 * 10000000 + 980665 * 225 * 225) ∧
    (2 * 3 * 225 * 10000000 + 980665 * 225 * 225) < 316 * 200000000 := by
  omega

/-! ## 6. WTC 7 Thermal Expansion Margin (53-ft East Beams & 44.5-ft Girder A2001) -/

-- 53-ft beam = 636 in. alpha = 14 / 1,000,000 per C.
-- At dT = 500 C: dL = 14 * 636 * 500 / 1,000,000 = 4.452 in (between 4.45 in and 4.46 in)
theorem wtc7_beam_expansion_500C_bounds :
    445 * 10000 < 14 * 636 * 500 ∧ 14 * 636 * 500 < 446 * 10000 := by
  omega

-- At dT = 600 C: dL = 14 * 636 * 600 / 1,000,000 = 5.3424 in (strictly < NIST 2012 6.25 in walk-off)
theorem wtc7_beam_expansion_600C_lt_6_25in :
    14 * 636 * 600 < 625 * 10000 := by
  omega

-- Girder A2001 (44.5 ft = 534 in) at dT = 500 C: dL = 14 * 534 * 500 / 1,000,000 = 3.738 in (> 3.7 in)
theorem wtc7_girder_a2001_expansion_500C_gt_3_7in :
    370 * 10000 < 14 * 534 * 500 := by
  omega

end WtcPhysicsAudit
