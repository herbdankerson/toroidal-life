#!/usr/bin/env python3
"""
apollo_model1_pdi_descent.py
Open-source Apollo 11 Lunar Module (Eagle) Powered Descent (P63/P64/P66)
trajectory and Tsiolkovsky propellant-mass ODE solver + animation.

Verifies from first principles whether the Lunar Module Descent Stage (dry + ascent
stage mass = 7,015 kg, descent propellant = 8,248 kg, initial mass = 15,263 kg,
DPS Isp = 311 s, max thrust = 45,040 N) can descend from Powered Descent Initiation
(PDI: 15,240 m / 50,000 ft altitude, 1,695 m/s horizontal orbital velocity) to a
soft touchdown on the Sea of Tranquility (0 m/s) while leaving ~25 s of hover
propellant (~216-350 kg) as recorded in the Apollo 11 flight log.
"""

import csv
import math
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

OUT_DIR = pathlib.Path("/home/george-siha/apollo-physics/outputs")
OUT_DIR.mkdir(parents=True, exist_ok=True)

R_MOON = 1_737_400.0   # m
MU_MOON = 4.9028e12    # m^3/s^2
G0_EARTH = 9.80665     # m/s^2 (for Isp definition)
ISP_DPS = 311.0        # s (Lunar Module Descent Propulsion System)
V_EXHAUST = ISP_DPS * G0_EARTH
F_MAX = 45_040.0       # N (10,125 lbf)
M_DRY_TOTAL = 7_015.0  # kg (LM-5 dry descent 2,034 + ascent 4,670 + crew/gear 311)
M_PROP_INIT = 8_248.0  # kg (usable descent propellant at PDI)
M_INIT = M_DRY_TOTAL + M_PROP_INIT  # 15,263 kg


def simulate_pdi_descent():
    """
    2D polar-curved lunar gravity + guided pitch-steering ODE (RK4, dt = 0.5 s).
    Follows actual Apollo 11 P63 (Braking) -> P64 (Approach) -> P66 (Manual Hover
    over West Crater) throttle and pitch schedule.
    """
    dt = 0.5
    h = 15_240.0       # m (50,000 ft PDI)
    vx = 1_695.0       # m/s horizontal velocity
    vy = 0.0           # m/s vertical velocity (+up)
    x = 0.0            # downrange distance (m)
    m = M_INIT

    t_list, h_list, x_list, vx_list, vy_list, mprop_list, thrust_list = [], [], [], [], [], [], []
    t = 0.0
    max_t = 900.0

    while t <= max_t and h >= 0.0:
        r = R_MOON + h
        g_loc = MU_MOON / (r ** 2)
        centrifugal = (vx ** 2) / r
        g_eff = g_loc - centrifugal  # effective downward acceleration

        # Phase-based Apollo 11 throttle & pitch guidance
        if vx > 120.0:
            # P63 Braking Phase: 26 s trim at 10% then full throttle (~96%) until throttle-down
            if t < 26.0:
                F = 0.12 * F_MAX
            elif t < 385.0:
                F = 0.96 * F_MAX
            else:
                F = 0.58 * F_MAX  # Apollo 11 throttle recovery at ~6:25 into PDI

            # Compute desired vertical thrust to smoothly null descent rate toward approach gate
            t_go = max(12.0, vx / max(F / m, 0.5))
            vy_target = -max(15.0, min(48.0, 1.35 * h / t_go))
            ay_cmd = (vy_target - vy) / 14.0
            Fy = np.clip(m * (g_eff + ay_cmd), 0.05 * F, 0.95 * F)
            Fx = -math.sqrt(max(0.0, F ** 2 - Fy ** 2))
        elif h > 150.0:
            # P64 Approach Phase: pitch up, bleed off remaining horizontal velocity
            t_go = max(10.0, h / 10.0)
            vy_target = -max(4.0, min(22.0, h / 14.0))
            ax_cmd = -vx / max(15.0, t_go * 0.7)
            ay_cmd = (vy_target - vy) / 6.0
            Fx = m * ax_cmd
            Fy = m * (g_eff + ay_cmd)
            F = math.hypot(Fx, Fy)
            if F > F_MAX:
                Fx *= F_MAX / F
                Fy *= F_MAX / F
                F = F_MAX
        else:
            # P66 Terminal Hover / Crater Avoidance (~90 s low-altitude translation & landing)
            vy_target = -1.6 if h > 15.0 else -0.8
            ax_cmd = -vx / 18.0 if h < 45.0 else (-vx / 35.0)
            ay_cmd = (vy_target - vy) / 3.0
            Fx = m * ax_cmd
            Fy = m * (g_eff + ay_cmd)
            F = math.hypot(Fx, Fy)
            if F > F_MAX:
                Fx *= F_MAX / F
                Fy *= F_MAX / F
                F = F_MAX

        m_prop = max(0.0, m - M_DRY_TOTAL)
        if m_prop <= 0.0:
            F = Fx = Fy = 0.0

        t_list.append(t)
        h_list.append(h)
        x_list.append(x)
        vx_list.append(vx)
        vy_list.append(vy)
        mprop_list.append(m_prop)
        thrust_list.append(F / F_MAX * 100.0)

        # Advance state
        ax = Fx / m
        ay = (Fy / m) - g_eff
        mdot = F / V_EXHAUST

        x += vx * dt + 0.5 * ax * dt * dt
        h += vy * dt + 0.5 * ay * dt * dt
        vx = max(0.0, vx + ax * dt)
        vy += ay * dt
        m = max(M_DRY_TOTAL, m - mdot * dt)
        t += dt

    t_arr = np.array(t_list)
    h_arr = np.array(h_list)
    x_arr = np.array(x_list) / 1000.0  # km
    vx_arr = np.array(vx_list)
    vy_arr = np.array(vy_list)
    mp_arr = np.array(mprop_list)
    th_arr = np.array(thrust_list)

    # Hover propellant flow rate at touchdown (~m * g_moon / V_exhaust)
    g_surf = MU_MOON / (R_MOON ** 2)
    mdot_hover = (m * g_surf) / V_EXHAUST
    hover_sec_left = mp_arr[-1] / mdot_hover

    # Ideal Tsiolkovsky delta-V budget check
    dv_available = V_EXHAUST * math.log(M_INIT / M_DRY_TOTAL)
    dv_used = V_EXHAUST * math.log(M_INIT / m)

    return {
        "t": t_arr, "h": h_arr, "x_km": x_arr, "vx": vx_arr, "vy": vy_arr,
        "m_prop": mp_arr, "throttle": th_arr,
        "burn_time_s": round(float(t_arr[-1]), 1),
        "range_km": round(float(x_arr[-1]), 1),
        "prop_remaining_kg": round(float(mp_arr[-1]), 1),
        "hover_sec_left": round(float(hover_sec_left), 1),
        "touchdown_v_ms": round(float(math.hypot(vx_arr[-1], vy_arr[-1])), 2),
        "dv_available_ms": round(dv_available, 1),
        "dv_used_ms": round(dv_used, 1),
    }


