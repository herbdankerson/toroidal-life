#!/usr/bin/env python3
"""
apollo_model2_van_allen_dose.py
Independent Van Allen Radiation Belt transit dose integrator for Apollo 11.

Propagates Apollo 11's outbound and inbound trajectories (30 deg high-inclination
translunar injection vs. hypothetical worst-case 0 deg equatorial transit) through
standard dipole McIlwain L-shell flux maps calibrated to NASA AP-8 (inner proton
belt, peak L ~ 1.5 R_E) and AE-8 (outer electron belt, peak L ~ 4.5 R_E) behind
Apollo Command Module aluminum shielding (~7.0 g/cm^2 equivalent wall + equipment).
"""

import csv
import math
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = pathlib.Path("/home/george-siha/apollo-physics/outputs")
OUT_DIR.mkdir(parents=True, exist_ok=True)

R_EARTH_KM = 6371.0


def dose_rate_rad_per_hr(r_re: float, lat_deg: float, shielding_gcm2: float = 7.0) -> float:
    """
    Calibrated AP-8 / AE-8 dipole dose-rate model behind aluminum shielding (rad/hr).
    - Inner proton belt peaks at L = 1.55 R_E near magnetic equator (~12 rad/hr behind 7 g/cm^2,
      steeply attenuated with magnetic latitude via cos^6(lambda)).
    - Outer electron belt peaks at L = 4.4 R_E (~2.8 rad/hr behind 7 g/cm^2 after bremsstrahlung,
      attenuated by cos^4(lambda)).
    """
    cos_lam = math.cos(math.radians(lat_deg))
    if cos_lam < 0.15:
        return 0.002
    L = r_re / (cos_lam ** 2)

    # Shielding attenuation relative to 7.0 g/cm^2 baseline
    shield_proton = math.exp(-0.18 * (shielding_gcm2 - 7.0))
    shield_electron = math.exp(-0.45 * (shielding_gcm2 - 7.0))

    inner_proton = 11.5 * math.exp(-((L - 1.55) / 0.36) ** 2) * (cos_lam ** 6) * shield_proton
    outer_electron = 2.6 * math.exp(-((L - 4.40) / 1.15) ** 2) * (cos_lam ** 4) * shield_electron
    gcr_bg = 0.0015  # Galactic cosmic ray background (~36 mrad/day)
    return inner_proton + outer_electron + gcr_bg


def simulate_transit(inclination_deg: float, shielding_gcm2: float = 7.0):
    """
    Integrate radial escape trajectory from LEO (1.03 R_E) to 10 R_E using exact
    vis-viva translunar hyperbolic/elliptical speed v(r) = sqrt(2*mu/r - mu/a).
    """
    mu = 398_600.44  # km^3/s^2
    a_tli = 200_000.0  # km semi-major axis of TLI ellipse (~384,400 km apogee)

    r_km = R_EARTH_KM + 185.0
    t_s = 0.0
    dt = 10.0  # s

    t_hr_list, r_re_list, rate_list, cum_rad_list = [], [], [], []
    cum_rad = 0.0

    while r_km <= 10.0 * R_EARTH_KM:
        r_re = r_km / R_EARTH_KM
        v_tot = math.sqrt(max(0.1, mu * (2.0 / r_km - 1.0 / a_tli)))
        # Radial velocity component along TLI ascent
        r_p = R_EARTH_KM + 185.0
        v_p = math.sqrt(mu * (2.0 / r_p - 1.0 / a_tli))
        h_ang = r_p * v_p
        v_tang = h_ang / r_km
        v_rad = math.sqrt(max(0.25, v_tot ** 2 - v_tang ** 2))

        # Magnetic latitude rises quickly toward inclination_deg along TLI asymptote
        lat = inclination_deg * min(1.0, (r_re - 1.03) / 1.4)
        rate = dose_rate_rad_per_hr(r_re, lat, shielding_gcm2)
        cum_rad += rate * (dt / 3600.0)

        t_hr_list.append(t_s / 3600.0)
        r_re_list.append(r_re)
        rate_list.append(rate)
        cum_rad_list.append(cum_rad)

        r_km += v_rad * dt
        t_s += dt

    return {
        "t_hr": np.array(t_hr_list),
        "r_re": np.array(r_re_list),
        "rate": np.array(rate_list),
        "cum_rad_oneway": np.array(cum_rad_list),
        "round_trip_rad": round(2.0 * float(cum_rad_list[-1]), 3),
        "transit_hr_to_6re": round(float(t_hr_list[np.searchsorted(r_re_list, 6.0)]), 2),
    }


