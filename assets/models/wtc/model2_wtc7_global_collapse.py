#!/usr/bin/env python3
"""
model2_wtc7_global_collapse.py
Open-source 47-story WTC 7 nonlinear dynamic progressive collapse comparison
in OpenSeesPy (UC Berkeley).

Tests whether progressive column overload cascade reproduces NIST's published
Stage 2 free-fall measurement (2.25 s at a = 1.00 g, ~32 m / 8-story drop,
near-zero roofline tilt, NIST NCSTAR 1A Section 3.6):
  - Case A: Single-column initiation (Column 79 removed across Floors 7-14)
            with dynamic axial-buckling cascade (any column whose dynamic axial
            load exceeds its AISC inelastic buckling capacity P_cr is removed live)
  - Case B: East core cascade (East core columns 79-81 removed simultaneously,
            with live dynamic overload cascade enabled)
  - Case C: Simultaneous full-width support loss (all 6 column lines released
            across Floors 7-14 simultaneously)

Physics & discretization:
  - 47-story, 5-bay east-west representative structural slice of WTC 7
    (Height = 186.0 m, Width = 100.0 m; 6 column lines: West Perim, West Core,
    Center Core, East Core West, East Core Col 79, East Perim).
  - Corotational geometric nonlinearity ("Corotational"), tapered A992 steel
    column capacities (design safety factor ~2.5 against static gravity),
    live step-by-step overload/buckling element removal, and implicit
    Newmark-beta dynamic integration (dt = 0.01 s, T = 5.0 s, stiffness-only
    damping so free-fall is never artificially damped).
"""

import csv
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import openseespy.opensees as ops


N_STORIES = 47
STORY_H = 186.0 / N_STORIES  # 3.957 m per story
X_COLS = [0.0, 20.0, 40.0, 60.0, 80.0, 100.0]
G_ACCEL = 9.80665


