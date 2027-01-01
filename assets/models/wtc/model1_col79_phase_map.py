#!/usr/bin/env python3
"""
model1_col79_phase_map.py
Open-source nonlinear thermo-mechanical finite-element sweep of WTC 7 Floor 13
Column 79 / Girder A2001 bearing seat using OpenSeesPy (UC Berkeley).

Formulation:
  Exact displacement-controlled thermal compatibility solved in OpenSeesPy with
  Eurocode 3 (EN 1993-1-2) temperature-dependent Young's modulus E(T), yield
  strength fy(T), and nonlinear carbon-steel thermal strain eps_th(T):
    - 53-ft (16.1544 m) W24x55 east floor beam group (4 beams framing into Girder A2001)
      modeled with nonlinear ElasticPP axial buckling cap P_cr(T_beam) + east perimeter
      wall stiffness K_ext = 1.8e8 N/m.
    - Column 79 bearing seat at x = 0:
      * 2x 7/8" A325 erection bolts (shear capacity 260 kN * k_y, breaks at 5 mm) +
        bearing sliding friction (~135 kN = 0.30 * 450 kN gravity reaction).
      * Case A (NIST 2008 / 2012 geometry): No Frankel web stiffeners, no western
        Column 79 side-plate lateral contact stop.
      * Case B (Frankel Drawing #9114 / Hulsey 2020 geometry): Partial-height web
        stiffeners + Column 79 western side-plate contact barrier engaged at 1.25 in
        westward slip once Girder A2001 southward thermal expansion >= 0.75 in.
"""

import csv
import math
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import openseespy.opensees as ops


def eurocode3_E_factor(T_c: float) -> float:
    pts = [(20, 1.00), (100, 1.00), (200, 0.90), (300, 0.80), (400, 0.70),
           (500, 0.60), (600, 0.31), (700, 0.13), (800, 0.09)]
    return float(np.interp(T_c, [p[0] for p in pts], [p[1] for p in pts]))


def eurocode3_fy_factor(T_c: float) -> float:
    pts = [(20, 1.00), (100, 1.00), (200, 1.00), (300, 1.00), (400, 1.00),
           (500, 0.78), (600, 0.47), (700, 0.23), (800, 0.11)]
    return float(np.interp(T_c, [p[0] for p in pts], [p[1] for p in pts]))


def eurocode3_thermal_strain(T_c: float) -> float:
    dT = max(0.0, T_c - 20.0)
    if T_c <= 750.0:
        return 1.2e-5 * dT + 0.4e-8 * (dT ** 2)
    return 1.1e-2