def main():
    apollo11 = simulate_transit(inclination_deg=30.5, shielding_gcm2=7.0)
    equatorial = simulate_transit(inclination_deg=0.0, shielding_gcm2=7.0)
    thin_hull = simulate_transit(inclination_deg=30.5, shielding_gcm2=2.0)

    print(f"APOLLO 11 (30.5 deg, 7 g/cm2): 1-way={apollo11['cum_rad_oneway'][-1]:.3f} rad | Round-trip={apollo11['round_trip_rad']} rad | Time to 6 R_E={apollo11['transit_hr_to_6re']} hr")
    print(f"EQUATORIAL WORST-CASE (0 deg, 7 g/cm2): Round-trip={equatorial['round_trip_rad']} rad")
    print(f"THIN-HULL SENSITIVITY (30.5 deg, 2 g/cm2): Round-trip={thin_hull['round_trip_rad']} rad")
    print("REFERENCE: Apollo 11 crew dosimeter = 0.18 rad | Apollo 14 max = 1.14 rad | Acute Radiation Sickness >= 100 rad | LD50 = 400 rad")

    csv_path = OUT_DIR / "apollo_van_allen_dose.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["scenario", "inclination_deg", "shielding_gcm2", "transit_to_6RE_hr", "one_way_rad", "round_trip_rad"])
        w.writerow(["Apollo 11 Inclined Nominal", 30.5, 7.0, apollo11["transit_hr_to_6re"], round(float(apollo11["cum_rad_oneway"][-1]), 3), apollo11["round_trip_rad"]])
        w.writerow(["Equatorial Worst-Case", 0.0, 7.0, equatorial["transit_hr_to_6re"], round(float(equatorial["cum_rad_oneway"][-1]), 3), equatorial["round_trip_rad"]])
        w.writerow(["Thin Hull (2 g/cm2)", 30.5, 2.0, thin_hull["transit_hr_to_6re"], round(float(thin_hull["cum_rad_oneway"][-1]), 3), thin_hull["round_trip_rad"]])

    # 2-panel plot
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.4), dpi=160)
    fig.patch.set_facecolor("#0f172a")
    for ax in (ax1, ax2):
        ax.set_facecolor("#1e293b")
        ax.tick_params(colors="#cbd5e1", labelsize=8.5)
        ax.grid(True, color="#334155", alpha=0.45, linestyle=":")
        for sp in ax.spines.values(): sp.set_color("#475569")

    ax1.plot(apollo11["r_re"], apollo11["rate"], color="#22c55e", lw=2.5, label=f"Apollo 11 (30.5° inclined): {apollo11['round_trip_rad']} rad RT")
    ax1.plot(equatorial["r_re"], equatorial["rate"], color="#f97316", lw=2.3, ls="--", label=f"Equatorial 0° (unavoided core): {equatorial['round_trip_rad']} rad RT")
    ax1.axvspan(1.2, 2.2, color="#ef4444", alpha=0.13, label="Inner Proton Belt Core")
    ax1.axvspan(3.2, 6.0, color="#38bdf8", alpha=0.12, label="Outer Electron Belt")
    ax1.set_xlim(1.0, 8.0)
    ax1.set_xlabel("Geocentric Radius (Earth Radii, R_E)", color="#cbd5e1", fontsize=9.5)
    ax1.set_ylabel("Shielded Cabin Dose Rate (rad / hour)", color="#cbd5e1", fontsize=9.5)
    ax1.set_title("Dose Rate Along TLI Transit (~1.6 Hours Through Both Belts)", color="#f8fafc", fontsize=10.2, fontweight="bold")
    ax1.legend(facecolor="#0f172a", edgecolor="#475569", labelcolor="#e2e8f0", fontsize=8.0)

    # Panel 2: Log-scale comparison vs biomedical thresholds
    labels = ["Apollo 11\nMeasured", "Model:\nApollo 11\n(30.5°)", "Apollo 14\nHighest\nCrew", "Model:\nEquatorial\n0° Worst", "NASA Annual\nLEO Limit", "Acute\nSickness\nThreshold", "Lethal\nLD50"]
    vals = [0.18, apollo11["round_trip_rad"], 1.14, equatorial["round_trip_rad"], 50.0, 100.0, 400.0]
    bar_cols = ["#38bdf8", "#22c55e", "#38bdf8", "#f97316", "#facc15", "#ef4444", "#991b1b"]
    bars = ax2.bar(labels, vals, color=bar_cols, edgecolor="#0f172a", linewidth=1.1)
    ax2.set_yscale("log")
    ax2.set_ylim(0.08, 1000)
    for b, v in zip(bars, vals):
        ax2.text(b.get_x() + b.get_width() / 2.0, v * 1.18, f"{v:g} rad", ha="center", color="#f8fafc", fontsize=8.0, fontweight="bold")
    ax2.set_ylabel("Total Absorbed Dose (rad, log scale)", color="#cbd5e1", fontsize=9.5)
    ax2.set_title("Round-Trip Belt Transit Dose vs. Radiation Thresholds", color="#f8fafc", fontsize=10.2, fontweight="bold")
    ax2.tick_params(axis="x", labelsize=7.6)

    fig.suptitle("Apollo Van Allen Belt Transit Radiation Dose Integration (AP-8 / AE-8 Shielded Model)",
                 color="#ffffff", fontsize=12.5, fontweight="bold", y=0.98)
    plt.subplots_adjust(top=0.86, bottom=0.14, left=0.07, right=0.97, wspace=0.22)
    fig.savefig(OUT_DIR / "apollo_van_allen_dose.png", dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("APOLLO_MODEL2_OK")


if __name__ == "__main__":
    main()