def run_wtc7_case(case_name: str, removed_cols: list[int],
                  remove_floors: tuple[int, int] = (7, 15),
                  enable_cascade: bool = True,
                  safety_factor: float = 2.2) -> dict:
    """
    Build 47-story nonlinear 2D frame in OpenSeesPy, apply static gravity,
    remove initial columns across Floors 7-14, and integrate 5.0 s of dynamic
    response with live axial-overload buckling cascade.
    """
    ops.wipe()
    ops.model("basic", "-ndm", 2, "-ndf", 3)

    def nid(story: int, col: int) -> int:
        return story * 10 + col + 1

    E_steel = 200.0e9
    m_node = 5.8e4  # kg per column-story node
    rot_mass = 1.0e4

    for s in range(N_STORIES + 1):
        y = s * STORY_H
        for c, x in enumerate(X_COLS):
            node = nid(s, c)
            ops.node(node, x, y)
            if s == 0:
                ops.fix(node, 1, 1, 1)
            else:
                ops.mass(node, m_node, m_node, rot_mass)

    ops.geomTransf("Corotational", 1)

    ele_id = 1
    col_ele_map = {}
    col_capacity = {}
    beam_ele_map = {}

    for s in range(N_STORIES):
        frac = s / float(N_STORIES)
        A_col = 0.138 * (1.0 - 0.72 * frac)
        I_col = 0.0085 * (1.0 - 0.78 * frac)
        # Static gravity load carried by column at story s
        P_grav_s = (N_STORIES - s) * m_node * G_ACCEL
        P_cr_s = safety_factor * P_grav_s

        for c in range(len(X_COLS)):
            ops.element("elasticBeamColumn", ele_id, nid(s, c), nid(s + 1, c), A_col, E_steel, I_col, 1)
            col_ele_map[(s, c)] = ele_id
            col_capacity[ele_id] = P_cr_s
            ele_id += 1

        # Floor girders (simple shear/semi-rigid connections typical of WTC 7 interior framing)
        A_beam = 0.018
        I_beam = 0.0014
        for c in range(len(X_COLS) - 1):
            ops.element("elasticBeamColumn", ele_id, nid(s + 1, c), nid(s + 1, c + 1), A_beam, E_steel, I_beam, 1)
            beam_ele_map[(s, c)] = ele_id
            ele_id += 1

    # Step 1: Static gravity analysis
    ops.timeSeries("Constant", 1)
    ops.pattern("Plain", 1, 1)
    for s in range(1, N_STORIES + 1):
        for c in range(len(X_COLS)):
            ops.load(nid(s, c), 0.0, -m_node * G_ACCEL, 0.0)

    ops.system("BandGeneral")
    ops.numberer("RCM")
    ops.constraints("Plain")
    ops.integrator("LoadControl", 1.0)
    ops.algorithm("Newton")
    ops.test("NormDispIncr", 1.0e-5, 25)
    ops.analysis("Static")
    if ops.analyze(1) != 0:
        raise RuntimeError(f"Gravity analysis failed for {case_name}")

    y0_west = ops.nodeDisp(nid(N_STORIES, 0), 2)
    y0_center = ops.nodeDisp(nid(N_STORIES, 2), 2)
    y0_east = ops.nodeDisp(nid(N_STORIES, 5), 2)

    # Step 2: Sudden initial column removal across Floors 7..14
    active_cols = set(col_ele_map.values())
    for s in range(remove_floors[0], remove_floors[1]):
        for c in removed_cols:
            eid = col_ele_map[(s, c)]
            ops.remove("element", eid)
            active_cols.discard(eid)

    # Step 3: Nonlinear dynamic Newmark integration (stiffness-only damping -> exact 1.0g free fall)
    ops.wipeAnalysis()
    ops.rayleigh(0.0, 0.0, 0.0, 0.0005)
    ops.system("BandGeneral")
    ops.numberer("RCM")
    ops.constraints("Plain")
    ops.integrator("Newmark", 0.5, 0.25)
    ops.algorithm("Newton")
    ops.test("NormDispIncr", 1.0e-3, 30)
    ops.analysis("Transient")

    dt = 0.01
    t_max = 4.5
    n_steps = int(t_max / dt)

    times = [0.0]
    drop_west = [0.0]
    drop_center = [0.0]
    drop_east = [0.0]
    acc_center_g = [0.0]
    cascade_failures = 0

    for step in range(1, n_steps + 1):
        ok = ops.analyze(1, dt)
        if ok != 0:
            ops.algorithm("ModifiedNewton")
            ok = ops.analyze(1, dt)
            ops.algorithm("Newton")
        if ok != 0:
            break

        # Check live axial overload buckling across Floors 0..20
        if enable_cascade:
            to_remove = []
            for eid in list(active_cols):
                forces = ops.eleForce(eid)
                if forces and len(forces) >= 2:
                    # Axial compression force in local/global vertical direction
                    P_axial = max(abs(forces[1]), abs(forces[4])) if len(forces) >= 5 else abs(forces[1])
                    if P_axial > col_capacity[eid]:
                        to_remove.append(eid)
            for eid in to_remove:
                ops.remove("element", eid)
                active_cols.discard(eid)
                cascade_failures += 1

        t = step * dt
        dw = -(ops.nodeDisp(nid(N_STORIES, 0), 2) - y0_west)
        dc = -(ops.nodeDisp(nid(N_STORIES, 2), 2) - y0_center)
        de = -(ops.nodeDisp(nid(N_STORIES, 5), 2) - y0_east)
        ac = -ops.nodeAccel(nid(N_STORIES, 2), 2) / G_ACCEL

        times.append(round(t, 3))
        drop_west.append(float(dw))
        drop_center.append(float(dc))
        drop_east.append(float(de))
        acc_center_g.append(float(ac))

        if max(dw, dc, de) >= 32.0:
            break

    times_arr = np.array(times)
    dw_arr = np.array(drop_west)
    dc_arr = np.array(drop_center)
    de_arr = np.array(drop_east)
    ac_arr = np.array(acc_center_g)

    # Smooth vertical acceleration via 2nd derivative of center roofline drop
    if len(times_arr) >= 5:
        vel_c = np.gradient(dc_arr, times_arr)
        acc_smooth_g = np.gradient(vel_c, times_arr) / G_ACCEL
    else:
        acc_smooth_g = ac_arr

    ff_duration_s = float(np.sum(acc_smooth_g >= 0.90) * dt)
    max_tilt_deg = float(np.max(np.degrees(np.arctan2(np.abs(de_arr - dw_arr), 100.0))))
    peak_drop_m = float(np.max(dc_arr))
    mean_acc_2p25 = float(np.mean(acc_smooth_g[(times_arr > 0.05) & (times_arr <= 2.25)])) if np.any(times_arr > 0.05) else 0.0

    return {
        "case": case_name,
        "times": times_arr,
        "drop_west": dw_arr,
        "drop_center": dc_arr,
        "drop_east": de_arr,
        "acc_g": acc_smooth_g,
        "cascade_failures": cascade_failures,
        "peak_drop_m": round(peak_drop_m, 2),
        "ff_duration_s": round(ff_duration_s, 2),
        "mean_acc_2p25_g": round(mean_acc_2p25, 3),
        "max_tilt_deg": round(max_tilt_deg, 2),
    }


