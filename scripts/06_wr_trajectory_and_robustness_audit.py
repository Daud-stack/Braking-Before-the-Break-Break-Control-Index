"""Phase 4A: Physical trajectory verification and statistical robustness audit for WR Hard-Stop Break Mechanics."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter
from scipy.stats import f as f_dist
from scipy.stats import norm, pearsonr, spearmanr
from sklearn.linear_model import Ridge, RidgeCV
from sklearn.metrics import r2_score
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

BASE_DIR = Path(r"c:\Users\daud\Desktop\NFL Big Data Bowl 2027")
DATA_DIR = BASE_DIR / "data" / "nfl-big-data-bowl-2027"
PROC_DIR = BASE_DIR / "data" / "processed"
FIG_DIR = BASE_DIR / "figures"
REPORTS_DIR = BASE_DIR / "reports"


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


def md_table(df: pd.DataFrame, max_rows: int | None = None, float_fmt: str = ".3f") -> str:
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


def compute_traj_kinematics(x: np.ndarray, y: np.ndarray, dir_deg: np.ndarray, dt: float = 0.1) -> dict[str, Any]:
    """Compute Savitzky-Golay kinematics and 4-phase markers for a single Combine route rep."""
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
    bend_power = v * a_c
    dir_unw = np.unwrap(np.deg2rad(dir_deg))

    onset_arr = np.flatnonzero(v >= 0.5)
    onset = int(onset_arr[0]) if len(onset_arr) else 0
    lo = min(n - 2, onset + 10)
    hi = max(lo + 1, n - 5)
    win_slice = np.arange(lo, hi)
    cand = win_slice[v[win_slice] >= 1.5]
    if len(cand) > 0:
        score = a_c[cand] + 0.5 * np.maximum(-a_t[cand], 0.0)
        t_brk = int(cand[int(np.argmax(score))])
    else:
        t_brk = int(win_slice[int(np.argmax(a_c[win_slice]))])

    t_entry = int(onset + np.argmax(v[onset : max(onset + 1, t_brk) + 1]))
    min_end = min(n, t_brk + 9)
    t_min = int(t_entry + np.argmin(v[t_entry:min_end])) if min_end > t_entry else t_brk

    ap_lo, ap_hi = max(0, t_brk - 2), min(n, t_brk + 3)
    w_lo, w_hi = max(0, t_brk - 5), min(n - 1, t_brk + 5)

    return {
        "x": x,
        "y": y,
        "v": v,
        "a_t": a_t,
        "a_c": a_c,
        "bend_power": bend_power,
        "onset": onset,
        "t_entry": t_entry,
        "t_brk": t_brk,
        "t_min": t_min,
        "v_entry": float(v[t_entry]),
        "v_brk": float(v[t_brk]),
        "v_min": float(v[t_min]),
        "ac_brk": float(np.max(a_c[ap_lo:ap_hi])),
        "bp_brk": float(np.max(bend_power[ap_lo:ap_hi])),
        "R_brk": float(min(20.0, (v[t_brk] ** 2) / max(a_c[t_brk], 0.5))),
        "turn_angle_deg": float(np.rad2deg(abs(dir_unw[w_hi] - dir_unw[w_lo]))),
    }


def partial_pearson(
    x: np.ndarray,
    y: np.ndarray,
    controls: np.ndarray,
    weights: np.ndarray | None = None,
) -> tuple[float, float]:
    """Compute partial Pearson r (optionally WLS-weighted) and two-sided p-value."""
    n = len(x)
    if n < controls.shape[1] + 5:
        return np.nan, np.nan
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
    if np.std(rx) < 1e-12 or np.std(ry) < 1e-12:
        return np.nan, np.nan
    r, p = pearsonr(rx, ry)
    return float(r), float(p)


def ols_nested_ftest(
    X_base: np.ndarray,
    X_add: np.ndarray,
    y: np.ndarray,
    weights: np.ndarray | None = None,
) -> dict[str, float]:
    """Exact OLS/WLS nested F-test comparing X_base vs [X_base, X_add]."""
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


def lodo_cv_r2(
    df: pd.DataFrame,
    base_cols: list[str],
    track_cols: list[str],
    target_col: str,
    sample_weights: np.ndarray | None = None,
) -> tuple[float, float, float]:
    """Compute LODO-CV R2 for base_cols vs base_cols + track_cols."""
    y = df[target_col].to_numpy(dtype=np.float64)
    groups = df["draft_year"].to_numpy()
    splits = list(LeaveOneGroupOut().split(df, y, groups))
    alphas = np.logspace(0, 4, 25)

    r2s = []
    for cols in [base_cols, base_cols + track_cols]:
        X = df[cols].to_numpy(dtype=np.float64)
        yt_all, yp_all = [], []
        for tr, te in splits:
            pipe = Pipeline([("scaler", StandardScaler()), ("ridge", RidgeCV(alphas=alphas))])
            if sample_weights is not None:
                pipe.fit(X[tr], y[tr], ridge__sample_weight=sample_weights[tr])
            else:
                pipe.fit(X[tr], y[tr])
            preds = pipe.predict(X[te])
            yt_all.extend(y[te].tolist())
            yp_all.extend(preds.tolist())
        r2s.append(float(r2_score(yt_all, yp_all)))
    return r2s[0], r2s[1], r2s[1] - r2s[0]


def main() -> None:
    t0 = time.time()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/5] Loading tables and building route-specific WR outcomes...")
    players = read_csv_fast(DATA_DIR / "players.csv")
    combine_results = read_csv_fast(DATA_DIR / "combine_results.csv")
    games = read_csv_fast(DATA_DIR / "games.csv")
    player_play = read_csv_fast(DATA_DIR / "player_play.csv")
    combine_tracking = read_csv_fast(DATA_DIR / "combine_tracking.csv")

    wr_comb = pd.read_parquet(PROC_DIR / "wr_combine_phases.parquet")
    wr_game_v2 = pd.read_parquet(PROC_DIR / "wr_game_routes_v2.parquet")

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
    )
    s_agg = sep_df.groupby("nfl_id", as_index=False).agg(
        n_sep_plays=("play_id", "size"),
        sep_raw=("sep", "mean"),
        sep_oe_v2=("sep_oe_v2", "mean"),
    )
    s_stop = (
        sep_df[sep_df["route_ran"].isin(["HITCH", "OUT", "IN"])]
        .groupby("nfl_id", as_index=False)
        .agg(n_sep_stop=("play_id", "size"), sep_oe_stop=("sep_oe_v2", "mean"))
    )
    s_cs = (
        sep_df[sep_df["route_ran"].isin(["SLANT", "CROSS", "POST", "CORNER"])]
        .groupby("nfl_id", as_index=False)
        .agg(n_sep_cs=("play_id", "size"), sep_oe_cross_slant=("sep_oe_v2", "mean"))
    )
    s_go = (
        sep_df[sep_df["route_ran"] == "GO"]
        .groupby("nfl_id", as_index=False)
        .agg(n_sep_go=("play_id", "size"), sep_oe_go=("sep_oe_v2", "mean"))
    )
    s_man = (
        sep_df[sep_df["team_coverage_man_zone"] == "MAN_COVERAGE"]
        .groupby("nfl_id", as_index=False)
        .agg(n_sep_man=("play_id", "size"), sep_oe_man=("sep_oe_v2", "mean"))
    )
    s_zone = (
        sep_df[sep_df["team_coverage_man_zone"] == "ZONE_COVERAGE"]
        .groupby("nfl_id", as_index=False)
        .agg(n_sep_zone=("play_id", "size"), sep_oe_zone=("sep_oe_v2", "mean"))
    )

    wr_out = (
        r_agg.merge(s_agg, on="nfl_id", how="inner")
        .merge(s_stop, on="nfl_id", how="left")
        .merge(s_cs, on="nfl_id", how="left")
        .merge(s_go, on="nfl_id", how="left")
        .merge(s_man, on="nfl_id", how="left")
        .merge(s_zone, on="nfl_id", how="left")
    )
    wr_out["sep_oe_v2_eb"] = wr_out["sep_oe_v2"] * (wr_out["n_sep_plays"] / (wr_out["n_sep_plays"] + 50.0))

    master = (
        players[["nfl_id", "display_name", "draft_overall_pick"]]
        .merge(combine_results, on="nfl_id", how="inner")
        .query("combine_position == 'WR'")
        .merge(wr_comb, on="nfl_id", how="inner")
        .merge(wr_out, on="nfl_id", how="inner")
    )
    master["log_draft_pick"] = np.log1p(master["draft_overall_pick"].fillna(270.0))
    master["is_2024"] = (master["draft_year"] == 2024).astype(float)
    master["is_2025"] = (master["draft_year"] == 2025).astype(float)
    master["bci_equal"] = (-master["comeback_apex_bend_power_z"] + master["curl_apex_turn_radius_z"]) / 2.0

    df30 = master[master["n_sep_plays"] >= 30].copy()
    q05, q95 = df30["sep_oe_v2"].quantile([0.05, 0.95])
    df30["sep_oe_v2_winsor"] = df30["sep_oe_v2"].clip(q05, q95)
    ranks = df30["sep_oe_v2"].rank(method="average")
    df30["sep_oe_v2_rank"] = norm.ppf((ranks - 0.5) / len(df30))

    print("[2/5] Plotting & inspecting real 2023 Comeback & Curl 10 Hz trajectories...")
    cand23 = df30[
        (df30["draft_year"] == 2023)
        & (df30["n_routes"] >= 100)
        & df30["bci_equal"].notna()
    ].sort_values("bci_equal", ascending=False)
    top3 = cand23.head(3)
    bot3 = cand23.tail(3).sort_values("bci_equal", ascending=True)
    sel_players = pd.concat([top3, bot3], ignore_index=True)

    ct_sub = combine_tracking[
        (combine_tracking["entity_type"] == "PLAYER")
        & (combine_tracking["nfl_id"].isin(sel_players["nfl_id"]))
        & (combine_tracking["drill_name"].isin(["COMEBACK_ROUTE_RIGHT", "CURL_ROUTE_RIGHT"]))
    ].copy()
    ct_sub["ts"] = pd.to_datetime(ct_sub["time"], errors="coerce")
    ct_sub = ct_sub.sort_values(["drill_name", "nfl_id", "attempt", "ts"])

    trace_diag_rows = []
    fig, axes = plt.subplots(2, 2, figsize=(14, 10), dpi=150)

    for row_idx, dname in enumerate(["COMEBACK_ROUTE_RIGHT", "CURL_ROUTE_RIGHT"]):
        ax_xy = axes[row_idx, 0]
        ax_vt = axes[row_idx, 1]
        ax_ac = ax_vt.twinx()

        for grp_idx, (grp_df, color, grp_label) in enumerate([(top3, "#1f77b4", "High BCI"), (bot3, "#d62728", "Low BCI")]):
            for p_idx, p_row in grp_df.iterrows():
                nid = int(p_row["nfl_id"])
                name = str(p_row["display_name"])
                sep_val = float(p_row["sep_oe_v2"])
                bci_val = float(p_row["bci_equal"])
                rep = ct_sub[(ct_sub["nfl_id"] == nid) & (ct_sub["drill_name"] == dname)]
                if rep.empty:
                    continue
                first_ev = rep["event_id"].iloc[0]
                rep = rep[rep["event_id"] == first_ev]
                kin = compute_traj_kinematics(
                    rep["x"].to_numpy(dtype=np.float64),
                    rep["y"].to_numpy(dtype=np.float64),
                    rep["dir"].to_numpy(dtype=np.float64),
                )
                on = kin["onset"]
                dx = kin["x"][on:] - kin["x"][on]
                dy = kin["y"][on:] - kin["y"][on]
                te_rel = kin["t_entry"] - on
                tb_rel = kin["t_brk"] - on
                tm_rel = kin["t_min"] - on
                t_aligned = (np.arange(on, len(kin["x"])) - kin["t_brk"]) * 0.1

                ls = ["-", "--", ":"][list(grp_df.index).index(p_idx) % 3]
                lbl = f"{name} (BCI {bci_val:+.2f}, sep {sep_val:+.2f})"
                ax_xy.plot(dx, dy, color=color, linestyle=ls, linewidth=2.0, alpha=0.88, label=lbl)
                ax_xy.scatter(dx[te_rel], dy[te_rel], color=color, marker="o", s=40, zorder=5)
                ax_xy.scatter(dx[tb_rel], dy[tb_rel], color=color, marker="*", s=130, edgecolor="black", linewidth=0.6, zorder=6)
                ax_xy.scatter(dx[tm_rel], dy[tm_rel], color=color, marker="s", s=40, zorder=5)

                ax_vt.plot(t_aligned, kin["v"][on:], color=color, linestyle=ls, linewidth=1.8, alpha=0.85)
                ax_ac.plot(t_aligned, kin["a_c"][on:], color=color, linestyle=ls, linewidth=1.1, alpha=0.35)

                trace_diag_rows.append(
                    {
                        "drill_name": dname,
                        "group": grp_label,
                        "display_name": name,
                        "bci_equal": bci_val,
                        "sep_oe_v2": sep_val,
                        "n_frames": len(kin["x"]),
                        "onset": on,
                        "t_entry": kin["t_entry"],
                        "t_brk": kin["t_brk"],
                        "t_min": kin["t_min"],
                        "v_entry": kin["v_entry"],
                        "v_brk": kin["v_brk"],
                        "v_min": kin["v_min"],
                        "ac_brk": kin["ac_brk"],
                        "bp_brk": kin["bp_brk"],
                        "R_brk": kin["R_brk"],
                        "turn_angle_deg": kin["turn_angle_deg"],
                    }
                )

        ax_xy.set_title(f"{dname}: Spatial Paths (Circle=Entry, Star=Apex, Square=MinV)")
        ax_xy.set_xlabel("Delta X from Onset (yards)")
        ax_xy.set_ylabel("Delta Y from Onset (yards)")
        ax_xy.legend(fontsize=7.5, loc="best")
        ax_xy.grid(alpha=0.25)

        ax_vt.axvline(0.0, color="black", linestyle=":", linewidth=1.2)
        ax_vt.set_title(f"{dname}: Speed v(t) [thick] & Centripetal Accel a_c(t) [faint]")
        ax_vt.set_xlabel("Time Relative to Break Apex (s)")
        ax_vt.set_ylabel("Speed (yd/s)")
        ax_ac.set_ylabel("Centripetal Accel a_c (yd/s^2)")
        ax_vt.set_xlim(-2.0, 2.0)
        ax_vt.grid(alpha=0.25)

    fig.suptitle("2023 WR Diagnostic Trajectories: Top-3 vs. Bottom-3 Break Control Index (BCI)", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig_path = FIG_DIR / "diag_comeback_curl_trajectories.png"
    fig.savefig(fig_path, dpi=150)
    plt.close(fig)

    print("[3/5] Running Cook's distance & 6 robustness checks...")
    base_ctrls = ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025", "ngs_athleticism_score", "log_draft_pick"]
    trio_cols = ["comeback_apex_bend_power_z", "curl_apex_turn_radius_z"]
    bci_col = ["bci_equal"]

    df_complete = df30.dropna(subset=["sep_oe_v2", "bci_equal"] + base_ctrls + trio_cols).reset_index(drop=True)
    n_c = len(df_complete)
    X_full = np.column_stack([np.ones(n_c), df_complete[base_ctrls + bci_col].to_numpy(dtype=np.float64)])
    y_full = df_complete["sep_oe_v2"].to_numpy(dtype=np.float64)
    beta, _, _, _ = np.linalg.lstsq(X_full, y_full, rcond=None)
    resid = y_full - X_full @ beta
    H_diag = np.einsum("ij,jk,ik->i", X_full, np.linalg.pinv(X_full.T @ X_full), X_full)
    p_k = X_full.shape[1]
    mse = float(np.sum(resid ** 2) / (n_c - p_k))
    cooks_d = (resid ** 2 / (p_k * mse)) * (H_diag / ((1.0 - H_diag) ** 2))
    df_complete["cooks_d"] = cooks_d
    top5_cooks = (
        df_complete.sort_values("cooks_d", ascending=False)[
            ["display_name", "draft_year", "n_sep_plays", "bci_equal", "sep_oe_v2", "cooks_d"]
        ]
        .head(5)
        .to_dict(orient="records")
    )

    def eval_variant(label: str, sub_df: pd.DataFrame, target: str, use_weights: bool = False) -> dict[str, Any]:
        sub = sub_df.dropna(subset=[target] + base_ctrls + trio_cols + bci_col).reset_index(drop=True)
        w = sub["n_sep_plays"].to_numpy(dtype=np.float64) if use_weights else None
        r_bci, p_bci = partial_pearson(
            sub["bci_equal"].to_numpy(dtype=np.float64),
            sub[target].to_numpy(dtype=np.float64),
            sub[base_ctrls].to_numpy(dtype=np.float64),
            weights=w,
        )
        ft_bci = ols_nested_ftest(sub[base_ctrls].to_numpy(dtype=np.float64), sub[bci_col].to_numpy(dtype=np.float64), sub[target].to_numpy(dtype=np.float64), weights=w)
        ft_2f = ols_nested_ftest(sub[base_ctrls].to_numpy(dtype=np.float64), sub[trio_cols].to_numpy(dtype=np.float64), sub[target].to_numpy(dtype=np.float64), weights=w)
        r2_b0, r2_b1, dr2_b = lodo_cv_r2(sub, base_ctrls, bci_col, target, sample_weights=w)
        r2_20, r2_21, dr2_2 = lodo_cv_r2(sub, base_ctrls, trio_cols, target, sample_weights=w)
        return {
            "variant": label,
            "n": int(len(sub)),
            "bci_partial_r": round(r_bci, 4),
            "bci_partial_p": round(p_bci, 5),
            "bci_slope_per_sd": round(ft_bci["slope_last"], 4),
            "bci_delta_r2_ols": round(ft_bci["delta_r2"], 4),
            "bci_F_inc": round(ft_bci["F_inc"], 3),
            "bci_p_inc": round(ft_bci["p_inc"], 5),
            "bci_lodo_r2_base": round(r2_b0, 4),
            "bci_lodo_r2_full": round(r2_b1, 4),
            "bci_lodo_delta_r2": round(dr2_b, 4),
            "twofeat_F_inc": round(ft_2f["F_inc"], 3),
            "twofeat_p_inc": round(ft_2f["p_inc"], 5),
            "twofeat_lodo_r2_full": round(r2_21, 4),
            "twofeat_lodo_delta_r2": round(dr2_2, 4),
        }

    drop2_names = set(df_complete.sort_values("cooks_d", ascending=False)["display_name"].head(2))
    rob_rows = [
        eval_variant("1. Baseline (>=30 sep plays)", df_complete, "sep_oe_v2"),
        eval_variant("2. Drop Top-2 Cook's Outliers", df_complete[~df_complete["display_name"].isin(drop2_names)], "sep_oe_v2"),
        eval_variant("3. Winsorized sep_oe_v2 (5%/95%)", df_complete, "sep_oe_v2_winsor"),
        eval_variant("4. Rank-Normal sep_oe_v2", df_complete, "sep_oe_v2_rank"),
        eval_variant("5. Snap-Weighted WLS (>=30)", df_complete, "sep_oe_v2", use_weights=True),
        eval_variant("6. EB-Shrunk sep_oe_v2_eb (k=50)", df_complete, "sep_oe_v2_eb"),
        eval_variant("7a. Threshold >=50 sep plays", df_complete[df_complete["n_sep_plays"] >= 50], "sep_oe_v2"),
        eval_variant("7b. Threshold >=100 sep plays", df_complete[df_complete["n_sep_plays"] >= 100], "sep_oe_v2"),
        eval_variant("7c. Threshold >=150 sep plays", df_complete[df_complete["n_sep_plays"] >= 150], "sep_oe_v2"),
        eval_variant("7d. Threshold >=200 sep plays", df_complete[df_complete["n_sep_plays"] >= 200], "sep_oe_v2"),
    ]

    print("[4/5] Running route-family specificity, 1,000x permutation, and 2,000x bootstrap...")
    spec_rows = []
    for target, min_col, min_n in [
        ("sep_oe_stop", "n_sep_stop", 15),
        ("sep_oe_cross_slant", "n_sep_cs", 15),
        ("sep_oe_go", "n_sep_go", 10),
        ("sep_oe_man", "n_sep_man", 15),
        ("sep_oe_zone", "n_sep_zone", 15),
    ]:
        sub = df_complete[df_complete[min_col] >= min_n].dropna(subset=[target]).reset_index(drop=True)
        for feat in ["bci_equal", "comeback_apex_bend_power_z", "curl_apex_turn_radius_z"]:
            r_val, p_val = partial_pearson(
                sub[feat].to_numpy(dtype=np.float64),
                sub[target].to_numpy(dtype=np.float64),
                sub[base_ctrls].to_numpy(dtype=np.float64),
            )
            spec_rows.append(
                {
                    "route_or_cov_family": target,
                    "n": int(len(sub)),
                    "feature": feat,
                    "partial_r": round(r_val, 4),
                    "partial_p": round(p_val, 5),
                }
            )

    # 1,000x Permutation Test (permuting within draft_year)
    rng = np.random.default_rng(42)
    perm_rows = []
    yr_indices = [np.flatnonzero(df_complete["draft_year"].to_numpy() == yr) for yr in [2023, 2024, 2025]]

    for target in ["sep_oe_v2", "sep_oe_v2_eb"]:
        y_arr = df_complete[target].to_numpy(dtype=np.float64)
        X_base_arr = df_complete[base_ctrls].to_numpy(dtype=np.float64)
        obs_bci_ft = ols_nested_ftest(X_base_arr, df_complete[bci_col].to_numpy(dtype=np.float64), y_arr)
        _, obs_bci_lodo, _ = lodo_cv_r2(df_complete, base_ctrls, bci_col, target)
        obs_2f_ft = ols_nested_ftest(X_base_arr, df_complete[trio_cols].to_numpy(dtype=np.float64), y_arr)
        _, obs_2f_lodo, _ = lodo_cv_r2(df_complete, base_ctrls, trio_cols, target)

        bci_f_ge, bci_l_ge, two_f_ge, two_l_ge = 0, 0, 0, 0
        bci_orig = df_complete["bci_equal"].to_numpy(dtype=np.float64)
        two_orig = df_complete[trio_cols].to_numpy(dtype=np.float64)
        df_perm = df_complete.copy()

        for _ in range(1000):
            b_p = bci_orig.copy()
            t_p = two_orig.copy()
            for idxs in yr_indices:
                perm_idx = rng.permutation(idxs)
                b_p[idxs] = bci_orig[perm_idx]
                t_p[idxs] = two_orig[perm_idx]
            ft1 = ols_nested_ftest(X_base_arr, b_p[:, None], y_arr)
            ft2 = ols_nested_ftest(X_base_arr, t_p, y_arr)
            df_perm["bci_equal"] = b_p
            df_perm[trio_cols[0]] = t_p[:, 0]
            df_perm[trio_cols[1]] = t_p[:, 1]
            _, l1, _ = lodo_cv_r2(df_perm, base_ctrls, bci_col, target)
            _, l2, _ = lodo_cv_r2(df_perm, base_ctrls, trio_cols, target)
            if ft1["F_inc"] >= obs_bci_ft["F_inc"]:
                bci_f_ge += 1
            if l1 >= obs_bci_lodo:
                bci_l_ge += 1
            if ft2["F_inc"] >= obs_2f_ft["F_inc"]:
                two_f_ge += 1
            if l2 >= obs_2f_lodo:
                two_l_ge += 1

        perm_rows.append(
            {
                "target": target,
                "spec": "bci_equal (1-feat zero-tuning)",
                "obs_F_inc": round(obs_bci_ft["F_inc"], 3),
                "perm_p_F_inc": round((bci_f_ge + 1) / 1001, 4),
                "obs_lodo_r2": round(obs_bci_lodo, 4),
                "perm_p_lodo_r2": round((bci_l_ge + 1) / 1001, 4),
            }
        )
        perm_rows.append(
            {
                "target": target,
                "spec": "comeback_bend_z + curl_radius_z",
                "obs_F_inc": round(obs_2f_ft["F_inc"], 3),
                "perm_p_F_inc": round((two_f_ge + 1) / 1001, 4),
                "obs_lodo_r2": round(obs_2f_lodo, 4),
                "perm_p_lodo_r2": round((two_l_ge + 1) / 1001, 4),
            }
        )

    # 2,000x Bootstrap 95% CIs on bci_equal
    boot_rows = []
    for target in ["sep_oe_v2", "sep_oe_v2_eb"]:
        boot_r, boot_dr2, boot_slope = [], [], []
        y_arr = df_complete[target].to_numpy(dtype=np.float64)
        X_base_arr = df_complete[base_ctrls].to_numpy(dtype=np.float64)
        bci_arr = df_complete["bci_equal"].to_numpy(dtype=np.float64)
        for _ in range(2000):
            idx = rng.integers(0, n_c, size=n_c)
            rb, _ = partial_pearson(bci_arr[idx], y_arr[idx], X_base_arr[idx])
            ftb = ols_nested_ftest(X_base_arr[idx], bci_arr[idx, None], y_arr[idx])
            if not np.isnan(rb):
                boot_r.append(rb)
            boot_dr2.append(ftb["delta_r2"])
            boot_slope.append(ftb["slope_last"])
        boot_rows.append(
            {
                "target": target,
                "partial_r_mean": round(float(np.mean(boot_r)), 4),
                "partial_r_ci95": f"[{np.quantile(boot_r, 0.025):.3f}, {np.quantile(boot_r, 0.975):.3f}]",
                "delta_r2_ci95": f"[{np.quantile(boot_dr2, 0.025):.3f}, {np.quantile(boot_dr2, 0.975):.3f}]",
                "slope_yd_per_sd_mean": round(float(np.mean(boot_slope)), 4),
                "slope_ci95": f"[{np.quantile(boot_slope, 0.025):.3f}, {np.quantile(boot_slope, 0.975):.3f}]",
            }
        )

    print("[5/5] Building player leaderboard & matched stopwatch case studies...")
    df100 = df_complete[df_complete["n_sep_plays"] >= 100].copy().sort_values("bci_equal", ascending=False)
    lb_cols = [
        "display_name",
        "draft_year",
        "draft_overall_pick",
        "forty",
        "three_cone",
        "ngs_athleticism_score",
        "n_sep_plays",
        "comeback_apex_bend_power_z",
        "curl_apex_turn_radius_z",
        "bci_equal",
        "sep_oe_v2",
        "sep_oe_stop",
    ]
    top12_bci = df100[lb_cols].head(12).to_dict(orient="records")
    bot12_bci = df100[lb_cols].tail(12).sort_values("bci_equal", ascending=True).to_dict(orient="records")

    # Find matched pairs with similar forty & ngs_athleticism_score, divergent bci_equal & sep_oe_v2
    hi_q = df100[(df100["bci_equal"] >= df100["bci_equal"].quantile(0.65)) & (df100["sep_oe_v2"] > 0.05) & df100["forty"].notna()]
    lo_q = df100[(df100["bci_equal"] <= df100["bci_equal"].quantile(0.35)) & (df100["sep_oe_v2"] < -0.05) & df100["forty"].notna()]
    pair_rows = []
    for _, ha in hi_q.iterrows():
        for _, lb in lo_q.iterrows():
            df40 = abs(float(ha["forty"]) - float(lb["forty"]))
            dath = abs(float(ha["ngs_athleticism_score"]) - float(lb["ngs_athleticism_score"]))
            if df40 <= 0.03 and dath <= 8.0:
                pair_rows.append(
                    {
                        "high_bci_player": ha["display_name"],
                        "high_yr": int(ha["draft_year"]),
                        "high_forty": float(ha["forty"]),
                        "high_ath": int(ha["ngs_athleticism_score"]),
                        "high_bci": round(float(ha["bci_equal"]), 3),
                        "high_sep_oe": round(float(ha["sep_oe_v2"]), 3),
                        "low_bci_player": lb["display_name"],
                        "low_yr": int(lb["draft_year"]),
                        "low_forty": float(lb["forty"]),
                        "low_ath": int(lb["ngs_athleticism_score"]),
                        "low_bci": round(float(lb["bci_equal"]), 3),
                        "low_sep_oe": round(float(lb["sep_oe_v2"]), 3),
                        "sep_gap": round(float(ha["sep_oe_v2"] - lb["sep_oe_v2"]), 3),
                        "bci_gap": round(float(ha["bci_equal"] - lb["bci_equal"]), 3),
                    }
                )
    pair_df = pd.DataFrame(pair_rows).sort_values("sep_gap", ascending=False).head(8) if pair_rows else pd.DataFrame()

    payload = {
        "trace_diagnostics": trace_diag_rows,
        "top5_cooks_d": top5_cooks,
        "robustness_variants": rob_rows,
        "route_specificity": spec_rows,
        "permutation_tests": perm_rows,
        "bootstrap_cis": boot_rows,
        "top12_bci_ge100": top12_bci,
        "bot12_bci_ge100": bot12_bci,
        "matched_stopwatch_pairs": pair_df.to_dict(orient="records") if not pair_df.empty else [],
    }

    with open(REPORTS_DIR / "phase4a_wr_robustness_audit.json", "w", encoding="utf-8") as f:
        json.dump(to_native(payload), f, indent=2)

    lines = [
        "# Phase 4A: WR Hard-Stop Break Mechanics Verification & Robustness Audit",
        "",
        "## 1. Diagnostic 2023 Trajectory Trace Check (Top-3 vs. Bottom-3 BCI)",
        md_table(pd.DataFrame(trace_diag_rows), float_fmt=".3f"),
        "",
        "## 2. Outlier & Cook's Distance Audit (Top 5 Most Influential Players)",
        md_table(pd.DataFrame(top5_cooks), float_fmt=".4f"),
        "",
        "## 3. Robustness Matrix Across 10 Stress Variants",
        md_table(pd.DataFrame(rob_rows), float_fmt=".4f"),
        "",
        "## 4. Route-Family & Coverage Specificity Test (Causal Mechanism Check)",
        md_table(pd.DataFrame(spec_rows), float_fmt=".4f"),
        "",
        "## 5. 1,000-Iteration Within-Year Permutation Tests",
        md_table(pd.DataFrame(perm_rows), float_fmt=".4f"),
        "",
        "## 6. 2,000-Iteration Bootstrap 95% Confidence Intervals (`bci_equal`)",
        md_table(pd.DataFrame(boot_rows), float_fmt=".4f"),
        "",
        "## 7. Real-Player Leaderboard (`>=100` Sep Plays, Ranked by Zero-Tuning `bci_equal`)",
        "**Top 12 High Break-Control WRs:**",
        md_table(pd.DataFrame(top12_bci), float_fmt=".3f"),
        "",
        "**Bottom 12 Low Break-Control WRs:**",
        md_table(pd.DataFrame(bot12_bci), float_fmt=".3f"),
        "",
        "## 8. Identical-Stopwatch / Divergent-Mechanics Matched Pairs",
        md_table(pair_df, float_fmt=".3f"),
        "",
    ]
    md_text = "\n".join(lines).replace("\u2014", "-").replace("\u2013", "-")
    with open(REPORTS_DIR / "phase4a_wr_robustness_audit.md", "w", encoding="utf-8") as f:
        f.write(md_text)

    print(f"\n=== PHASE 4A COMPLETE in {time.time() - t0:.1f}s ===")
    print("ROBUSTNESS VARIANTS:")
    print(pd.DataFrame(rob_rows)[["variant", "n", "bci_partial_r", "bci_partial_p", "bci_lodo_r2_base", "bci_lodo_r2_full", "bci_lodo_delta_r2", "twofeat_lodo_delta_r2"]].to_string(index=False))
    print("\nPERMUTATION TESTS:")
    print(pd.DataFrame(perm_rows).to_string(index=False))
    print("\nBOOTSTRAP CIs:")
    print(pd.DataFrame(boot_rows).to_string(index=False))


if __name__ == "__main__":
    main()