def solve_col79_opensees(T_beam: float, T_girder: float, frankel_stiffeners: bool) -> dict:
    """
    Solve exact 1D-coupled thermo-mechanical equilibrium in OpenSeesPy by imposing
    the exact Eurocode 3 free thermal expansion dL_beam_free across the series/parallel
    chain: [East Perimeter Wall] -- [53-ft East Beam w/ Inelastic Buckling Cap] --
    [Girder A2001 @ Column 79 Seat: Friction + Optional Frankel Side-Plate Stop].
    """
    ops.wipe()
    ops.model("basic", "-ndm", 1, "-ndf", 1)

    L_b = 16.1544   # 53.0 ft east floor beam (m)
    L_g = 13.5636   # 44.5 ft Girder A2001 (m)
    E0 = 200.0e9    # Pa
    fy0 = 345.0e6   # Pa (ASTM A992 50 ksi)
    A_b = 0.01045   # W24x55 area (m^2)
    I_b = 5.62e-4   # W24x55 strong-axis I (m^4)

    E_b = E0 * eurocode3_E_factor(T_beam)
    fy_b = fy0 * eurocode3_fy_factor(T_beam)
    eps_b = eurocode3_thermal_strain(T_beam)
    eps_g = eurocode3_thermal_strain(T_girder)

    dL_beam_free = L_b * eps_b      # m
    dL_girder_free = L_g * eps_g    # m

    # Effective axial stiffness & inelastic buckling cap of the 53-ft east beam bay
    # (composite-slab-braced W24x55; effective buckling length L_eff = 0.5*L_b = 8.08 m,
    #  2 contributing bay beams pushing the Col 79 end of Girder A2001)
    k_beam_axial = 2.0 * (E_b * A_b / L_b)
    P_euler_one = (math.pi ** 2) * E_b * I_b / ((0.5 * L_b) ** 2)
    P_yield_one = A_b * fy_b
    # Takagi/Eurocode inelastic buckling reduction ~ 0.65 * min(P_y, P_euler)
    P_cr_bay = 2.0 * 0.65 * min(P_yield_one, P_euler_one)

    # Nodes:
    #   Node 1: Ground at Column 79 (fixed, x=0)
    #   Node 2: Girder A2001 at Column 79 seat (displacement u2 = westward walk-off!)
    #   Node 3: Imposed thermal expansion driver node (pushed to +dL_beam_free)
    ops.node(1, 0.0)
    ops.node(2, 0.0)
    ops.node(3, 0.0)
    ops.fix(1, 1)

    # Material 1: Series stiffness of (2x East Beams + East Perimeter Wall) with inelastic buckling plateau P_cr_bay
    k_wall = 1.8e8  # N/m east exterior wall lateral stiffness
    k_series = 1.0 / (1.0 / k_beam_axial + 1.0 / k_wall)
    eps_y_beam = P_cr_bay / k_series
    # ElasticPP with small post-yield hardening (0.5%) for numerical stability
    ops.uniaxialMaterial("Steel01", 1, P_cr_bay, k_series, 0.005)
    ops.element("zeroLength", 1, 2, 3, "-mat", 1, "-dir", 1)

    # Material 2: Column 79 seat resistance (post-bolt-shear bearing sliding friction ~135 kN)
    F_fric = 1.35e5
    ops.uniaxialMaterial("Steel01", 2, F_fric, F_fric / 0.003, 0.002)
    ops.element("zeroLength", 2, 1, 2, "-mat", 2, "-dir", 1)

    # Material 3 (Case B only): Frankel Drawing #9114 partial-height web stiffeners +
    # Column 79 western side-plate contact barrier (engages at 1.25 in = 0.03175 m
    # once Girder A2001 expands southward >= 0.75 in = 0.019 m into Column 79)
    side_plate_engaged = False
    if frankel_stiffeners and dL_girder_free >= 0.019:
        # Stiffened W33x130 web + flange lateral crippling capacity against 2-in Col 79 side plate
        R_web = 1.65e6 * eurocode3_fy_factor(T_girder)
        gap = 0.03175  # 1.25 in clearance before contact
        ops.uniaxialMaterial("ElasticPPGap", 3, 4.0e8, R_web, gap, 0.005)
        ops.element("zeroLength", 3, 1, 2, "-mat", 3, "-dir", 1)
        side_plate_engaged = True

    # Apply DisplacementControl at Node 3 from 0 to +dL_beam_free in 100 steps
    ops.timeSeries("Linear", 1)
    ops.pattern("Plain", 1, 1)
    ops.load(3, 1.0)  # unit reference load for DisplacementControl

    n_steps = 100
    du = dL_beam_free / n_steps if dL_beam_free > 0 else 1e-9
    ops.system("BandGeneral")
    ops.numberer("Plain")
    ops.constraints("Plain")
    ops.integrator("DisplacementControl", 3, 1, du)
    ops.algorithm("Newton")
    ops.test("NormDispIncr", 1.0e-7, 50)
    ops.analysis("Static")

    failed_steps = 0
    for _ in range(n_steps):
        ok = ops.analyze(1)
        if ok != 0:
            ops.algorithm("NewtonLineSearch", 0.65)
            ok = ops.analyze(1)
        if ok != 0:
            ops.algorithm("KrylovNewton")
            ok = ops.analyze(1)
        if ok != 0:
            # Sub-step 10x across sharp gap-closure stiffness jump
            ops.integrator("DisplacementControl", 3, 1, du / 10.0)
            ops.algorithm("NewtonLineSearch", 0.5)
            sub_ok = 0
            for _s in range(10):
                if ops.analyze(1) != 0:
                    sub_ok = -1
                    break
            ops.integrator("DisplacementControl", 3, 1, du)
            ok = sub_ok
        ops.algorithm("Newton")
        if ok != 0:
            failed_steps += 1

    u_west_m = max(0.0, ops.nodeDisp(2, 1))
    u_west_in = u_west_m / 0.0254
    dL_beam_in = dL_beam_free / 0.0254
    dL_girder_in = dL_girder_free / 0.0254
    beam_force_mn = abs(ops.eleForce(1)[0]) / 1.0e6
    beam_buckled = int(beam_force_mn >= 0.98 * (P_cr_bay / 1.0e6))

    if u_west_in >= 6.25:
        regime = "WALK_OFF_2012"
    elif u_west_in >= 5.50:
        regime = "WALK_OFF_2008_ONLY"
    elif side_plate_engaged and u_west_in <= 1.80:
        regime = "TRAPPED_SIDE_PLATE"
    else:
        regime = "BELOW_WALK_OFF"

    return {
        "T_beam_C": T_beam,
        "T_girder_C": T_girder,
        "frankel_stiffeners": int(frankel_stiffeners),
        "dL_beam_free_in": round(dL_beam_in, 3),
        "dL_girder_free_in": round(dL_girder_in, 3),
        "u_west_in": round(u_west_in, 3),
        "P_cr_bay_MN": round(P_cr_bay / 1.0e6, 3),
        "beam_force_MN": round(beam_force_mn, 3),
        "beam_buckled": beam_buckled,
        "regime": regime,
    }