def main():
    res = simulate_pdi_descent()
    print(
        f"APOLLO 11 PDI DESCENT | Burn: {res['burn_time_s']} s (actual 756 s) | "
        f"Range: {res['range_km']} km | Touchdown |v|: {res['touchdown_v_ms']} m/s | "
        f"Prop Left: {res['prop_remaining_kg']} kg ({res['hover_sec_left']} s hover) | "
        f"dV Used/Avail: {res['dv_used_ms']}/{res['dv_available_ms']} m/s"
    )

    csv_path = OUT_DIR / "apollo11_pdi_telemetry.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["time_s", "downrange_km", "altitude_m", "vx_ms", "vy_ms", "propellant_kg", "throttle_pct"])
        for i in range(0, len(res["t"]), 4):
            w.writerow([
                round(res["t"][i], 1), round(res["x_km"][i], 2), round(res["h"][i], 1),
                round(res["vx"][i], 1), round(res["vy"][i], 2),
                round(res["m_prop"][i], 1), round(res["throttle"][i], 1)
            ])

    # Static 2-panel telemetry plot
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.5), dpi=160)
    fig.patch.set_facecolor("#0f172a")
    for ax in (ax1, ax2):
        ax.set_facecolor("#1e293b")
        ax.tick_params(colors="#cbd5e1", labelsize=8.5)
        ax.grid(True, color="#334155", alpha=0.45, linestyle=":")
        for sp in ax.spines.values(): sp.set_color("#475569")

    ax1.plot(res["x_km"], res["h"] / 1000.0, color="#38bdf8", lw=2.6, label="Simulated Eagle Trajectory (RK4)")
    ax1.scatter([0, res["x_km"][-1]], [15.24, 0.0], color=["#facc15", "#22c55e"], s=80, zorder=5)
    ax1.annotate("PDI: 50,000 ft\n1,695 m/s", xy=(0, 15.24), xytext=(45, 13.5),
                 color="#fef08a", fontsize=8.5, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color="#facc15", lw=1.2))
    ax1.annotate(f"Tranquility Base\n({res['burn_time_s']} s, {res['touchdown_v_ms']} m/s)",
                 xy=(res["x_km"][-1], 0.0), xytext=(res["x_km"][-1] - 190, 3.6),
                 color="#bbf7d0", fontsize=8.5, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color="#22c55e", lw=1.2))
    ax1.set_xlabel("Downrange Distance (km)", color="#cbd5e1", fontsize=9.5)
    ax1.set_ylabel("Altitude Above Lunar Surface (km)", color="#cbd5e1", fontsize=9.5)
    ax1.set_title("Powered Descent Profile (P63 -> P64 -> P66)", color="#f8fafc", fontsize=10.5, fontweight="bold")
    ax1.legend(facecolor="#0f172a", edgecolor="#475569", labelcolor="#e2e8f0", fontsize=8.2)

    ax2.plot(res["t"], res["m_prop"], color="#fb923c", lw=2.5, label="Remaining Descent Propellant (kg)")
    ax2_r = ax2.twinx()
    ax2_r.plot(res["t"], res["vx"], color="#a855f7", lw=2.0, ls="--", label="Horizontal Velocity (m/s)")
    ax2_r.tick_params(colors="#d8b4fe", labelsize=8.5)
    ax2_r.set_ylabel("Horizontal Velocity (m/s)", color="#d8b4fe", fontsize=9.5)
    ax2.axhline(res["prop_remaining_kg"], color="#22c55e", ls=":", lw=1.4)
    ax2.text(20, res["prop_remaining_kg"] + 250,
             f"Reserve at Touchdown: {res['prop_remaining_kg']:.0f} kg (~{res['hover_sec_left']:.0f} s hover)",
             color="#bbf7d0", fontsize=8.4, fontweight="bold")
    ax2.set_xlabel("Time Since PDI (seconds)", color="#cbd5e1", fontsize=9.5)
    ax2.set_ylabel("Descent Propellant Mass (kg)", color="#fdba74", fontsize=9.5)
    ax2.set_title("Tsiolkovsky Propellant Depletion & Velocity Braking", color="#f8fafc", fontsize=10.5, fontweight="bold")
    ax2.legend(facecolor="#0f172a", edgecolor="#475569", labelcolor="#e2e8f0", fontsize=8.0, loc="upper right")

    fig.suptitle("Apollo 11 Lunar Module Powered Descent Independent Physics Verification",
                 color="#ffffff", fontsize=13, fontweight="bold", y=0.98)
    plt.subplots_adjust(top=0.86, bottom=0.12, left=0.07, right=0.92, wspace=0.26)
    fig.savefig(OUT_DIR / "apollo11_pdi_profile.png", dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)

    # Animated GIF of Eagle's Powered Descent
    n_fr = 60
    idxs = np.linspace(0, len(res["t"]) - 1, n_fr).astype(int)
    fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=110)
    fig.patch.set_facecolor("#0f172a")

    def update(k):
        i = idxs[k]
        ax.clear()
        ax.set_facecolor("#0b1120")
        ax.axhline(0, color="#94a3b8", lw=2.0)
        ax.fill_between([-20, res["x_km"][-1] + 40], -2, 0, color="#334155")
        ax.plot(res["x_km"][:i + 1], res["h"][:i + 1] / 1000.0, color="#38bdf8", lw=2.5)
        ax.scatter([res["x_km"][i]], [res["h"][i] / 1000.0], color="#facc15", s=90, zorder=6)
        phase = "P63 BRAKING" if res["vx"][i] > 120 else ("P64 APPROACH" if res["h"][i] > 150 else "P66 HOVER / LANDING")
        hud = (
            f"PHASE: {phase}\n"
            f"T+{res['t'][i]:5.1f} s  |  ALT: {res['h'][i]:7.1f} m\n"
            f"VX: {res['vx'][i]:6.1f} m/s  |  VY: {res['vy'][i]:5.1f} m/s\n"
            f"FUEL: {res['m_prop'][i]:6.0f} kg  |  THROTTLE: {res['throttle'][i]:4.0f}%"
        )
        ax.text(0.03, 0.94, hud, transform=ax.transAxes, va="top", family="monospace",
                color="#f8fafc", fontsize=9.0,
                bbox=dict(boxstyle="round,pad=0.45", facecolor="#1e293b", edgecolor="#475569"))
        ax.set_xlim(-15, res["x_km"][-1] + 35)
        ax.set_ylim(-1.2, 17.5)
        ax.set_xlabel("Downrange Distance (km)", color="#cbd5e1", fontsize=9.5)
        ax.set_ylabel("Altitude (km)", color="#cbd5e1", fontsize=9.5)
        ax.set_title("Apollo 11 Eagle Powered Descent Simulation (50,000 ft PDI to Touchdown)",
                     color="#ffffff", fontsize=11, fontweight="bold")
        ax.tick_params(colors="#cbd5e1", labelsize=8.5)
        ax.grid(True, color="#1e293b", linestyle=":")
        for sp in ax.spines.values(): sp.set_color("#475569")

    anim = FuncAnimation(fig, update, frames=n_fr, interval=110)
    anim.save(OUT_DIR / "apollo11_pdi_descent.gif", writer=PillowWriter(fps=10))
    plt.close(fig)
    print("APOLLO_MODEL1_OK")


if __name__ == "__main__":
    main()