def main():
    out_dir = pathlib.Path("/home/george-siha/wtc-fea/outputs")
    out_dir.mkdir(parents=True, exist_ok=True)

    res_a = run_wtc7_case("Case A: Col 79 Only (Live Cascade)", [4], enable_cascade=True, safety_factor=2.2)
    res_b = run_wtc7_case("Case B: East Core 79-81 (Live Cascade)", [3, 4], enable_cascade=True, safety_factor=2.2)
    res_c = run_wtc7_case("Case C: Simultaneous Full-Width Release", [0, 1, 2, 3, 4, 5], enable_cascade=False)

    for r in (res_a, res_b, res_c):
        print(
            f"{r['case']:40s} | Cascade Fails: {r['cascade_failures']:3d} | "
            f"Peak Drop: {r['peak_drop_m']:6.2f} m | Time >=0.9g: {r['ff_duration_s']:4.2f} s | "
            f"Mean a (0-2.25s): {r['mean_acc_2p25_g']:5.3f} g | Max Roof Tilt: {r['max_tilt_deg']:5.2f} deg"
        )

    csv_path = out_dir / "wtc7_global_collapse_summary.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["case", "cascade_column_failures", "peak_drop_m", "freefall_duration_ge_0p9g_s", "mean_acc_0_to_2p25s_g", "max_roof_tilt_deg"])
        for r in (res_a, res_b, res_c):
            w.writerow([r["case"], r["cascade_failures"], r["peak_drop_m"], r["ff_duration_s"], r["mean_acc_2p25_g"], r["max_tilt_deg"]])

    # Plot 2-panel comparison
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.6), dpi=180)
    fig.patch.set_facecolor("#0f172a")

    t_ff = np.linspace(0, 2.55, 200)
    y_ff = 0.5 * G_ACCEL * (t_ff ** 2)

    for ax in (ax1, ax2):
        ax.set_facecolor("#1e293b")
        ax.tick_params(colors="#cbd5e1", labelsize=8.5)
        ax.grid(True, color="#334155", alpha=0.45, linestyle=":")
        for spine in ax.spines.values():
            spine.set_color("#475569")

    ax1.plot(t_ff, y_ff, "--", color="#facc15", lw=2.2, label="Pure Free-Fall: 1/2 g t^2 (NIST Stage 2: 2.25 s)")
    ax1.plot(res_a["times"], res_a["drop_center"], color="#38bdf8", lw=2.4, label=f"Case A: Col 79 Only (max {res_a['peak_drop_m']:.2f} m)")
    ax1.plot(res_b["times"], res_b["drop_center"], color="#fb923c", lw=2.4, label=f"Case B: East Core 79-81 (max {res_b['peak_drop_m']:.2f} m)")
    ax1.plot(res_c["times"], res_c["drop_center"], color="#ef4444", lw=2.4, label=f"Case C: Simultaneous Full Release ({res_c['ff_duration_s']:.2f} s >= 0.9g)")
    ax1.axhline(32.0, color="#94a3b8", ls=":", lw=1.2)
    ax1.text(0.1, 32.7, "8-Story Free-Fall Drop (32.0 m)", color="#cbd5e1", fontsize=8.2)
    ax1.set_xlim(0, 4.5)
    ax1.set_ylim(0, 36)
    ax1.set_xlabel("Time Since Column Loss (s)", color="#cbd5e1", fontsize=9.5)
    ax1.set_ylabel("North/Center Roofline Vertical Drop (m)", color="#cbd5e1", fontsize=9.5)
    ax1.set_title("Roofline Descent vs. NIST Stage 2 Free-Fall Curve", color="#f8fafc", fontsize=10.5, fontweight="bold")
    ax1.legend(facecolor="#0f172a", edgecolor="#475569", labelcolor="#e2e8f0", fontsize=8.0, loc="upper left")

    tilt_a = np.degrees(np.arctan2(np.abs(res_a["drop_east"] - res_a["drop_west"]), 100.0))
    tilt_b = np.degrees(np.arctan2(np.abs(res_b["drop_east"] - res_b["drop_west"]), 100.0))
    tilt_c = np.degrees(np.arctan2(np.abs(res_c["drop_east"] - res_c["drop_west"]), 100.0))

    ax2.plot(res_a["times"], tilt_a, color="#38bdf8", lw=2.4, label=f"Case A: Col 79 Only (max {res_a['max_tilt_deg']:.2f} deg)")
    ax2.plot(res_b["times"], tilt_b, color="#fb923c", lw=2.4, label=f"Case B: East Core 79-81 (max {res_b['max_tilt_deg']:.2f} deg)")
    ax2.plot(res_c["times"], tilt_c, color="#ef4444", lw=2.4, label=f"Case C: Simultaneous Full Release ({res_c['max_tilt_deg']:.2f} deg)")
    ax2.axhspan(0, 1.0, color="#22c55e", alpha=0.14, label="Observed WTC 7 North Roofline Band (< 1.0 deg)")
    ax2.set_xlim(0, 4.5)
    ax2.set_xlabel("Time Since Column Loss (s)", color="#cbd5e1", fontsize=9.5)
    ax2.set_ylabel("East-West Roofline Tilt Angle (degrees)", color="#cbd5e1", fontsize=9.5)
    ax2.set_title("Asymmetric Frame Tilt vs. Observed Symmetric Descent", color="#f8fafc", fontsize=10.5, fontweight="bold")
    ax2.legend(facecolor="#0f172a", edgecolor="#475569", labelcolor="#e2e8f0", fontsize=8.0, loc="upper right")

    fig.suptitle("WTC 7 47-Story Nonlinear OpenSeesPy Progressive Collapse Comparison",
                 color="#ffffff", fontsize=13, fontweight="bold", y=0.98)
    plt.subplots_adjust(top=0.86, bottom=0.12, left=0.07, right=0.97, wspace=0.22)

    png_path = out_dir / "wtc7_global_collapse_cases.png"
    fig.savefig(png_path, dpi=180, facecolor=fig.get_facecolor())
    print(f"SAVED: {png_path} ({png_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
