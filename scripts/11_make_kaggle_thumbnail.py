"""Generate exact 560 x 280 px (and 1120 x 560 2x) Kaggle Card & Thumbnail Images with crop-safe margins."""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

BASE_DIR = Path(r"c:\Users\daud\Desktop\NFL Big Data Bowl 2027")
DATA_DIR = BASE_DIR / "data" / "nfl-big-data-bowl-2027"
PROC_DIR = BASE_DIR / "data" / "processed"
OUT_PATH_1X = BASE_DIR / "figures" / "kaggle_card_thumbnail_560x280.png"
OUT_PATH_2X = BASE_DIR / "figures" / "kaggle_gallery" / "kaggle_card_thumbnail_1120x560.png"


def compute_rep_kin(x: np.ndarray, y: np.ndarray, dt: float = 0.1) -> dict[str, np.ndarray | int]:
    """Compute Savitzky-Golay kinematics and break-apex index matching Fig 2."""
    n = len(x)
    win = max(min(7, n if n % 2 == 1 else n - 1), 5)
    vx = savgol_filter(x, window_length=win, polyorder=2, deriv=1, delta=dt, mode="interp")
    vy = savgol_filter(y, window_length=win, polyorder=2, deriv=1, delta=dt, mode="interp")
    ax = savgol_filter(x, window_length=win, polyorder=2, deriv=2, delta=dt, mode="interp")
    ay = savgol_filter(y, window_length=win, polyorder=2, deriv=2, delta=dt, mode="interp")
    v = np.hypot(vx, vy)
    denom_v = np.maximum(v, 0.25)
    a_t = (vx * ax + vy * ay) / denom_v
    a_c = np.abs(vx * ay - vy * ax) / denom_v

    onset_arr = np.flatnonzero(v >= 0.5)
    onset = int(onset_arr[0]) if len(onset_arr) else 0
    lo = min(n - 2, onset + 10)
    hi = max(lo + 1, n - 5)
    win_slice = np.arange(lo, hi)
    cand = win_slice[v[win_slice] >= 1.5]
    if len(cand) > 0:
        t_brk = int(cand[int(np.argmax(a_c[cand] + 0.5 * np.maximum(-a_t[cand], 0.0)))])
    else:
        t_brk = int(win_slice[int(np.argmax(a_c[win_slice]))])
    return {"x": x, "y": y, "onset": onset, "t_brk": t_brk}


