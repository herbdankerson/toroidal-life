#!/usr/bin/env python3
"""
model3_twin_towers_crushdown.py
Open-source 110-story discrete floor-by-floor nonlinear crush-down solver for
WTC 1 (North Tower, impact at Floor 96) and WTC 2 (South Tower, impact at Floor 81).

Closes the post-initiation gap left by NIST NCSTAR 1-1 (which stopped modeling
once global collapse began). Solves exact momentum & energy conservation across
each story collision (Bazant-Verdure / Le-Bazant discrete crush-down formulation)
while sweeping the unknown effective resistance ratio `alpha` (fraction of intact
dynamic plastic column buckling energy per story):
  - Story height h = 3.70 m (110 stories = 407 m structural height)
  - Typical floor mass m_f = 2.65e6 kg (~290 MN total gravity per tower ~ 3.0e8 kg)
  - Intact story plastic buckling resistance F_p(z) tapered from 3.5x gravity at roof
    to 4.2x gravity at lower core (NIST NCSTAR 1-1 structural safety factor ~ 3-5)
  - Compaction ratio gamma = 0.80 (each crushed story retains 20% rubble thickness)
"""

import csv
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


G_ACCEL = 9.80665
N_FLOORS = 110
H_STORY = 3.70  # m


def simulate_crushdown(impact_floor: int, alpha_resistance: float, gamma_compact: float = 0.80,
                       ejection_frac: float = 0.15) -> dict:
    """
    Discrete floor-by-floor inelastic momentum-transfer & energy-dissipation solver.
    Starts with upper block of (N_FLOORS - impact_floor) stories dropping through
    one crushed impact story (h_0 = H_STORY * gamma_compact).
    """
    m_floor = 2.65e6  # kg average per story
    n_upper = N_FLOORS - impact_floor
    M = n_upper * m_floor  # moving upper mass (kg)

    # Initial drop across failed impact story
    h_drop = H_STORY * gamma_compact
    v = math.sqrt(2.0 * G_ACCEL * h_drop) if h_drop > 0 else 0.0
    t = math.sqrt(2.0 * h_drop / G_ACCEL)
    z = h_drop  # downward displacement of roofline (m)

    times = [0.0, t]
    drops = [0.0, z]
    vels = [0.0, v]
    arrested = False
    arrest_floor = None

    for floor in range(impact_floor - 1, 0, -1):
        # Gravity load normally carried at `floor`
        stories_above = N_FLOORS - floor
        W_service = stories_above * m_floor * G_ACCEL
        # Intact tower structural safety factor ~ 3.2 at top to 4.0 near base
        sf = 3.2 + 0.8 * ((N_FLOORS - floor) / float(N_FLOORS))
        # Effective dynamic mean crushing force across story compaction distance
        # (plastic hinge folding factor ~ 0.30 of peak Euler/squash load * alpha_resistance)
        F_crush = alpha_resistance * 0.30 * sf * W_service

        # Step 1: Inelastic collision with stationary floor mass m_floor
        # (fraction `ejection_frac` expelled laterally outside footprint)
        m_accrete = m_floor * (1.0 - ejection_frac)
        v_post = (M * v) / (M + m_accrete)
        M_new = M + m_accrete

        # Step 2: Travel across story compaction distance dh = H_STORY * gamma_compact
        dh = H_STORY * gamma_compact
        # Work-energy across story: 0.5*M_new*(v_end^2 - v_post^2) = (M_new*g - F_crush)*dh
        a_net = G_ACCEL - (F_crush / M_new)
        v_end_sq = (v_post ** 2) + 2.0 * a_net * dh

        if v_end_sq <= 0.0:
            # Collapse arrests inside this story!
            d_stop = (v_post ** 2) / (2.0 * abs(a_net)) if a_net < 0 else 0.0
            dt_stop = v_post / abs(a_net) if a_net < 0 else 0.0
            t += dt_stop
            z += min(d_stop, dh)
            times.append(t)
            drops.append(z)
            vels.append(0.0)
            arrested = True
            arrest_floor = floor
            break

        v_end = math.sqrt(v_end_sq)
        v_avg = 0.5 * (v_post + v_end)
        dt_story = dh / max(v_avg, 1e-6)

        t += dt_story
        z += dh
        v = v_end
        M = M_new

        times.append(t)
        drops.append(z)
        vels.append(v)

    return {
        "impact_floor": impact_floor,
        "alpha": alpha_resistance,
        "arrested": arrested,
        "arrest_floor": arrest_floor,
        "total_time_s": round(t, 2),
        "final_drop_m": round(z, 1),
        "times": np.array(times),
        "drops": np.array(drops),
        "vels": np.array(vels),
    }


import math


