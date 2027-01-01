#!/usr/bin/env python3
"""animate_wtc7_collapse.py - Generates side-by-side 47-story WTC 7 collapse GIF on mini."""
import math
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
import openseespy.opensees as ops

OUT_DIR = pathlib.Path("/home/george-siha/wtc-fea/outputs")
OUT_DIR.mkdir(parents=True, exist_ok=True)
N_STORIES = 47
STORY_H = 186.0 / N_STORIES
X_COLS = [0.0, 20.0, 40.0, 60.0, 80.0, 100.0]
G_ACCEL = 9.80665


def run_case(removed_cols, enable_cascade=True, safety_factor=2.2):
    ops.wipe()
    ops.model("basic", "-ndm", 2, "-ndf", 3)

    def nid(s, c):
        return s * 10 + c + 1

    E_steel, m_node = 200e9, 5.8e4
    for s in range(N_STORIES + 1):
        for c, x in enumerate(X_COLS):
            ops.node(nid(s, c), x, s * STORY_H)
            if s == 0:
                ops.fix(nid(s, c), 1, 1, 1)
            else:
                ops.mass(nid(s, c), m_node, m_node, 1e4)

    ops.geomTransf("Corotational", 1)
    ele_id = 1
    col_map, col_cap = {}, {}
    for s in range(N_STORIES):
        frac = s / float(N_STORIES)
        A_col = 0.138 * (1.0 - 0.72 * frac)
        I_col = 0.0085 * (1.0 - 0.78 * frac)
        P_cr = safety_factor * (N_STORIES - s) * m_node * G_ACCEL
        for c in range(6):
            ops.element("elasticBeamColumn", ele_id, nid(s, c), nid(s + 1, c), A_col, E_steel, I_col, 1)
            col_map[(s, c)] = ele_id
            col_cap[ele_id] = P_cr
            ele_id += 1
        for c in range(5):
            ops.element("elasticBeamColumn", ele_id, nid(s + 1, c), nid(s + 1, c + 1), 0.018, E_steel, 0.0014, 1)
            ele_id += 1

    ops.timeSeries("Constant", 1); ops.pattern("Plain", 1, 1)
    for s in range(1, N_STORIES + 1):
        for c in range(6):
            ops.load(nid(s, c), 0.0, -m_node * G_ACCEL, 0.0)
    ops.system("BandGeneral"); ops.numberer("RCM"); ops.constraints("Plain")
    ops.integrator("LoadControl", 1.0); ops.algorithm("Newton")
    ops.test("NormDispIncr", 1e-5, 25); ops.analysis("Static")
    ops.analyze(1)

    y0 = [ops.nodeDisp(nid(N_STORIES, c), 2) for c in range(6)]
    active_cols = set(col_map.values())
    for s in range(7, 15):
        for c in removed_cols:
            ops.remove("element", col_map[(s, c)])
            active_cols.discard(col_map[(s, c)])

    ops.wipeAnalysis()
    ops.rayleigh(0.0, 0.0, 0.0, 0.0005)
    ops.system("BandGeneral"); ops.numberer("RCM"); ops.constraints("Plain")
    ops.integrator("Newmark", 0.5, 0.25); ops.algorithm("Newton")
    ops.test("NormDispIncr", 1e-3, 30); ops.analysis("Transient")

    def snapshot():
        pts = np.zeros((N_STORIES + 1, 6, 2))
        for s in range(N_STORIES + 1):
            for c, x in enumerate(X_COLS):
                pts[s, c, 0] = x + ops.nodeDisp(nid(s, c), 1)
                pts[s, c, 1] = s * STORY_H + ops.nodeDisp(nid(s, c), 2)
        return pts, set(active_cols)

    frames = [(0.0, *snapshot())]
    for step in range(1, 351):
        ok = ops.analyze(1, 0.01)
        if ok != 0:
            ops.algorithm("ModifiedNewton"); ok = ops.analyze(1, 0.01); ops.algorithm("Newton")
        if ok != 0:
            break
        if enable_cascade:
            to_rm = []
            for eid in list(active_cols):
                f = ops.eleForce(eid)
                if f and max(abs(f[1]), abs(f[4])) > col_cap[eid]:
                    to_rm.append(eid)
            for eid in to_rm:
                ops.remove("element", eid); active_cols.discard(eid)
        t = step * 0.01
        drops = [-(ops.nodeDisp(nid(N_STORIES, c), 2) - y0[c]) for c in (0, 2, 5)]
        if step % 5 == 0:
            frames.append((t, *snapshot()))
        if max(drops) >= 34.0:
            frames.append((t, *snapshot()))
            break
    return {"frames": frames, "col_map": col_map}


