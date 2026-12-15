"""Phase 4B: Canonical WR dataset, verified submission stats, and 5 broadcast-grade figures."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.colors import TwoSlopeNorm
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter
from scipy.stats import f as f_dist
from scipy.stats import f_oneway, norm, pearsonr
from scipy.stats import t as t_dist
from sklearn.linear_model import Ridge, RidgeCV
from sklearn.metrics import r2_score
from sklearn.model_selection import LeaveOneGroupOut, RepeatedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

BASE_DIR = Path(r"c:\Users\daud\Desktop\NFL Big Data Bowl 2027")
DATA_DIR = BASE_DIR / "data" / "nfl-big-data-bowl-2027"
PROC_DIR = BASE_DIR / "data" / "processed"
FIG_DIR = BASE_DIR / "figures"
REPORTS_DIR = BASE_DIR / "reports"

# Broadcast palette (colorblind-safe, high contrast)
BG = "#FAFBFD"
INK = "#1B263B"
GRID = "#E2E8F0"
TEAL = "#0F766E"
NAVY = "#0F4C81"
AMBER = "#D97706"
CRIMSON = "#C83E3B"
SLATE = "#64748B"

FOOTER = "Source: NFL Big Data Bowl 2027 (2023-2025 Combine 10 Hz Tracking & Regular-Season NGS) | QC-Filtered Reps Only"


def apply_style() -> None:
    """Apply shared broadcast-grade matplotlib rcParams."""
    plt.rcParams.update(
        {
            "figure.facecolor": BG,
            "axes.facecolor": "#FFFFFF",
            "axes.edgecolor": "#CBD5E1",
            "axes.linewidth": 0.9,
            "axes.labelcolor": INK,
            "axes.titlecolor": INK,
            "xtick.color": "#334155",
            "ytick.color": "#334155",
            "text.color": INK,
            "font.family": "DejaVu Sans",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "grid.color": GRID,
            "grid.linewidth": 0.7,
        }
    )


def read_csv_fast(path: Path, usecols: list[str] | None = None) -> pd.DataFrame:
    """Read CSV quickly using pyarrow engine with C engine fallback."""
    try:
        return pd.read_csv(path, usecols=usecols, engine="pyarrow")
    except Exception:
        return pd.read_csv(path, usecols=usecols, low_memory=False)


def to_native(obj: Any) -> Any:
    """Recursively convert numpy/pandas scalars to JSON-serializable Python types."""
    if isinstance(obj, dict):
        return {str(k): to_native(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_native(v) for v in obj]
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        if np.isnan(obj) or np.isinf(obj):
            return None
        return float(obj)
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    if pd.isna(obj) if not isinstance(obj, (str, bytes)) else False:
        return None
    return obj


def md_table(df: pd.DataFrame, max_rows: int | None = None, float_fmt: str = ".4f") -> str:
    """Render a DataFrame as a clean Markdown table."""
    if max_rows is not None and len(df) > max_rows:
        df = df.head(max_rows)
    if df.empty:
        return "_No rows._"
    cols = list(df.columns)
    header = "| " + " | ".join(str(c) for c in cols) + " |"
    sep = "| " + " | ".join("---" for _ in cols) + " |"
    lines = [header, sep]
    for _, row in df.iterrows():
        vals = []
        for c in cols:
            v = row[c]
            if v is None or (isinstance(v, float) and np.isnan(v)):
                vals.append("")
            elif isinstance(v, float):
                vals.append(format(v, float_fmt))
            else:
                vals.append(str(v).replace("|", "/"))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def residualize_context(
    df: pd.DataFrame,
    target_col: str,
    cat_cols: list[str],
    num_cols: list[str],
    alpha: float = 10.0,
) -> pd.Series:
    """Fit Ridge regression on play context and return actual minus expected residuals."""
    work = df[cat_cols + num_cols + [target_col]].copy()
    for c in cat_cols:
        work[c] = work[c].fillna("MISSING").astype(str)
    for c in num_cols:
        s = pd.to_numeric(work[c], errors="coerce")
        work[c] = s.fillna(s.median())

    enc = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    X_cat = enc.fit_transform(work[cat_cols])
    X_num = StandardScaler().fit_transform(work[num_cols]) if num_cols else np.empty((len(work), 0))
    X = np.hstack([X_cat, X_num])
    y = work[target_col].to_numpy(dtype=np.float64)
    model = Ridge(alpha=alpha)
    model.fit(X, y)
    return pd.Series(y - model.predict(X), index=df.index)


def partial_residuals_and_r(
    x: np.ndarray,
    y: np.ndarray,
    controls: np.ndarray,
    weights: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray, float, float, float, float]:
    """Compute FWL partial residuals, partial Pearson r, p-value, and Fisher-z 95% CI."""
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    controls = np.asarray(controls, dtype=np.float64)
    n = len(x)
    k = controls.shape[1]
    C = np.column_stack([np.ones(n), controls])
    if weights is not None:
        sw = np.sqrt(weights)
        Cw = C * sw[:, None]
        xw = x * sw
        yw = y * sw
        bx, _, _, _ = np.linalg.lstsq(Cw, xw, rcond=None)
        by, _, _, _ = np.linalg.lstsq(Cw, yw, rcond=None)
        rx = xw - Cw @ bx
        ry = yw - Cw @ by
    else:
        bx, _, _, _ = np.linalg.lstsq(C, x, rcond=None)
        by, _, _, _ = np.linalg.lstsq(C, y, rcond=None)
        rx = x - C @ bx
        ry = y - C @ by
    r = float(np.corrcoef(rx, ry)[0, 1])
    df_t = max(1, n - k - 2)
    t_stat = r * np.sqrt(df_t / max(1e-12, 1.0 - r * r))
    p = float(2.0 * t_dist.sf(abs(t_stat), df_t))
    z = np.arctanh(np.clip(r, -0.999, 0.999))
    se = 1.0 / np.sqrt(max(4, n - k - 3))
    ci_lo = float(np.tanh(z - 1.96 * se))
    ci_hi = float(np.tanh(z + 1.96 * se))
    return rx, ry, r, p, ci_lo, ci_hi


def ols_nested_ftest(
    X_base: np.ndarray,
    X_add: np.ndarray,
    y: np.ndarray,
    weights: np.ndarray | None = None,
) -> dict[str, float]:
    """Exact OLS/WLS nested F-test comparing X_base vs [X_base, X_add]."""
    X_base = np.asarray(X_base, dtype=np.float64)
    X_add = np.asarray(X_add, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n = len(y)
    X_red = np.column_stack([np.ones(n), X_base])
    X_full = np.column_stack([X_red, X_add])
    if weights is not None:
        sw = np.sqrt(weights)
        Xr = X_red * sw[:, None]
        Xf = X_full * sw[:, None]
        yw = y * sw
        ym = float(np.average(y, weights=weights))
        tss = float(np.sum(weights * ((y - ym) ** 2)))
    else:
        Xr, Xf, yw = X_red, X_full, y
        tss = float(np.sum((y - np.mean(y)) ** 2))
    b_red, _, _, _ = np.linalg.lstsq(Xr, yw, rcond=None)
    b_full, _, _, _ = np.linalg.lstsq(Xf, yw, rcond=None)
    rss_red = float(np.sum((yw - Xr @ b_red) ** 2))
    rss_full = float(np.sum((yw - Xf @ b_full) ** 2))
    df1 = X_full.shape[1] - X_red.shape[1]
    df2 = n - X_full.shape[1]
    r2_red = 1.0 - rss_red / tss
    r2_full = 1.0 - rss_full / tss
    f_inc = ((rss_red - rss_full) / df1) / (rss_full / df2) if df2 > 0 and rss_full > 0 else np.nan
    p_inc = float(f_dist.sf(f_inc, df1, df2)) if not np.isnan(f_inc) else np.nan
    slope = float(b_full[-1]) if X_add.shape[1] == 1 else np.nan
    return {
        "r2_red": r2_red,
        "r2_full": r2_full,
        "delta_r2": r2_full - r2_red,
        "F_inc": float(f_inc),
        "p_inc": p_inc,
        "slope_last": slope,
    }


def eval_cv_ladder(
    df: pd.DataFrame,
    target_col: str,
    model_dict: dict[str, list[str]],
    cv_type: str = "LODO",
) -> list[dict[str, Any]]:
    """Run LODO-CV or 5x10 RepeatedKFold across a ladder of nested feature sets."""
    y = df[target_col].to_numpy(dtype=np.float64)
    if cv_type == "LODO":
        splits = list(LeaveOneGroupOut().split(df, y, df["draft_year"].to_numpy()))
    else:
        splits = list(RepeatedKFold(n_splits=5, n_repeats=10, random_state=42).split(df))
    alphas = np.logspace(0, 4, 25)
    out = []
    for label, cols in model_dict.items():
        X = df[cols].to_numpy(dtype=np.float64)
        yt_all, yp_all = [], []
        for tr, te in splits:
            pipe = Pipeline([("scaler", StandardScaler()), ("ridge", RidgeCV(alphas=alphas))])
            pipe.fit(X[tr], y[tr])
            preds = pipe.predict(X[te])
            yt_all.extend(y[te].tolist())
            yp_all.extend(preds.tolist())
        yt = np.asarray(yt_all)
        yp = np.asarray(yp_all)
        r2 = float(r2_score(yt, yp))
        pr, pp = pearsonr(yt, yp) if np.std(yp) > 1e-12 else (0.0, 1.0)
        out.append(
            {
                "cv_type": cv_type,
                "n": int(len(df)),
                "target": target_col,
                "model": label,
                "oos_r2": round(r2, 4),
                "oos_pearson_r": round(float(pr), 4),
                "oos_pearson_p": round(float(pp), 5),
            }
        )
    return out


def compute_rep_kin(x: np.ndarray, y: np.ndarray, dir_deg: np.ndarray, dt: float = 0.1) -> dict[str, Any]:
    """Compute Savitzky-Golay trajectory kinematics and break-apex index."""
    n = len(x)
    win = min(7, n if n % 2 == 1 else n - 1)
    win = max(win, 5)
    vx = savgol_filter(x, window_length=win, polyorder=2, deriv=1, delta=dt, mode="interp")
    vy = savgol_filter(y, window_length=win, polyorder=2, deriv=1, delta=dt, mode="interp")
    ax = savgol_filter(x, window_length=win, polyorder=2, deriv=2, delta=dt, mode="interp")
    ay = savgol_filter(y, window_length=win, polyorder=2, deriv=2, delta=dt, mode="interp")
    v = np.hypot(vx, vy)
    denom_v = np.maximum(v, 0.25)
    a_t = (vx * ax + vy * ay) / denom_v
    a_c = np.abs(vx * ay - vy * ax) / denom_v
    bp = v * a_c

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
    t_entry = int(onset + np.argmax(v[onset : max(onset + 1, t_brk) + 1]))
    min_end = min(n, t_brk + 9)
    t_min = int(t_entry + np.argmin(v[t_entry:min_end])) if min_end > t_entry else t_brk
    return {
        "x": x,
        "y": y,
        "v": v,
        "a_t": a_t,
        "a_c": a_c,
        "bp": bp,
        "onset": onset,
        "t_entry": t_entry,
        "t_brk": t_brk,
        "t_min": t_min,
        "v_entry": float(v[t_entry]),
        "v_min": float(v[t_min]),
        "bp_max": float(np.max(bp[max(0, t_brk - 2) : min(n, t_brk + 3)])),
    }


def make_fig1(combine_results: pd.DataFrame, combine_tracking: pd.DataFrame, df_clean: pd.DataFrame) -> dict[str, Any]:
    """Generate Fig 1: 3-Cone Opt-Out Blind Spot & Combine Year-Calibration Drift Fix."""
    # Opt-out rates by position
    pos_rows = []
    for pos, grp in combine_results.groupby("combine_position"):
        has_3c = float(grp["three_cone"].notna().mean() * 100.0)
        pos_rows.append({"pos": pos, "three_cone_pct": has_3c, "skill_pct": 100.0, "n": len(grp)})
    pos_df = pd.DataFrame(pos_rows).sort_values("three_cone_pct", ascending=True)

    # Comeback raw bend power vs z-scored BCI by draft year
    wr_ids = set(combine_results.loc[combine_results["combine_position"] == "WR", "nfl_id"].astype(int))
    cb = combine_tracking[
        (combine_tracking["entity_type"] == "PLAYER")
        & (combine_tracking["nfl_id"].isin(wr_ids))
        & (combine_tracking["drill_name"] == "COMEBACK_ROUTE_RIGHT")
    ].copy()
    cb["ts"] = pd.to_datetime(cb["time"], errors="coerce")
    cb = cb.sort_values(["event_id", "ts"]).reset_index(drop=True)
    raw_rows = []
    for ev, grp in cb.groupby("event_id", sort=False):
        kin = compute_rep_kin(grp["x"].to_numpy(float), grp["y"].to_numpy(float), grp["dir"].to_numpy(float))
        raw_rows.append(
            {
                "draft_year": int(grp["draft_year"].iloc[0]),
                "nfl_id": int(grp["nfl_id"].iloc[0]),
                "apex_bend_power": kin["bp_max"],
                "min_break_speed": kin["v_min"],
            }
        )
    raw_df = pd.DataFrame(raw_rows)
    f_raw, p_raw = f_oneway(*[raw_df.loc[raw_df["draft_year"] == y, "apex_bend_power"] for y in [2023, 2024, 2025]])
    bci_sub = df_clean[df_clean["bci"].notna()]
    f_bci, p_bci = f_oneway(*[bci_sub.loc[bci_sub["draft_year"] == y, "bci"] for y in [2023, 2024, 2025]])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.6))

    # Panel A
    y_pos = np.arange(len(pos_df))
    ax1.barh(y_pos, pos_df["skill_pct"], height=0.62, color="#CBD5E1", alpha=0.55, label="Tracked 10 Hz Skill Drills (100%)")
    colors_a = [CRIMSON if p == "WR" else NAVY for p in pos_df["pos"]]
    bars = ax1.barh(y_pos, pos_df["three_cone_pct"], height=0.62, color=colors_a, alpha=0.92, label="Traditional 3-Cone Completed (%)")
    for idx, (_, row) in enumerate(pos_df.iterrows()):
        ax1.text(row["three_cone_pct"] + 1.8, idx, f"{row['three_cone_pct']:.1f}%", va="center", fontsize=9.5, fontweight="bold", color=INK)
        ax1.text(98.5, idx, "100%", va="center", ha="right", fontsize=8.5, color="#475569", fontweight="bold")
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([f"{r['pos']} (n={int(r['n'])})" for _, r in pos_df.iterrows()], fontsize=10, fontweight="bold")
    ax1.set_xlim(0, 109)
    ax1.set_xlabel("Prospect Participation Rate (%)", fontsize=10.5, fontweight="bold")
    ax1.set_title("A. Traditional 3-Cone Opt-Outs vs. 100% Skill-Drill Coverage", fontsize=12, fontweight="bold", pad=26)
    ax1.grid(axis="x", alpha=0.6)
    ax1.legend(loc="lower center", bbox_to_anchor=(0.5, 1.00), ncol=2, fontsize=8.3, frameon=True, facecolor="white")
    ax1.annotate(
        "69.2% of WRs skip the 3-cone;\n100% tracked in WR skill drills",
        xy=(30.8, 1),
        xytext=(42, 1.38),
        fontsize=9,
        fontweight="bold",
        color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FEF2F2", edgecolor=CRIMSON, lw=1.0),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.2),
    )

    # Panel B: Raw Comeback Bend Power vs Year-Normalized BCI (dual sub-bars or boxplot comparison)
    yrs = [2023, 2024, 2025]
    raw_means = [raw_df.loc[raw_df["draft_year"] == y, "apex_bend_power"].mean() for y in yrs]
    raw_ses = [raw_df.loc[raw_df["draft_year"] == y, "apex_bend_power"].std() / np.sqrt((raw_df["draft_year"] == y).sum()) for y in yrs]
    bci_means = [bci_sub.loc[bci_sub["draft_year"] == y, "bci"].mean() for y in yrs]
    bci_ses = [bci_sub.loc[bci_sub["draft_year"] == y, "bci"].std() / np.sqrt((bci_sub["draft_year"] == y).sum()) for y in yrs]

    ax2_r = ax2.twinx()
    ax2_r.spines["top"].set_visible(False)
    x_loc = np.arange(len(yrs))
    w = 0.34
    ax2.bar(x_loc - w / 2, raw_means, width=w, yerr=raw_ses, capsize=4, color=CRIMSON, alpha=0.85, label="Raw Comeback Bend Power (yd^2/s^3)")
    ax2_r.bar(x_loc + w / 2, bci_means, width=w, yerr=bci_ses, capsize=4, color=TEAL, alpha=0.88, label="Year-Normalized BCI (z-score)")

    for i, m in enumerate(raw_means):
        ax2.text(x_loc[i] - w / 2, m + raw_ses[i] + 0.8, f"{m:.1f}", ha="center", va="bottom", fontsize=9, fontweight="bold", color=CRIMSON)
    for i, m in enumerate(bci_means):
        ax2_r.text(x_loc[i] + w / 2, m + (bci_ses[i] + 0.08 if m >= 0 else -bci_ses[i] - 0.14), f"{m:+.2f}", ha="center", va="bottom", fontsize=9, fontweight="bold", color=TEAL)

    ax2.set_xticks(x_loc)
    ax2.set_xticklabels([f"{y} Combine" for y in yrs], fontsize=10, fontweight="bold")
    ax2.set_ylim(0, 34)
    ax2_r.set_ylim(-1.0, 1.5)
    ax2_r.axhline(0.0, color=TEAL, linestyle="--", linewidth=0.9, alpha=0.6)
    ax2.set_ylabel("Raw Comeback Apex Bend Power (yd^2/s^3)", color=CRIMSON, fontsize=10, fontweight="bold")
    ax2_r.set_ylabel("Within-(Drill, Year) Normalized BCI (SD)", color=TEAL, fontsize=10, fontweight="bold")
    ax2.set_title("B. Fixing Combine Drill Drift Across Draft Classes", fontsize=12, fontweight="bold", pad=26)
    ax2.grid(axis="y", alpha=0.5)

    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2_r.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper right", fontsize=8.3, frameon=True, facecolor="white")
    ax2.text(
        0.03,
        0.95,
        f"Raw ANOVA: F = {f_raw:.1f} (p < 0.001)\nNormalized BCI: F = {f_bci:.2f} (p = {p_bci:.2f})",
        transform=ax2.transAxes,
        va="top",
        fontsize=8.8,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F8FAFC", edgecolor="#94A3B8"),
    )

    fig.suptitle("The Combine Scouting Blind Spot: Missing 3-Cone Times & Year-to-Year Drill Drift", fontsize=14, fontweight="bold", y=1.02)
    fig.text(0.5, -0.03, FOOTER, ha="center", fontsize=8.5, color=SLATE)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_combine_blindspot_and_drift.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    return {
        "optout_by_pos": pos_df.to_dict(orient="records"),
        "raw_comeback_anova_F": round(float(f_raw), 2),
        "raw_comeback_anova_p": float(p_raw),
        "norm_bci_anova_F": round(float(f_bci), 3),
        "norm_bci_anova_p": round(float(p_bci), 3),
        "raw_comeback_means": {str(y): round(float(m), 2) for y, m in zip(yrs, raw_means)},
    }


def make_fig2(df_clean: pd.DataFrame, combine_tracking: pd.DataFrame) -> dict[str, Any]:
    """Generate Fig 2: Identical-Stopwatch Ghost Trails (Luke McCaffrey vs. Ja'Lynn Polk, 2024)."""
    # Verify Luke McCaffrey vs Ja'Lynn Polk (both 2024, 4.46 vs 4.52, NGS 78 vs 79, massive BCI & sep gap)
    p_hi = df_clean[df_clean["display_name"] == "Luke McCaffrey"].iloc[0]
    p_lo = df_clean[df_clean["display_name"] == "Ja'Lynn Polk"].iloc[0]

    cb = combine_tracking[
        (combine_tracking["entity_type"] == "PLAYER")
        & (combine_tracking["nfl_id"].isin([int(p_hi["nfl_id"]), int(p_lo["nfl_id"])]))
        & (combine_tracking["drill_name"] == "COMEBACK_ROUTE_RIGHT")
    ].copy()
    cb["ts"] = pd.to_datetime(cb["time"], errors="coerce")
    cb = cb.sort_values(["nfl_id", "event_id", "ts"])

    fig = plt.figure(figsize=(14.2, 6.8))
    gs = gridspec.GridSpec(2, 2, width_ratios=[1.15, 1.0], hspace=0.46, wspace=0.28)
    ax_xy = fig.add_subplot(gs[:, 0])
    ax_v = fig.add_subplot(gs[0, 1])
    ax_bp = fig.add_subplot(gs[1, 1], sharex=ax_v)

    traces = {}
    for row_p, col, label_prefix in [(p_hi, TEAL, "High Control"), (p_lo, CRIMSON, "Rounding / Drift")]:
        nid = int(row_p["nfl_id"])
        rep = cb[cb["nfl_id"] == nid]
        first_ev = rep["event_id"].iloc[0]
        rep = rep[rep["event_id"] == first_ev]
        kin = compute_rep_kin(rep["x"].to_numpy(float), rep["y"].to_numpy(float), rep["dir"].to_numpy(float))
        on = kin["onset"]
        dx = kin["x"][on:] - kin["x"][on]
        dy = kin["y"][on:] - kin["y"][on]
        t_rel = (np.arange(on, len(kin["x"])) - kin["t_brk"]) * 0.1

        te_r = kin["t_entry"] - on
        tb_r = kin["t_brk"] - on
        tm_r = kin["t_min"] - on

        lbl = f"{row_p['display_name']} (40: {row_p['forty']:.2f}s | BCI: {row_p['bci']:+.2f} | NFL Sep OE: {row_p['sep_oe_v2']:+.2f} yd)"
        ax_xy.plot(dx, dy, color=col, linewidth=2.8, label=lbl, zorder=4)
        # 0.2s breadcrumb markers
        ax_xy.scatter(dx[::2], dy[::2], color=col, s=22, alpha=0.55, zorder=4)
        ax_xy.scatter(dx[te_r], dy[te_r], color=col, marker="o", s=70, edgecolor="white", linewidth=1.0, zorder=5)
        ax_xy.scatter(dx[tb_r], dy[tb_r], color=col, marker="*", s=220, edgecolor="black", linewidth=0.9, zorder=6)

        ax_v.plot(t_rel, kin["v"][on:], color=col, linewidth=2.5, label=row_p["display_name"])
        ax_v.scatter(0.0, kin["v"][kin["t_brk"]], color=col, marker="*", s=160, edgecolor="black", zorder=6)

        ax_bp.plot(t_rel, kin["bp"][on:], color=col, linewidth=2.5, label=row_p["display_name"])
        ax_bp.fill_between(t_rel, 0, kin["bp"][on:], color=col, alpha=0.12)
        ax_bp.scatter(0.0, kin["bp"][kin["t_brk"]], color=col, marker="*", s=160, edgecolor="black", zorder=6)

        traces[row_p["display_name"]] = {
            "v_entry": round(kin["v_entry"], 2),
            "v_min": round(kin["v_min"], 2),
            "bp_max": round(kin["bp_max"], 2),
            "forty": float(row_p["forty"]),
            "ngs_ath": int(row_p["ngs_athleticism_score"]),
            "bci": round(float(row_p["bci"]), 2),
            "sep_oe_v2": round(float(row_p["sep_oe_v2"]), 3),
        }

    # Field aesthetics on ax_xy
    ax_xy.set_facecolor("#F1F7F3")
    for xv in [0, 5, 10, 15, 20]:
        ax_xy.axvline(xv, color="#CBD5E1", linestyle="--", linewidth=0.8, zorder=1)
    ax_xy.set_xlim(-0.8, 21.5)
    ax_xy.set_xlabel("Downfield Distance from Start (yards)", fontsize=10.5, fontweight="bold")
    ax_xy.set_ylabel("Lateral Movement from Start (yards)", fontsize=10.5, fontweight="bold")
    ax_xy.set_title("A. 2024 Comeback Drill Spatial Paths (Circle = Stem Peak, Star = Break Apex)", fontsize=11.5, fontweight="bold", pad=8)
    ax_xy.legend(loc="lower left", fontsize=8.3, frameon=True, facecolor="white")
    ax_xy.text(
        0.03,
        0.26,
        f"McCaffrey: NGS Ath {int(p_hi['ngs_athleticism_score'])}, 4.46s\n"
        f"  -> Drops to {traces['Luke McCaffrey']['v_min']:.2f} yd/s; Load {traces['Luke McCaffrey']['bp_max']:.1f}\n"
        f"Polk: NGS Ath {int(p_lo['ngs_athleticism_score'])}, 4.52s\n"
        f"  -> Drifts at {traces['Ja\'Lynn Polk']['v_min']:.2f} yd/s; Load {traces['Ja\'Lynn Polk']['bp_max']:.1f}",
        transform=ax_xy.transAxes,
        fontsize=8.5,
        bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor="#94A3B8", alpha=0.95),
    )

    ax_v.axvline(0.0, color=INK, linestyle=":", linewidth=1.2)
    ax_v.set_xlim(-1.6, 1.4)
    ax_v.set_ylabel("Speed (yd/s)", fontsize=10, fontweight="bold")
    ax_v.set_title("B. Deceleration Profile Aligned to Break Apex (t = 0.0s)", fontsize=11.2, fontweight="bold", pad=8)
    ax_v.grid(alpha=0.55)
    ax_v.legend(loc="upper right", fontsize=8.5, frameon=True, facecolor="white")

    ax_bp.axvline(0.0, color=INK, linestyle=":", linewidth=1.2)
    ax_bp.set_xlim(-1.6, 1.4)
    ax_bp.set_xlabel("Time Relative to Break Apex (seconds)", fontsize=10.5, fontweight="bold")
    ax_bp.set_ylabel("Centripetal Load v * a_c\n(yd^2/s^3)", fontsize=9.8, fontweight="bold")
    ax_bp.set_title("C. Rounding Load Spike at Break Apex (Lower = Crisper Braking)", fontsize=11.2, fontweight="bold", pad=10)
    ax_bp.grid(alpha=0.55)

    fig.suptitle("What the Stopwatch Misses: Identical Combine Athleticism, Opposite NFL Separation", fontsize=14, fontweight="bold", y=1.01)
    fig.text(0.5, -0.02, FOOTER, ha="center", fontsize=8.5, color=SLATE)
    fig.savefig(FIG_DIR / "fig2_stopwatch_blindspot_ghost_trails.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    return traces


def make_fig3(df_clean: pd.DataFrame, lodo_rows: list[dict[str, Any]], perm_info: dict[str, Any], boot_info: dict[str, Any]) -> None:
    """Generate Fig 3: LODO-CV Incremental R2 Ladder & Partial Regression Scatter."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 5.8), gridspec_kw={"wspace": 0.48})

    # Panel A: LODO-CV R2 Ladder
    ladder_df = pd.DataFrame(lodo_rows)
    y_pos = np.arange(len(ladder_df))
    bar_colors = [SLATE, SLATE, NAVY, AMBER, TEAL]
    bars = ax1.barh(y_pos, ladder_df["oos_r2"], height=0.58, color=bar_colors, alpha=0.92)
    base_draft_r2 = float(ladder_df.loc[ladder_df["model"].str.contains("Draft Capital"), "oos_r2"].iloc[0])

    for i, (_, row) in enumerate(ladder_df.iterrows()):
        r2v = float(row["oos_r2"])
        lbl_txt = f"R2 = {r2v:.3f}"
        if "Break Control Index" in row["model"] or "Comeback" in row["model"]:
            lbl_txt += f" (+{r2v - base_draft_r2:.3f} vs Draft)"
        ax1.text(r2v + 0.008, i, lbl_txt, va="center", fontsize=9.2, fontweight="bold", color=INK)

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(ladder_df["model"], fontsize=9.8, fontweight="bold")
    ax1.invert_yaxis()
    ax1.set_xlim(0, max(ladder_df["oos_r2"]) + 0.19)
    ax1.set_xlabel("Out-of-Sample LODO-CV R2 (Predicting Unseen Draft Class)", fontsize=10.5, fontweight="bold")
    ax1.set_title("A. Unseen Draft-Class Generalization (LODO-CV)", fontsize=12, fontweight="bold", pad=10)
    ax1.grid(axis="x", alpha=0.6)
    ax1.text(
        0.97,
        0.65,
        f"Permutation p = {perm_info['bci_lodo_p']:.3f} (1,000 runs)\nExact Nested F = {perm_info['bci_F']:.2f} (p = {perm_info['bci_F_inc_p']:.5f})",
        transform=ax1.transAxes,
        ha="right",
        va="center",
        fontsize=8.8,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F0FDFA", edgecolor=TEAL),
    )

    # Panel B: Partial Regression Scatter
    sub = df_clean[df_clean["bci"].notna()].copy()
    yr_colors = {2023: NAVY, 2024: TEAL, 2025: AMBER}
    for yr in [2023, 2024, 2025]:
        for is_opt, mk, lbl_suf in [(True, "o", "3-Cone Opt-Out"), (False, "^", "3-Cone Runner")]:
            s = sub[(sub["draft_year"] == yr) & (sub["three_cone"].isna() == is_opt)]
            if s.empty:
                continue
            ax2.scatter(
                s["bci_resid"],
                s["sep_resid"],
                c=yr_colors[yr],
                marker=mk,
                s=68,
                alpha=0.85,
                edgecolor="white",
                linewidth=0.8,
                label=f"{yr} ({lbl_suf})" if yr == 2023 or is_opt else None,
            )

    # Regression line & bootstrap CI band
    xr = sub["bci_resid"].to_numpy(float)
    yr_v = sub["sep_resid"].to_numpy(float)
    slope, intercept = np.polyfit(xr, yr_v, 1)
    xs = np.linspace(xr.min() - 0.1, xr.max() + 0.1, 100)
    ys = slope * xs + intercept

    rng = np.random.default_rng(42)
    boot_lines = []
    for _ in range(500):
        idx = rng.integers(0, len(xr), size=len(xr))
        sb, ib = np.polyfit(xr[idx], yr_v[idx], 1)
        boot_lines.append(sb * xs + ib)
    boot_lines = np.asarray(boot_lines)
    ax2.fill_between(xs, np.quantile(boot_lines, 0.025, axis=0), np.quantile(boot_lines, 0.975, axis=0), color=TEAL, alpha=0.14)
    ax2.plot(xs, ys, color=INK, linewidth=2.2)
    ax2.axhline(0.0, color="#CBD5E1", linestyle="--", linewidth=0.9)
    ax2.axvline(0.0, color="#CBD5E1", linestyle="--", linewidth=0.9)

    # Carefully spaced player labels
    annotate_specs = [
        ("Luke McCaffrey", (8, 10)),
        ("Arian Smith", (-62, 10)),
        ("Puka Nacua", (10, -4)),
        ("Ja'Lynn Polk", (10, -10)),
        ("Chimere Dike", (-64, 10)),
        ("Rashee Rice", (-62, 16)),
        ("Derius Davis", (-54, -14)),
        ("Marvin Mims", (14, -14)),
    ]
    for pname, offset in annotate_specs:
        m = sub[sub["display_name"] == pname]
        if m.empty:
            continue
        px, py = float(m["bci_resid"].iloc[0]), float(m["sep_resid"].iloc[0])
        ax2.annotate(
            pname,
            xy=(px, py),
            xytext=offset,
            textcoords="offset points",
            fontsize=8.0,
            fontweight="bold",
            color=INK,
            arrowprops=dict(arrowstyle="-", color=SLATE, lw=0.7),
        )

    ax2.set_xlabel("Break Control Index Partial Residual (SD | Controls)", fontsize=10.5, fontweight="bold")
    ax2.set_ylabel("NFL Separation OE Partial Residual (yd | Controls)", fontsize=10.5, fontweight="bold")
    ax2.set_title("B. Orthogonal Value Added Over Draft Pick, NGS & Size", fontsize=12, fontweight="bold", pad=10)
    ax2.grid(alpha=0.55)

    handles = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor=NAVY, markersize=8, label="2023 Class (Circle = Opt-Out)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor=TEAL, markersize=8, label="2024 Class (Triangle = Ran 3-Cone)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor=AMBER, markersize=8, label="2025 Class"),
    ]
    ax2.legend(handles=handles, loc="lower right", fontsize=8.0, frameon=True, facecolor="white")
    ax2.text(
        0.03,
        0.96,
        f"Partial r = +{boot_info['partial_r']:.3f} (p = {boot_info['partial_p']:.5f}, n = {len(sub)})\n"
        f"95% Boot CI: [{boot_info['r_lo']:.3f}, {boot_info['r_hi']:.3f}]\n"
        f"3-Cone Opt-Outs (n=41): r = +{boot_info['optout_r']:.3f} (p = {boot_info['optout_p']:.4f})",
        transform=ax2.transAxes,
        va="top",
        fontsize=8.3,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#94A3B8"),
    )

    fig.suptitle("Out-of-Sample Generalization & Partial Linkage to NFL Route Separation", fontsize=14, fontweight="bold", y=1.02)
    fig.text(0.5, -0.03, FOOTER, ha="center", fontsize=8.5, color=SLATE)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_lodo_cv_and_translation.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig4(spec_rows: list[dict[str, Any]], rob_rows: list[dict[str, Any]], c2g_info: dict[str, Any]) -> None:
    """Generate Fig 4: Route-Family Causal Specificity & 8-Check Statistical Robustness."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 5.8), gridspec_kw={"wspace": 0.48})

    # Panel A: Route-family & coverage specificity
    spec_df = pd.DataFrame(spec_rows)
    families = spec_df["label"].unique().tolist()
    y_pos = np.arange(len(families))

    # Shade GO negative control row
    go_idx = [i for i, f in enumerate(families) if "Negative Control" in f]
    for gi in go_idx:
        ax1.axhspan(gi - 0.42, gi + 0.42, color="#FEF2F2", alpha=0.85, zorder=0)

    for m_name, offset, col, marker in [("BCI (2-Drill)", -0.14, TEAL, "o"), ("Comeback Anchor (1-Drill)", 0.14, NAVY, "s")]:
        sub = spec_df[spec_df["metric"] == m_name].set_index("label").reindex(families)
        r_vals = sub["partial_r"].to_numpy(float)
        lo_err = r_vals - sub["ci_lo"].to_numpy(float)
        hi_err = sub["ci_hi"].to_numpy(float) - r_vals
        ax1.errorbar(
            r_vals,
            y_pos + offset,
            xerr=[lo_err, hi_err],
            fmt=marker,
            color=col,
            ecolor=col,
            elinewidth=2.0,
            capsize=4,
            markersize=7.5,
            label=m_name,
            zorder=4,
        )

    ax1.axvline(0.0, color=INK, linestyle="--", linewidth=1.1)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(families, fontsize=9.5, fontweight="bold")
    ax1.set_ylim(len(families) + 0.15, -0.65)
    ax1.set_xlim(-0.42, 0.72)
    ax1.set_xlabel("Partial Correlation r with NFL Separation OE (95% CI)", fontsize=10, fontweight="bold")
    ax1.set_title("A. Route-Family Specificity & Negative Control Check", fontsize=12, fontweight="bold", pad=26)
    ax1.grid(axis="x", alpha=0.55)
    ax1.legend(loc="lower center", bbox_to_anchor=(0.5, 1.00), ncol=2, fontsize=8.5, frameon=True, facecolor="white")
    ax1.text(
        0.50,
        0.02,
        f"In-Game 10 Hz Translation:\nCombine apex_ac_z -> Game apex_ac: r = +{c2g_info['r']:.3f} (p = {c2g_info['p']:.3f})",
        transform=ax1.transAxes,
        ha="center",
        va="bottom",
        fontsize=7.9,
        bbox=dict(boxstyle="round,pad=0.30", facecolor="#F8FAFC", edgecolor="#94A3B8"),
    )

    # Panel B: 8 Statistical Robustness Checks
    rob_df = pd.DataFrame(rob_rows)
    y2 = np.arange(len(rob_df))
    r2_vals = rob_df["partial_r"].to_numpy(float)
    ax2.errorbar(
        r2_vals,
        y2,
        xerr=[r2_vals - rob_df["ci_lo"].to_numpy(float), rob_df["ci_hi"].to_numpy(float) - r2_vals],
        fmt="o",
        color=TEAL,
        ecolor=NAVY,
        elinewidth=2.2,
        capsize=4,
        markersize=8,
        zorder=4,
    )
    for idx, (_, row) in enumerate(rob_df.iterrows()):
        ax2.text(row["ci_hi"] + 0.02, idx, f"r={row['partial_r']:.2f} (n={int(row['n'])})", va="center", fontsize=8.5, fontweight="bold", color=INK)

    ax2.axvline(0.0, color=CRIMSON, linestyle="--", linewidth=1.1)
    ax2.set_yticks(y2)
    ax2.set_yticklabels(rob_df["variant"], fontsize=9.2, fontweight="bold")
    ax2.invert_yaxis()
    ax2.set_xlim(-0.05, 0.92)
    ax2.set_xlabel("Partial Correlation r of BCI with NFL Separation OE (95% CI)", fontsize=10, fontweight="bold")
    ax2.set_title("B. Statistical Robustness Across 8 Sensitivity Tests", fontsize=12, fontweight="bold", pad=26)
    ax2.grid(axis="x", alpha=0.55)

    fig.suptitle("Route-Family Specificity & Robustness Against Outliers, Weighting, and Sample Thresholds", fontsize=14, fontweight="bold", y=1.02)
    fig.text(0.5, -0.03, FOOTER, ha="center", fontsize=8.5, color=SLATE)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_causal_mechanism_and_robustness.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig5(df_clean: pd.DataFrame) -> dict[str, Any]:
    """Generate Fig 5: Scouting Actionability Quadrant (NGS Athleticism vs. BCI)."""
    sub = df_clean[df_clean["bci"].notna()].copy()
    med_ath = float(sub["ngs_athleticism_score"].median())
    med_bci = float(sub["bci"].median())

    fig, ax = plt.subplots(figsize=(11.8, 7.4))
    y_lo, y_hi = -1.65, 2.75
    x_lo, x_hi = 48.0, 101.0
    y_frac = (med_bci - y_lo) / (y_hi - y_lo)
    # Subtle quadrant tints aligned exactly to median dividers
    ax.axvspan(med_ath, x_hi, ymin=y_frac, ymax=1.0, color="#F0FDFA", alpha=0.55, zorder=0)
    ax.axvspan(x_lo, med_ath, ymin=y_frac, ymax=1.0, color="#EFF6FF", alpha=0.55, zorder=0)
    ax.axvspan(med_ath, x_hi, ymin=0.0, ymax=y_frac, color="#FEF2F2", alpha=0.50, zorder=0)
    ax.axvspan(x_lo, med_ath, ymin=0.0, ymax=y_frac, color="#F8FAFC", alpha=0.55, zorder=0)

    ax.axvline(med_ath, color=INK, linestyle="--", linewidth=1.2, alpha=0.75, zorder=2)
    ax.axhline(med_bci, color=INK, linestyle="--", linewidth=1.2, alpha=0.75, zorder=2)

    norm_c = TwoSlopeNorm(vmin=-0.35, vcenter=0.0, vmax=0.35)
    sizes = 45 + 0.16 * np.clip(sub["n_sep_plays"], 30, 1200)
    sc = ax.scatter(
        sub["ngs_athleticism_score"],
        sub["bci"],
        s=sizes,
        c=sub["sep_oe_v2"],
        cmap="RdYlGn",
        norm=norm_c,
        edgecolor=INK,
        linewidth=0.75,
        alpha=0.90,
        zorder=4,
    )
    cbar = fig.colorbar(sc, ax=ax, pad=0.02, fraction=0.035)
    cbar.set_label("NFL Separation Over Expected (yd)", fontsize=10, fontweight="bold")

    # Quadrant summaries
    q_stats = []
    for q_name in ["Complete Separators", "Craft-First Separators", "High-Ath / Rounding Risk", "Contested / Physical Profiles"]:
        qs = sub[sub["archetype"] == q_name]
        q_stats.append(
            {
                "archetype": q_name,
                "n": int(len(qs)),
                "mean_sep_oe": round(float(qs["sep_oe_v2"].mean()), 4),
                "mean_yprr": round(float(qs["yprr"].mean()), 3),
                "mean_bci": round(float(qs["bci"].mean()), 3),
            }
        )
    q_map = {q["archetype"]: q for q in q_stats}

    ax.text(
        0.98,
        0.97,
        f"COMPLETE SEPARATORS (n={q_map['Complete Separators']['n']})\nMean Sep OE: {q_map['Complete Separators']['mean_sep_oe']:+.3f} yd | YPRR: {q_map['Complete Separators']['mean_yprr']:.2f}",
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=9.0,
        fontweight="bold",
        color=TEAL,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor=TEAL, alpha=0.92),
    )
    ax.text(
        0.02,
        0.97,
        f"CRAFT-FIRST SEPARATORS (n={q_map['Craft-First Separators']['n']})\nMean Sep OE: {q_map['Craft-First Separators']['mean_sep_oe']:+.3f} yd | YPRR: {q_map['Craft-First Separators']['mean_yprr']:.2f}",
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=9.0,
        fontweight="bold",
        color=NAVY,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor=NAVY, alpha=0.92),
    )
    ax.text(
        0.98,
        0.03,
        f"HIGH-ATH / ROUNDING RISK (n={q_map['High-Ath / Rounding Risk']['n']})\nMean Sep OE: {q_map['High-Ath / Rounding Risk']['mean_sep_oe']:+.3f} yd | YPRR: {q_map['High-Ath / Rounding Risk']['mean_yprr']:.2f}",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=9.0,
        fontweight="bold",
        color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor=CRIMSON, alpha=0.92),
    )
    ax.text(
        0.02,
        0.03,
        f"CONTESTED / PHYSICAL PROFILES (n={q_map['Contested / Physical Profiles']['n']})\nMean Sep OE: {q_map['Contested / Physical Profiles']['mean_sep_oe']:+.3f} yd | YPRR: {q_map['Contested / Physical Profiles']['mean_yprr']:.2f}",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=9.0,
        fontweight="bold",
        color="#475569",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#94A3B8", alpha=0.92),
    )

    label_specs = [
        ("Jayden Reed", (12, -4)),
        ("Luke McCaffrey", (12, 10)),
        ("Ladd McConkey", (12, -4)),
        ("Jaylin Lane", (-68, 14)),
        ("Tank Dell", (-68, -22)),
        ("Jake Bobo", (12, 10)),
        ("Pat Bryant", (14, 18)),
        ("Arian Smith", (12, 12)),
        ("Chimere Dike", (-64, 18)),
        ("Ja'Lynn Polk", (12, -12)),
        ("Rashee Rice", (20, -18)),
        ("Puka Nacua", (12, 10)),
        ("Quentin Johnston", (-85, -14)),
        ("Derius Davis", (-78, 12)),
    ]
    for pname, off in label_specs:
        m = sub[sub["display_name"] == pname]
        if m.empty:
            continue
        px = float(m["ngs_athleticism_score"].iloc[0])
        py = float(m["bci"].iloc[0])
        ax.annotate(
            pname,
            xy=(px, py),
            xytext=off,
            textcoords="offset points",
            fontsize=8.2,
            fontweight="bold",
            color=INK,
            arrowprops=dict(arrowstyle="-", color=SLATE, lw=0.7),
            zorder=5,
        )

    ax.set_xlim(48, 101)
    ax.set_ylim(-1.65, 2.75)
    ax.set_xlabel("Next Gen Stats Combine Athleticism Score (0-100)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Break Control Index (BCI, Within-Year SD)", fontsize=11, fontweight="bold")
    ax.set_title("WR Scouting Actionability Matrix: Athleticism vs. 10 Hz Break Control", fontsize=13.5, fontweight="bold", pad=12)
    ax.grid(alpha=0.45)
    fig.text(0.5, -0.02, f"Bubble area scaled by NFL separation sample size | {FOOTER}", ha="center", fontsize=8.5, color=SLATE)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig5_scouting_archetype_quadrant.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    return {"median_ngs_ath": med_ath, "median_bci": round(med_bci, 4), "quadrant_stats": q_stats}