def main():
    out_dir = pathlib.Path("/home/george-siha/wtc-fea/outputs")
    out_dir.mkdir(parents=True, exist_ok=True)

    alphas = [0.15, 0.30, 0.50, 0.70, 0.85, 1.00]
    rows = []

    print("=== WTC 1 (North Tower, Impact Floor 96, 14-Story Upper Block) ===")
    wtc1_runs = {}
    for a in alphas:
        r = simulate_crushdown(96, a)
        wtc1_runs[a] = r
        status = f"ARRESTED @ Fl {r['arrest_floor']}" if r["arrested"] else f"TOTAL COLLAPSE in {r['total_time_s']:.2f} s"
        print(f"  alpha={a:.2f} -> {status} (drop={r['final_drop_m']} m)")
        rows.append(["WTC 1", 96, a, int(r["arrested"]), r["arrest_floor"] or "", r["total_time_s"], r["final_drop_m"]])

    print("\n=== WTC 2 (South Tower, Impact Floor 81, 29-Story Upper Block) ===")
    wtc2_runs = {}
    for a in alphas:
        r = simulate_crushdown(81, a)
        wtc2_runs[a] = r
        status = f"ARRESTED @ Fl {r['arrest_floor']}" if r["arrested"] else f"TOTAL COLLAPSE in {r['total_time_s']:.2f} s"
        print(f"  alpha={a:.2f} -> {status} (drop={r['final_drop_m']} m)")
        rows.append(["WTC 2", 81, a, int(r["arrested"]), r["arrest_floor"] or "", r["total_time_s"], r["final_drop_m"]])

    csv_path = out_dir / "wtc_towers_crushdown_sweep.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tower", "impact_floor", "alpha_resistance", "arrested", "arrest_floor", "total_time_s", "final_drop_m"])
        w.writerows(rows)

    # Plot 2-panel WTC 1 & WTC 2 crush-down curves
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.6), sharey=True, dpi=180)
    fig.patch.set_facecolor("#0f172a")

    t_ff = np.linspace(0, 9.2, 200)
    z_ff = 0.5 * G_ACCEL * (t_ff ** 2)

    colors = {0.15: "#ef4444", 0.30: "#f97316", 0.50: "#38bdf8", 0.70: "#a855f7", 1.00: "#22c55e"}

    for ax, runs, title, obs_t in [
        (ax1, wtc1_runs, "WTC 1 (North Tower, Impact Floor 96)", 11.0),
        (ax2, wtc2_runs, "WTC 2 (South Tower, Impact Floor 81)", 9.5),
    ]:
        ax.set_facecolor("#1e293b")
        ax.grid(True, color="#334155", alpha=0.45, linestyle=":")
        ax.tick_params(colors="#cbd5e1", labelsize=8.5)
        for spine in ax.spines.values():
            spine.set_color("#475569")

        ax.plot(t_ff, z_ff, "--", color="#facc15", lw=2.0, label="Vacuum Free-Fall (9.1 s for 407 m)")
        for a in [0.15, 0.30, 0.50, 0.70, 1.00]:
            r = runs[a]
            lbl = f"alpha={a:.2f}: " + (f"Arrest @ Fl {r['arrest_floor']}" if r["arrested"] else f"{r['total_time_s']:.1f} s")
            ax.plot(r["times"], r["drops"], color=colors[a], lw=2.3, label=lbl)

        ax.axvline(obs_t, color="#e2e8f0", ls=":", lw=1.4)
        ax.text(obs_t + 0.2, 340, f"Observed\n~{obs_t:.1f} s", color="#e2e8f0", fontsize=8.3)
        ax.set_xlim(0, 16)
        ax.set_ylim(0, 360)
        ax.set_xlabel("Time Since Initiation (s)", color="#cbd5e1", fontsize=9.5)
        ax.set_title(title, color="#f8fafc", fontsize=10.5, fontweight="bold")
        ax.legend(facecolor="#0f172a", edgecolor="#475569", labelcolor="#e2e8f0", fontsize=8.0, loc="lower right")

    ax1.set_ylabel("Roofline / Crush-Front Descent (m)", color="#cbd5e1", fontsize=9.5)
    fig.suptitle("Twin Towers 110-Story Discrete Nonlinear Crush-Down Sweep (Closing NIST's Post-Initiation Gap)",
                 color="#ffffff", fontsize=12.5, fontweight="bold", y=0.98)
    plt.subplots_adjust(top=0.86, bottom=0.12, left=0.07, right=0.97, wspace=0.08)

    png_path = out_dir / "wtc_towers_crushdown_timeline.png"
    fig.savefig(png_path, dpi=180, facecolor=fig.get_facecolor())
    print(f"SAVED: {png_path} ({png_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