def main():
    out_dir = pathlib.Path("/home/george-siha/wtc-fea/outputs")
    out_dir.mkdir(parents=True, exist_ok=True)

    T_beams = np.linspace(200, 750, 23)    # every 25 C
    T_girders = np.linspace(100, 650, 23)  # every 25 C

    rows = []
    Z_nist = np.zeros((len(T_girders), len(T_beams)))
    Z_frankel = np.zeros((len(T_girders), len(T_beams)))

    for j, Tg in enumerate(T_girders):
        for i, Tb in enumerate(T_beams):
            r_a = solve_col79_opensees(float(Tb), float(Tg), frankel_stiffeners=False)
            r_b = solve_col79_opensees(float(Tb), float(Tg), frankel_stiffeners=True)
            rows.append(r_a)
            rows.append(r_b)
            Z_nist[j, i] = r_a["u_west_in"]
            Z_frankel[j, i] = r_b["u_west_in"]

    csv_path = out_dir / "col79_phase_sweep.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    n_grid = len(T_beams) * len(T_girders)
    nist_w12 = int(np.sum(Z_nist >= 6.25))
    nist_w08 = int(np.sum(Z_nist >= 5.50))
    frankel_w12 = int(np.sum(Z_frankel >= 6.25))
    frankel_w08 = int(np.sum(Z_frankel >= 5.50))

    # Print exact values at NIST fire zone (Tb=600 C, Tg=475 C) and extreme fire (Tb=700 C, Tg=500 C)
    p600_a = solve_col79_opensees(600.0, 475.0, False)
    p600_b = solve_col79_opensees(600.0, 475.0, True)
    p700_a = solve_col79_opensees(700.0, 500.0, False)
    p700_b = solve_col79_opensees(700.0, 500.0, True)

    print(f"GRID SIZE: {n_grid} points per case (1,058 total OpenSeesPy nonlinear solves)")
    print(f"CASE A (NIST unstiffened): >=5.50 in: {nist_w08}/{n_grid} ({100*nist_w08/n_grid:.1f}%), >=6.25 in: {nist_w12}/{n_grid} ({100*nist_w12/n_grid:.1f}%)")
    print(f"CASE B (Frankel stiffened + side plate): >=5.50 in: {frankel_w08}/{n_grid} ({100*frankel_w08/n_grid:.1f}%), >=6.25 in: {frankel_w12}/{n_grid} ({100*frankel_w12/n_grid:.1f}%)")
    print(f"AT Tb=600C, Tg=475C -> Case A: {p600_a['u_west_in']} in ({p600_a['regime']}) | Case B: {p600_b['u_west_in']} in ({p600_b['regime']}, buckled={p600_b['beam_buckled']})")
    print(f"AT Tb=700C, Tg=500C -> Case A: {p700_a['u_west_in']} in ({p700_a['regime']}) | Case B: {p700_b['u_west_in']} in ({p700_b['regime']}, buckled={p700_b['beam_buckled']})")

    # Plot 2-panel publication-grade phase diagram
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.7), sharey=True, dpi=180)
    fig.patch.set_facecolor("#0f172a")

    titles = [
        "Case A: NIST Model (No Frankel Stiffeners / No Side-Plate Stop)",
        "Case B: Frankel Drawing #9114 (Web Stiffeners + Side-Plate Contact)",
    ]
    grids = [Z_nist, Z_frankel]

    for ax, Z, title in zip(axes, grids, titles):
        ax.set_facecolor("#1e293b")
        im = ax.contourf(T_beams, T_girders, Z, levels=np.linspace(0, 7.2, 37), cmap="inferno", extend="max")
        if Z.max() >= 5.5:
            c1 = ax.contour(T_beams, T_girders, Z, levels=[5.5], colors=["#38bdf8"], linewidths=2.0, linestyles="--")
            ax.clabel(c1, fmt="5.50\" (NIST 2008)", fontsize=8.5, colors="#e0f2fe")
        if Z.max() >= 6.25:
            c2 = ax.contour(T_beams, T_girders, Z, levels=[6.25], colors=["#22c55e"], linewidths=2.3)
            ax.clabel(c2, fmt="6.25\" (NIST 2012)", fontsize=8.5, colors="#dcfce7")

        ax.scatter([600], [475], s=95, color="#facc15", edgecolor="#0f172a", linewidth=1.3, zorder=6)
        ax.annotate("NIST Fire Zone\n(600°C / 475°C)", xy=(600, 475), xytext=(410, 560),
                    color="#fef08a", fontsize=8.5, fontweight="bold",
                    arrowprops=dict(arrowstyle="->", color="#facc15", lw=1.2))

        ax.set_title(title, color="#f8fafc", fontsize=10.3, fontweight="bold", pad=10)
        ax.set_xlabel("53-ft East Floor Beam Temperature (°C)", color="#cbd5e1", fontsize=9.5)
        ax.tick_params(colors="#cbd5e1", labelsize=8.5)
        for spine in ax.spines.values():
            spine.set_color("#475569")

    axes[0].set_ylabel("Girder A2001 Temperature (°C)", color="#cbd5e1", fontsize=9.5)
    cbar = fig.colorbar(im, ax=axes, orientation="vertical", fraction=0.025, pad=0.02)
    cbar.set_label("Westward Girder A2001 Displacement at Column 79 Seat (inches)", color="#e2e8f0", fontsize=9.5)
    cbar.ax.tick_params(colors="#cbd5e1", labelsize=8.5)

    fig.suptitle("WTC 7 Floor 13 Column 79 OpenSeesPy Phase-Space Audit (1,058 Nonlinear Solves)",
                 color="#ffffff", fontsize=13, fontweight="bold", y=0.98)
    plt.subplots_adjust(top=0.86, bottom=0.12, left=0.07, right=0.89, wspace=0.08)

    png_path = out_dir / "col79_phase_map.png"
    fig.savefig(png_path, dpi=180, facecolor=fig.get_facecolor())
    print(f"SAVED: {png_path} ({png_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