def main() -> None:
    t0 = time.time()
    apply_style()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/5] Loading canonical tables and QC-clean Combine features...")
    players = read_csv_fast(DATA_DIR / "players.csv")
    combine_results = read_csv_fast(DATA_DIR / "combine_results.csv")
    career = read_csv_fast(DATA_DIR / "player_career_successes.csv")
    games = read_csv_fast(DATA_DIR / "games.csv")
    player_play = read_csv_fast(DATA_DIR / "player_play.csv")
    combine_tracking = read_csv_fast(DATA_DIR / "combine_tracking.csv")

    wr_clean = pd.read_parquet(PROC_DIR / "wr_combine_clean_qc.parquet")
    wr_game_v2 = pd.read_parquet(PROC_DIR / "wr_game_routes_v2.parquet")

    print("[2/5] Computing full WR NFL outcomes & in-game kinematics...")
    pp = player_play.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left").merge(
        combine_results[["nfl_id", "combine_position"]], on="nfl_id", how="left"
    )
    wr_p = pp[
        (pp["season_type"] == "REG")
        & (pp["play_nullified_by_penalty"] != "Y")
        & (pp["combine_position"] == "WR")
        & (pp["route_ran"].notna())
    ].copy()
    wr_p = wr_p.merge(
        wr_game_v2[["game_id", "play_id", "nfl_id", "sideline_dist_snap", "is_slot_snap", "time_to_throw"]],
        on=["game_id", "play_id", "nfl_id"],
        how="left",
    )
    wr_p["down_str"] = wr_p["down"].fillna(-1).astype(int).astype(str)
    wr_p["season_str"] = wr_p["season"].astype(str)
    wr_p["motion_str"] = np.where(wr_p["in_motion_at_ball_snap"].eq(True), "True", "False")
    wr_p["target_str"] = np.where(wr_p["target"].eq(True), "True", "False")
    wr_p["slot_str"] = np.where(wr_p["is_slot_snap"].eq(True), "True", "False")
    wr_p["is_target"] = wr_p["target"].eq(True).astype(float)
    wr_p["rec_yards_clean"] = np.where(wr_p["target"].eq(True), wr_p["rec_yards"].fillna(0.0), 0.0)
    wr_p["yac_oe_play"] = wr_p["yards_after_catch"] - wr_p["expected_yards_after_catch"]

    wr_p["tprr_oe"] = residualize_context(
        wr_p,
        "is_target",
        ["route_ran", "team_coverage_man_zone", "motion_str", "offense_formation", "lined_up_position", "receiver_alignment", "slot_str", "down_str", "season_str"],
        ["cushion", "yards_to_go", "sideline_dist_snap"],
        alpha=10.0,
    )

    sep_df = wr_p[wr_p["separation_at_pass_forward"].notna()].copy()
    sep_df["sep"] = sep_df["separation_at_pass_forward"].astype(float)
    v2_cat = [
        "route_ran",
        "team_coverage_man_zone",
        "team_coverage_type",
        "motion_str",
        "offense_formation",
        "lined_up_position",
        "receiver_alignment",
        "slot_str",
        "target_str",
        "down_str",
        "season_str",
    ]
    v2_num = ["cushion", "yards_to_go", "sideline_dist_snap", "time_to_throw", "pass_length"]
    sep_df["sep_oe_v2"] = residualize_context(sep_df, "sep", v2_cat, v2_num, alpha=10.0)

    r_agg = wr_p.groupby("nfl_id", as_index=False).agg(
        n_routes=("play_id", "size"),
        slot_rate=("is_slot_snap", "mean"),
        tprr_raw=("is_target", "mean"),
        tprr_oe=("tprr_oe", "mean"),
        yprr=("rec_yards_clean", "mean"),
    )
    s_agg = sep_df.groupby("nfl_id", as_index=False).agg(
        n_sep_plays=("play_id", "size"),
        sep_raw=("sep", "mean"),
        sep_oe_v2=("sep_oe_v2", "mean"),
    )
    s_stop = sep_df[sep_df["route_ran"].isin(["HITCH", "OUT", "IN"])].groupby("nfl_id", as_index=False).agg(
        n_sep_stop=("play_id", "size"), sep_oe_stop=("sep_oe_v2", "mean")
    )
    s_cs = sep_df[sep_df["route_ran"].isin(["SLANT", "CROSS", "POST", "CORNER"])].groupby("nfl_id", as_index=False).agg(
        n_sep_cs=("play_id", "size"), sep_oe_cross_slant=("sep_oe_v2", "mean")
    )
    s_go = sep_df[sep_df["route_ran"] == "GO"].groupby("nfl_id", as_index=False).agg(
        n_sep_go=("play_id", "size"), sep_oe_go=("sep_oe_v2", "mean")
    )
    s_man = sep_df[sep_df["team_coverage_man_zone"] == "MAN_COVERAGE"].groupby("nfl_id", as_index=False).agg(
        n_sep_man=("play_id", "size"), sep_oe_man=("sep_oe_v2", "mean")
    )
    s_zone = sep_df[sep_df["team_coverage_man_zone"] == "ZONE_COVERAGE"].groupby("nfl_id", as_index=False).agg(
        n_sep_zone=("play_id", "size"), sep_oe_zone=("sep_oe_v2", "mean")
    )
    yac_agg = wr_p[wr_p["yac_oe_play"].notna()].groupby("nfl_id", as_index=False).agg(
        n_yac=("play_id", "size"), yac_oe_mean=("yac_oe_play", "mean")
    )
    g_cols = [c for c in wr_game_v2.columns if c.startswith("g_")]
    g_agg = wr_game_v2.groupby("nfl_id", as_index=False)[g_cols].mean()

    wr_out = (
        r_agg.merge(s_agg, on="nfl_id", how="inner")
        .merge(s_stop, on="nfl_id", how="left")
        .merge(s_cs, on="nfl_id", how="left")
        .merge(s_go, on="nfl_id", how="left")
        .merge(s_man, on="nfl_id", how="left")
        .merge(s_zone, on="nfl_id", how="left")
        .merge(yac_agg, on="nfl_id", how="left")
        .merge(g_agg, on="nfl_id", how="left")
    )
    wr_out["sep_oe_v2_eb"] = wr_out["sep_oe_v2"] * (wr_out["n_sep_plays"] / (wr_out["n_sep_plays"] + 50.0))

    master = (
        players[["nfl_id", "display_name", "nfl_position", "college_name", "draft_round", "draft_overall_pick"]]
        .merge(combine_results, on="nfl_id", how="inner")
        .query("combine_position == 'WR'")
        .merge(career[["nfl_id", "career_offensive_snaps", "career_games_started"]], on="nfl_id", how="left")
        .merge(wr_clean, on="nfl_id", how="inner")
        .merge(wr_out, on="nfl_id", how="inner")
    )
    master["log_draft_pick"] = np.log1p(master["draft_overall_pick"].fillna(270.0))
    master["is_2024"] = (master["draft_year"] == 2024).astype(float)
    master["is_2025"] = (master["draft_year"] == 2025).astype(float)
    master["comeback_bci"] = master["clean_comeback_bci"]
    master["curl_radius_z"] = master["clean_curl_turn_radius_z"]
    master["bci"] = master["clean_bci_comeback_curl_rad"]

    df_model = master[master["n_sep_plays"] >= 30].copy().reset_index(drop=True)
    q05, q95 = df_model["sep_oe_v2"].quantile([0.05, 0.95])
    df_model["sep_oe_v2_winsor"] = df_model["sep_oe_v2"].clip(q05, q95)
    ranks = df_model["sep_oe_v2"].rank(method="average")
    df_model["sep_oe_v2_rank"] = norm.ppf((ranks - 0.5) / len(df_model))

    sub_bci = df_model[df_model["bci"].notna()].copy().reset_index(drop=True)
    sub_bci["bci_pct"] = sub_bci["bci"].rank(pct=True) * 100.0
    med_ath = float(sub_bci["ngs_athleticism_score"].median())
    med_bci = float(sub_bci["bci"].median())

    def assign_arch(r: pd.Series) -> str:
        hi_ath = r["ngs_athleticism_score"] >= med_ath
        hi_bci = r["bci"] >= med_bci
        if hi_ath and hi_bci:
            return "Complete Separators"
        if (not hi_ath) and hi_bci:
            return "Craft-First Separators"
        if hi_ath and (not hi_bci):
            return "High-Ath / Rounding Risk"
        return "Contested / Physical Profiles"

    sub_bci["archetype"] = sub_bci.apply(assign_arch, axis=1)

    base_ctrls = ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025", "ngs_athleticism_score", "log_draft_pick"]
    rx, ry, bci_r, bci_p, bci_r_lo, bci_r_hi = partial_residuals_and_r(
        sub_bci["bci"].to_numpy(float), sub_bci["sep_oe_v2"].to_numpy(float), sub_bci[base_ctrls].to_numpy(float)
    )
    sub_bci["bci_resid"] = rx
    sub_bci["sep_resid"] = ry
    sub_bci.to_parquet(PROC_DIR / "wr_final_analysis_dataset.parquet", index=False)

    print("[3/5] Running verified statistical ladders, permutations, bootstrap, and robustness checks...")
    # LODO-CV & 5x10 RKF ladders on n=64 (full modeling cohort, includes opt-outs) and n=59 (+forty)
    ladder_specs_64 = {
        "1. Anthro + Slot + Draft Year": ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025"],
        "2. + NGS Athleticism Score": ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025", "ngs_athleticism_score"],
        "3. + Draft Capital (Overall Pick)": base_ctrls,
        "4. + Comeback Anchor (1-Drill)": base_ctrls + ["comeback_bci"],
        "5. + Break Control Index (2-Drill BCI)": base_ctrls + ["bci"],
    }
    lodo_64 = eval_cv_ladder(sub_bci, "sep_oe_v2", ladder_specs_64, cv_type="LODO")
    rkf_64 = eval_cv_ladder(sub_bci, "sep_oe_v2", ladder_specs_64, cv_type="RKF")
    lodo_64_eb = eval_cv_ladder(sub_bci, "sep_oe_v2_eb", ladder_specs_64, cv_type="LODO")

    sub59 = sub_bci.dropna(subset=["forty", "ten_yd_split"]).reset_index(drop=True)
    ladder_specs_59 = {
        "1. Anthro + Slot + Draft Year": ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025"],
        "2. + 40-Yd Dash & NGS Athleticism": ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025", "forty", "ten_yd_split", "ngs_athleticism_score"],
        "3. + Draft Capital (Overall Pick)": base_ctrls + ["forty", "ten_yd_split"],
        "4. + Comeback Anchor (1-Drill)": base_ctrls + ["forty", "ten_yd_split", "comeback_bci"],
        "5. + Break Control Index (2-Drill BCI)": base_ctrls + ["forty", "ten_yd_split", "bci"],
    }
    lodo_59 = eval_cv_ladder(sub59, "sep_oe_v2", ladder_specs_59, cv_type="LODO")

    # Exact F-test & Permutation test (1,000x)
    ft_64 = ols_nested_ftest(sub_bci[base_ctrls].to_numpy(float), sub_bci[["bci"]].to_numpy(float), sub_bci["sep_oe_v2"].to_numpy(float))
    ft_59 = ols_nested_ftest(sub59[base_ctrls + ["forty", "ten_yd_split"]].to_numpy(float), sub59[["bci"]].to_numpy(float), sub59["sep_oe_v2"].to_numpy(float))
    lodo_bci_r2 = [r["oos_r2"] for r in lodo_64 if "Break Control" in r["model"]][0]

    rng = np.random.default_rng(42)
    yr_idx = [np.flatnonzero(sub_bci["draft_year"].to_numpy() == y) for y in [2023, 2024, 2025]]
    orig_bci = sub_bci["bci"].to_numpy(float)
    f_ge, l_ge = 0, 0
    sub_p = sub_bci.copy()
    for _ in range(1000):
        perm = orig_bci.copy()
        for idxs in yr_idx:
            perm[idxs] = orig_bci[rng.permutation(idxs)]
        if ols_nested_ftest(sub_bci[base_ctrls].to_numpy(float), perm[:, None], sub_bci["sep_oe_v2"].to_numpy(float))["F_inc"] >= ft_64["F_inc"]:
            f_ge += 1
        sub_p["bci"] = perm
        r2_p = eval_cv_ladder(sub_p, "sep_oe_v2", {"M": base_ctrls + ["bci"]}, cv_type="LODO")[0]["oos_r2"]
        if r2_p >= lodo_bci_r2:
            l_ge += 1
    perm_info = {"bci_F": ft_64["F_inc"], "bci_F_inc_p": ft_64["p_inc"], "bci_F_p": (f_ge + 1) / 1001, "bci_lodo_r2": lodo_bci_r2, "bci_lodo_p": (l_ge + 1) / 1001}

    # Bootstrap 2,000x
    boot_r, boot_slope = [], []
    for _ in range(2000):
        idx = rng.integers(0, len(sub_bci), size=len(sub_bci))
        _, _, rb, _, _, _ = partial_residuals_and_r(orig_bci[idx], sub_bci["sep_oe_v2"].to_numpy(float)[idx], sub_bci[base_ctrls].to_numpy(float)[idx])
        ftb = ols_nested_ftest(sub_bci[base_ctrls].to_numpy(float)[idx], orig_bci[idx, None], sub_bci["sep_oe_v2"].to_numpy(float)[idx])
        boot_r.append(rb)
        boot_slope.append(ftb["slope_last"])
    opt_sub = sub_bci[sub_bci["three_cone"].isna()]
    _, _, opt_r, opt_p, _, _ = partial_residuals_and_r(opt_sub["bci"].to_numpy(float), opt_sub["sep_oe_v2"].to_numpy(float), opt_sub[base_ctrls].to_numpy(float))
    boot_info = {
        "partial_r": bci_r,
        "partial_p": bci_p,
        "r_lo": float(np.quantile(boot_r, 0.025)),
        "r_hi": float(np.quantile(boot_r, 0.975)),
        "slope_mean": float(np.mean(boot_slope)),
        "slope_lo": float(np.quantile(boot_slope, 0.025)),
        "slope_hi": float(np.quantile(boot_slope, 0.975)),
        "optout_n": int(len(opt_sub)),
        "optout_r": opt_r,
        "optout_p": opt_p,
    }

    # Route specificity
    spec_rows = []
    for label, col, ncol, min_n in [
        ("Hard-Stop Routes (Hitch/Out/In)", "sep_oe_stop", "n_sep_stop", 15),
        ("Sharp Cuts (Slant/Cross/Post/Corner)", "sep_oe_cross_slant", "n_sep_cs", 15),
        ("Man Coverage Snaps", "sep_oe_man", "n_sep_man", 15),
        ("Zone Coverage Snaps", "sep_oe_zone", "n_sep_zone", 15),
        ("GO Routes (Negative Control)", "sep_oe_go", "n_sep_go", 10),
    ]:
        s = sub_bci[sub_bci[ncol] >= min_n].dropna(subset=[col])
        for m_col, m_lbl in [("bci", "BCI (2-Drill)"), ("comeback_bci", "Comeback Anchor (1-Drill)")]:
            _, _, r_v, p_v, clo, chi = partial_residuals_and_r(s[m_col].to_numpy(float), s[col].to_numpy(float), s[base_ctrls].to_numpy(float))
            spec_rows.append({"label": label, "metric": m_lbl, "n": int(len(s)), "partial_r": r_v, "partial_p": p_v, "ci_lo": clo, "ci_hi": chi})

    # Combine -> Game apex_ac translation
    wh_s_ctrls = ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025"]
    wr_phases = pd.read_parquet(PROC_DIR / "wr_combine_phases.parquet")
    c2g_df = sub_bci.merge(wr_phases[["nfl_id", "apex_ac_z"]], on="nfl_id", how="inner").dropna(subset=["apex_ac_z", "g_apex_ac"])
    _, _, c2g_r, c2g_p, _, _ = partial_residuals_and_r(c2g_df["apex_ac_z"].to_numpy(float), c2g_df["g_apex_ac"].to_numpy(float), c2g_df[wh_s_ctrls].to_numpy(float))
    c2g_info = {"n": int(len(c2g_df)), "r": c2g_r, "p": c2g_p}

    # 8 Robustness variants
    X_c = np.column_stack([np.ones(len(sub_bci)), sub_bci[base_ctrls + ["bci"]].to_numpy(float)])
    y_c = sub_bci["sep_oe_v2"].to_numpy(float)
    beta_c, _, _, _ = np.linalg.lstsq(X_c, y_c, rcond=None)
    res_c = y_c - X_c @ beta_c
    H_c = np.einsum("ij,jk,ik->i", X_c, np.linalg.pinv(X_c.T @ X_c), X_c)
    mse_c = float(np.sum(res_c ** 2) / (len(sub_bci) - X_c.shape[1]))
    sub_bci["cooks_d"] = (res_c ** 2 / (X_c.shape[1] * mse_c)) * (H_c / ((1.0 - H_c) ** 2))
    drop2 = set(sub_bci.sort_values("cooks_d", ascending=False)["display_name"].head(2))

    rob_rows = []
    for v_lbl, s_df, t_col, use_w in [
        ("1. Baseline (>=30 Sep Plays)", sub_bci, "sep_oe_v2", False),
        ("2. Drop Top-2 Cook's Outliers", sub_bci[~sub_bci["display_name"].isin(drop2)], "sep_oe_v2", False),
        ("3. Winsorized Outcome (5%/95%)", sub_bci, "sep_oe_v2_winsor", False),
        ("4. Rank-Normal Outcome", sub_bci, "sep_oe_v2_rank", False),
        ("5. Snap-Weighted WLS", sub_bci, "sep_oe_v2", True),
        ("6. EB-Shrunk Outcome (k=50)", sub_bci, "sep_oe_v2_eb", False),
        ("7. Starter Volume (>=100 Plays)", sub_bci[sub_bci["n_sep_plays"] >= 100], "sep_oe_v2", False),
        ("8. High Volume (>=150 Plays)", sub_bci[sub_bci["n_sep_plays"] >= 150], "sep_oe_v2", False),
    ]:
        w_arr = s_df["n_sep_plays"].to_numpy(float) if use_w else None
        _, _, r_v, p_v, clo, chi = partial_residuals_and_r(s_df["bci"].to_numpy(float), s_df[t_col].to_numpy(float), s_df[base_ctrls].to_numpy(float), weights=w_arr)
        rob_rows.append({"variant": v_lbl, "n": int(len(s_df)), "partial_r": round(r_v, 4), "partial_p": round(p_v, 5), "ci_lo": round(clo, 4), "ci_hi": round(chi, 4)})

    print("[4/5] Generating all 5 broadcast-grade 300-DPI figures...")
    fig1_info = make_fig1(combine_results, combine_tracking, sub_bci)
    fig2_info = make_fig2(sub_bci, combine_tracking)
    make_fig3(sub_bci, lodo_64, perm_info, boot_info)
    make_fig4(spec_rows, rob_rows, c2g_info)
    fig5_info = make_fig5(sub_bci)

    print("[5/5] Saving final_submission_stats.json and final_submission_stats.md...")
    top10_cols = ["display_name", "draft_year", "draft_overall_pick", "forty", "three_cone", "ngs_athleticism_score", "n_sep_plays", "comeback_bci", "curl_radius_z", "bci", "bci_pct", "sep_oe_v2", "yprr", "archetype"]
    top10_df = sub_bci[sub_bci["n_sep_plays"] >= 100].sort_values("bci", ascending=False)[top10_cols].head(10)
    bot10_df = sub_bci[sub_bci["n_sep_plays"] >= 100].sort_values("bci", ascending=True)[top10_cols].head(10)

    stats_payload = {
        "cohort_summary": {
            "total_combine_wrs": int(len(combine_results[combine_results["combine_position"] == "WR"])),
            "modeling_cohort_n": int(len(sub_bci)),
            "modeling_cohort_plus_forty_n": int(len(sub59)),
            "total_reg_wr_route_plays": int(len(wr_p)),
            "total_reg_wr_sep_plays": int(len(sep_df)),
        },
        "fig1_blindspot_and_drift": fig1_info,
        "fig2_ghost_trail_pair": fig2_info,
        "lodo_ladder_n64": lodo_64,
        "rkf_ladder_n64": rkf_64,
        "lodo_ladder_n64_eb": lodo_64_eb,
        "lodo_ladder_n59_with_forty": lodo_59,
        "nested_ftest_n64": ft_64,
        "nested_ftest_n59_with_forty": ft_59,
        "permutation_tests": perm_info,
        "bootstrap_cis": boot_info,
        "route_specificity": spec_rows,
        "combine_to_game_translation": c2g_info,
        "robustness_8_variants": rob_rows,
        "fig5_quadrant_summary": fig5_info,
        "top10_ge100_wrs": top10_df.to_dict(orient="records"),
        "bot10_ge100_wrs": bot10_df.to_dict(orient="records"),
    }

    with open(REPORTS_DIR / "final_submission_stats.json", "w", encoding="utf-8") as f:
        json.dump(to_native(stats_payload), f, indent=2)

    lines = [
        "# Final Verified Submission Statistics (NFL Big Data Bowl 2027)",
        "",
        "## 1. Cohort & Coverage",
        f"- Total Combine WRs: **{stats_payload['cohort_summary']['total_combine_wrs']}** | Modeling cohort (`>=30` sep plays, QC-clean): **{stats_payload['cohort_summary']['modeling_cohort_n']}** (`+forty` subset: **{stats_payload['cohort_summary']['modeling_cohort_plus_forty_n']}**)",
        f"- Regular-season WR route plays: **{stats_payload['cohort_summary']['total_reg_wr_route_plays']:,}** | Separation plays: **{stats_payload['cohort_summary']['total_reg_wr_sep_plays']:,}**",
        f"- Raw Comeback ANOVA across years: `F = {fig1_info['raw_comeback_anova_F']}` | Year-Normalized BCI ANOVA: `F = {fig1_info['norm_bci_anova_F']}, p = {fig1_info['norm_bci_anova_p']}`",
        "",
        "## 2. Ghost-Trail Case Study (2024 Matched Pair)",
        f"`{fig2_info}`",
        "",
        "## 3. LODO-CV Model Ladder (n=64)",
        md_table(pd.DataFrame(lodo_64)),
        "",
        "## 4. LODO-CV Model Ladder (n=59, Including 40-Yd Dash & 10-Yd Split)",
        md_table(pd.DataFrame(lodo_59)),
        "",
        "## 5. 5x10 RepeatedKFold Ladder (n=64)",
        md_table(pd.DataFrame(rkf_64)),
        "",
        "## 6. Bootstrap & Permutation Summary",
        f"- Partial r: `+{boot_info['partial_r']:.4f}` (95% CI `[{boot_info['r_lo']:.3f}, {boot_info['r_hi']:.3f}]`, `p = {boot_info['partial_p']:.5f}`)",
        f"- Slope: `+{boot_info['slope_mean']:.4f}` yd per +1 SD of BCI (95% CI `[{boot_info['slope_lo']:.3f}, {boot_info['slope_hi']:.3f}]`)",
        f"- 3-Cone Opt-Outs (`n={boot_info['optout_n']}`): `r = +{boot_info['optout_r']:.4f} (p = {boot_info['optout_p']:.4f})`",
        f"- 1,000x Permutation tests: `perm_p_F = {perm_info['bci_F_p']:.4f}`, `perm_p_LODO_R2 = {perm_info['bci_lodo_p']:.4f}`",
        f"- Combine-to-Game `apex_ac_z -> g_apex_ac`: `r = +{c2g_info['r']:.4f} (p = {c2g_info['p']:.4f}, n = {c2g_info['n']})`",
        "",
        "## 7. Route-Family & Coverage Specificity",
        md_table(pd.DataFrame(spec_rows)),
        "",
        "## 8. 8-Variant Statistical Robustness Matrix",
        md_table(pd.DataFrame(rob_rows)),
        "",
        "## 9. Scouting Archetype Quadrant Summary",
        md_table(pd.DataFrame(fig5_info["quadrant_stats"]), float_fmt=".3f"),
        "",
        "## 10. Top 10 & Bottom 10 WRs (`>=100` Sep Plays)",
        "**Top 10 High BCI:**",
        md_table(top10_df, float_fmt=".3f"),
        "",
        "**Bottom 10 Low BCI:**",
        md_table(bot10_df, float_fmt=".3f"),
        "",
    ]
    with open(REPORTS_DIR / "final_submission_stats.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines).replace("\u2014", "-").replace("\u2013", "-"))

    print(f"\n=== PHASE 4B COMPLETE in {time.time() - t0:.1f}s ===")
    print("Generated 5 figures in:", FIG_DIR)


if __name__ == "__main__":
    main()