def main() -> None:
    df_final = pd.read_parquet(PROC_DIR / "wr_final_analysis_dataset.parquet")
    p_hi = df_final[df_final["display_name"] == "Luke McCaffrey"].iloc[0]
    p_lo = df_final[df_final["display_name"] == "Ja'Lynn Polk"].iloc[0]

    cb = pd.read_csv(
        DATA_DIR / "combine_tracking.csv",
        usecols=["entity_type", "nfl_id", "drill_name", "event_id", "time", "x", "y"],
    )
    cb = cb[
        (cb["entity_type"] == "PLAYER")
        & (cb["nfl_id"].isin([int(p_hi["nfl_id"]), int(p_lo["nfl_id"])]))
        & (cb["drill_name"] == "COMEBACK_ROUTE_RIGHT")
    ].copy()
    cb["ts"] = pd.to_datetime(cb["time"], errors="coerce")
    cb = cb.sort_values(["nfl_id", "event_id", "ts"]).reset_index(drop=True)

    bg_navy = "#0F172A"
    panel_navy = "#131F38"
    teal = "#14B8A6"
    crimson = "#EF4444"
    slate_grid = "#243554"

    fig = plt.figure(figsize=(5.6, 2.8), dpi=100, facecolor=bg_navy)

    # Full-bleed axes with all content kept strictly inside x in [0.08, 0.92], y in [0.14, 0.86]
    ax_bg = fig.add_axes([0.0, 0.0, 1.0, 1.0], facecolor=bg_navy)
    ax_bg.set_xlim(0.0, 1.0)
    ax_bg.set_ylim(0.0, 1.0)
    ax_bg.axis("off")

    # Right panel box strictly within [0.57, 0.92] x [0.14, 0.86]
    card_box = patches.FancyBboxPatch(
        (0.57, 0.14),
        0.35,
        0.72,
        boxstyle="round,pad=0.012,rounding_size=0.025",
        facecolor=panel_navy,
        edgecolor="#334155",
        linewidth=1.0,
        zorder=1,
    )
    ax_bg.add_patch(card_box)

    # Top kicker pill inside safe zone (x=0.08, y=0.81)
    ax_bg.text(
        0.08,
        0.81,
        "NFL BIG DATA BOWL 2027",
        color="#5EEAD4",
        fontsize=6.9,
        fontweight="bold",
        family="DejaVu Sans",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#134E4A", edgecolor=teal, linewidth=0.8),
        va="center",
        ha="left",
        zorder=3,
    )

    # Main bold headline inside left column [0.08, 0.54]
    ax_bg.text(
        0.08,
        0.61,
        "BRAKING BEFORE\nTHE BREAK",
        color="#F8FAFC",
        fontsize=14.6,
        fontweight="bold",
        family="DejaVu Sans",
        linespacing=1.12,
        va="center",
        ha="left",
        zorder=3,
    )

    # Accent underline bar
    ax_bg.plot([0.08, 0.24], [0.45, 0.45], color=teal, linewidth=2.3, solid_capstyle="round", zorder=3)

    # Subline
    ax_bg.text(
        0.08,
        0.365,
        "10 Hz Combine Route Control -> NFL Separation",
        color="#CBD5E1",
        fontsize=7.2,
        family="DejaVu Sans",
        va="center",
        ha="left",
        zorder=3,
    )

    # Compact dual badges neatly fitting in [0.08, 0.54] at y=0.195 with clean gap
    ax_bg.text(
        0.08,
        0.195,
        "LODO R2: 0.039 -> 0.292",
        color="#F8FAFC",
        fontsize=5.9,
        fontweight="bold",
        family="DejaVu Sans",
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#1E293B", edgecolor=teal, linewidth=0.85),
        va="center",
        ha="left",
        zorder=3,
    )
    ax_bg.text(
        0.315,
        0.195,
        "69.2% Opt-Outs Rescued",
        color="#F8FAFC",
        fontsize=5.9,
        fontweight="bold",
        family="DejaVu Sans",
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#1E293B", edgecolor="#3B82F6", linewidth=0.85),
        va="center",
        ha="left",
        zorder=3,
    )

    # Right trajectory subplot inside [0.59, 0.19, 0.31, 0.56]
    ax_tr = fig.add_axes([0.59, 0.19, 0.31, 0.56], facecolor=panel_navy)
    for sp in ax_tr.spines.values():
        sp.set_visible(False)
    ax_tr.set_xticks([])
    ax_tr.set_yticks([])

    for xv in [0, 5, 10, 15, 20]:
        ax_tr.axvline(xv, color=slate_grid, linestyle="--", linewidth=0.75, zorder=1)
    ax_tr.axhline(0.0, color=slate_grid, linestyle=":", linewidth=0.65, zorder=1)

    for row_p, col, lbl in [(p_hi, teal, "Crisp Break (McCaffrey)"), (p_lo, crimson, "Drift (Polk)")]:
        nid = int(row_p["nfl_id"])
        rep = cb[cb["nfl_id"] == nid]
        first_ev = rep["event_id"].iloc[0]
        rep = rep[rep["event_id"] == first_ev]
        kin = compute_rep_kin(rep["x"].to_numpy(float), rep["y"].to_numpy(float))
        on = int(kin["onset"])
        dx = kin["x"][on:] - kin["x"][on]
        dy = kin["y"][on:] - kin["y"][on]
        tb_r = int(kin["t_brk"]) - on

        ax_tr.plot(dx, dy, color=col, linewidth=2.3, label=lbl, zorder=3)
        ax_tr.scatter(dx[::3], dy[::3], color=col, s=10, alpha=0.65, zorder=3)
        ax_tr.scatter(dx[tb_r], dy[tb_r], color=col, marker="*", s=95, edgecolor="#F8FAFC", linewidth=0.65, zorder=4)

    ax_tr.set_xlim(-1.0, 21.5)
    ax_tr.set_ylim(-6.8, 4.5)

    # Card header
    ax_bg.text(
        0.745,
        0.805,
        "2024 Combine Comeback",
        color="#94A3B8",
        fontsize=6.9,
        fontweight="bold",
        family="DejaVu Sans",
        ha="center",
        va="center",
        zorder=3,
    )
    ax_tr.legend(
        loc="lower left",
        fontsize=5.6,
        frameon=True,
        facecolor="#0F172A",
        edgecolor="#334155",
        labelcolor="#E2E8F0",
        handlelength=1.1,
        borderpad=0.22,
    )

    OUT_PATH_1X.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH_2X.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PATH_1X, dpi=100, facecolor=bg_navy)
    fig.savefig(OUT_PATH_2X, dpi=200, facecolor=bg_navy)
    plt.close(fig)
    print(f"Saved 1x thumbnail: {OUT_PATH_1X}")
    print(f"Saved 2x thumbnail: {OUT_PATH_2X}")


if __name__ == "__main__":
    main()