def main():
    ra = run_case([4], True, 2.2)
    rb = run_case([3, 4], True, 2.2)
    rc = run_case([0, 1, 2, 3, 4, 5], False, 2.2)

    fig, axes = plt.subplots(1, 3, figsize=(13.2, 5.6), sharey=True, dpi=110)
    fig.patch.set_facecolor("#0f172a")
    cases = [
        (ra, "Case A: Col 79 Only\n(Live Overload Cascade)", "#38bdf8"),
        (rb, "Case B: East Core 79-81\n(Live Overload Cascade)", "#fb923c"),
        (rc, "Case C: Simultaneous\nFull-Width Release", "#ef4444"),
    ]

    def update(idx):
        t_now = idx * 0.05
        y_ff = max(0.0, 186.0 - 0.5 * G_ACCEL * (t_now ** 2))
        for ax, (res, title, col) in zip(axes, cases):
            ax.clear()
            ax.set_facecolor("#1e293b")
            snap = res["frames"][0]
            for fr in res["frames"]:
                if fr[0] <= t_now + 1e-6:
                    snap = fr
                else:
                    break
            _, pts, active = snap
            for s in list(range(1, N_STORIES, 2)) + [N_STORIES]:
                ax.plot(pts[s, :, 0], pts[s, :, 1], color="#64748b",
                        lw=0.75 if s < N_STORIES else 2.2, alpha=0.8 if s < N_STORIES else 1.0)
            for (s, c), eid in res["col_map"].items():
                if eid in active:
                    ax.plot([pts[s, c, 0], pts[s + 1, c, 0]], [pts[s, c, 1], pts[s + 1, c, 1]],
                            color=col, lw=1.1, alpha=0.9)
            ax.axhline(y_ff, color="#facc15", ls="--", lw=1.6)
            drop = 186.0 - pts[N_STORIES, 2, 1]
            tilt = abs(math.degrees(math.atan2(pts[N_STORIES, 5, 1] - pts[N_STORIES, 0, 1], 100.0)))
            ax.text(50, 198, f"Drop: {drop:4.1f} m | Tilt: {tilt:4.1f}°",
                    ha="center", color="#f8fafc", fontsize=8.8, fontweight="bold")
            ax.set_xlim(-22, 122); ax.set_ylim(0, 208)
            ax.set_title(title, color="#f8fafc", fontsize=9.8, fontweight="bold", pad=8)
            ax.set_xlabel("West  <--->  East (m)", color="#94a3b8", fontsize=8.5)
            ax.tick_params(colors="#cbd5e1", labelsize=8)
            for sp in ax.spines.values(): sp.set_color("#475569")
        axes[0].set_ylabel("Building Elevation (m)", color="#cbd5e1", fontsize=9.2)
        fig.suptitle(f"WTC 7 47-Story OpenSeesPy Nonlinear Dynamic Collapse  |  t = {t_now:4.2f} s  (Yellow Dashed = 1.0g Free-Fall)",
                     color="#ffffff", fontsize=11.5, fontweight="bold", y=0.98)

    anim = FuncAnimation(fig, update, frames=56, interval=110)
    out = OUT_DIR / "wtc7_collapse_animation.gif"
    anim.save(out, writer=PillowWriter(fps=10))
    plt.close(fig)
    print(f"SAVED: {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
