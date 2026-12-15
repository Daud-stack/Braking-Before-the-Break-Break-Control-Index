"""Phase 3: Forensic WR route-break mechanism diagnostic and calibration audit."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.signal import savgol_filter
from scipy.stats import f_oneway, pearsonr, spearmanr
from sklearn.linear_model import Ridge, RidgeCV
from sklearn.metrics import r2_score, root_mean_squared_error
from sklearn.model_selection import LeaveOneGroupOut, RepeatedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

BASE_DIR = Path(r"c:\Users\daud\Desktop\NFL Big Data Bowl 2027")
DATA_DIR = BASE_DIR / "data" / "nfl-big-data-bowl-2027"
PROC_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"

DRILL_NAME_MAP = {
    "OVER_THE_SHOULDER_ADJUST": "OVER_SHOULDER_ADJUST",
    "SPEED_OUT_LEFT": "SPEED_OUT_ROUTE_LEFT",
}

WR_BREAK_DRILLS = [
    "COMEBACK_ROUTE_RIGHT",
    "CURL_ROUTE_RIGHT",
    "DAGGER_ROUTE_LEFT",
    "SLANT_ROUTE_LEFT",
    "SPEED_OUT_ROUTE_LEFT",
    "POST_CORNER_ROUTE_RIGHT",
    "POST_CORNER_ROUTE_LEFT",
    "SLOT_STRIKE_ROUTE_LEFT",
    "SLOT_SAIL_ROUTE_RIGHT",
]

TOP5_INDIV_DRILLS = [
    "DAGGER_ROUTE_LEFT",
    "SLANT_ROUTE_LEFT",
    "SPEED_OUT_ROUTE_LEFT",
    "CURL_ROUTE_RIGHT",
    "COMEBACK_ROUTE_RIGHT",
]

WR_NFL_BREAK_ROUTES = {"IN", "OUT", "HITCH", "SLANT", "POST", "CORNER", "CROSS"}

PHASE_FEATURES = [
    "release_1s_dist",
    "stem_entry_speed",
    "stem_peak_accel",
    "decel_duration",
    "decel_distance",
    "peak_decel",
    "mean_decel",
    "min_break_speed",
    "speed_drop_pct",
    "apex_ac",
    "apex_bend_power",
    "apex_turn_radius",
    "apex_kappa",
    "turn_angle_deg",
    "cut_crispness_ratio",
    "apex_jerk",
    "exit_1s_dist",
    "exit_peak_accel",
    "exit_speed_1s",
    "exit_recovery_ratio",
]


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


def compute_kinematics_arrays(
    x: np.ndarray,
    y: np.ndarray,
    dir_deg: np.ndarray,
    o_deg: np.ndarray | None = None,
    dt: float = 0.1,
    max_window: int = 7,
) -> dict[str, np.ndarray]:
    """Compute Savitzky-Golay smoothed 10 Hz kinematics for a trajectory."""
    n = len(x)
    if n >= 5:
        win = min(max_window, n if n % 2 == 1 else n - 1)
        win = max(win, 5)
        vx = savgol_filter(x, window_length=win, polyorder=2, deriv=1, delta=dt, mode="interp")
        vy = savgol_filter(y, window_length=win, polyorder=2, deriv=1, delta=dt, mode="interp")
        ax = savgol_filter(x, window_length=win, polyorder=2, deriv=2, delta=dt, mode="interp")
        ay = savgol_filter(y, window_length=win, polyorder=2, deriv=2, delta=dt, mode="interp")
    elif n >= 3:
        vx = np.gradient(x, dt)
        vy = np.gradient(y, dt)
        ax = np.gradient(vx, dt)
        ay = np.gradient(vy, dt)
    else:
        vx = np.zeros(n)
        vy = np.zeros(n)
        ax = np.zeros(n)
        ay = np.zeros(n)

    v = np.hypot(vx, vy)
    amag = np.hypot(ax, ay)
    denom_v = np.maximum(v, 0.25)
    a_t = (vx * ax + vy * ay) / denom_v
    a_c = np.abs(vx * ay - vy * ax) / denom_v
    bend_power = v * a_c
    kappa = np.where(v >= 1.5, np.abs(vx * ay - vy * ax) / (np.maximum(v, 0.5) ** 3), 0.0)

    if n >= 3:
        jx = np.gradient(ax, dt)
        jy = np.gradient(ay, dt)
        j = np.hypot(jx, jy)
        dir_unw = np.unwrap(np.deg2rad(dir_deg))
    else:
        j = np.zeros(n)
        dir_unw = np.deg2rad(dir_deg)

    step_dis = np.zeros(n)
    if n >= 2:
        step_dis[1:] = np.hypot(np.diff(x), np.diff(y))

    return {
        "vx": vx,
        "vy": vy,
        "v": v,
        "ax": ax,
        "ay": ay,
        "amag": amag,
        "a_t": a_t,
        "a_c": a_c,
        "bend_power": bend_power,
        "kappa": kappa,
        "j": j,
        "dir_unw": dir_unw,
        "step_dis": step_dis,
    }


def extract_4phase_from_traj(
    x: np.ndarray,
    y: np.ndarray,
    kin: dict[str, np.ndarray],
    onset: int,
) -> dict[str, float]:
    """Segment a trajectory into 4 break phases from onset."""
    n = len(x)
    v = kin["v"]
    a_t = kin["a_t"]
    a_c = kin["a_c"]
    bp = kin["bend_power"]
    kappa = kin["kappa"]
    j = kin["j"]
    dir_unw = kin["dir_unw"]
    step_dis = kin["step_dis"]

    lo = min(n - 2, onset + 10)
    hi = max(lo + 1, n - 5)
    if hi <= lo + 1:
        lo = min(n - 2, onset + 4)
        hi = max(lo + 1, n - 2)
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

    # Phase 1: Release & Stem
    release_1s_dist = float(np.sum(step_dis[onset : min(n, onset + 11)]))
    stem_entry_speed = float(v[t_entry])
    stem_peak_accel = float(np.max(a_t[onset : t_entry + 1]))

    # Phase 2: Braking / Deceleration
    decel_duration = float(max(0.1, (t_min - t_entry) * 0.1))
    decel_distance = float(np.sum(step_dis[t_entry : t_min + 1]))
    dec_hi = min(n, t_min + 3)
    peak_decel = float(-np.min(a_t[t_entry:dec_hi])) if dec_hi > t_entry else float(-a_t[t_entry])
    min_break_speed = float(v[t_min])
    mean_decel = float((stem_entry_speed - min_break_speed) / decel_duration)
    speed_drop_pct = float((stem_entry_speed - min_break_speed) / max(stem_entry_speed, 1.0))

    # Phase 3: Apex Turn Geometry
    ap_lo = max(0, t_brk - 2)
    ap_hi = min(n, t_brk + 3)
    apex_ac = float(np.max(a_c[ap_lo:ap_hi]))
    apex_bend_power = float(np.max(bp[ap_lo:ap_hi]))
    apex_turn_radius = float(min(20.0, (v[t_brk] ** 2) / max(a_c[t_brk], 0.5)))
    apex_kappa = float(kappa[t_brk])

    w_lo = max(0, t_brk - 5)
    w_hi = min(n - 1, t_brk + 5)
    turn_angle_deg = float(np.rad2deg(abs(dir_unw[w_hi] - dir_unw[w_lo])))
    arc_len = float(np.sum(step_dis[w_lo : w_hi + 1]))
    chord_len = float(np.hypot(x[w_hi] - x[w_lo], y[w_hi] - y[w_lo]))
    cut_crispness_ratio = float(arc_len / max(chord_len, 0.25))
    apex_jerk = float(np.quantile(j[w_lo : min(n, t_brk + 6)], 0.95))

    # Phase 4: Exit Re-Acceleration
    ex_hi = min(n, t_min + 11)
    exit_1s_dist = float(np.sum(step_dis[t_min:ex_hi]))
    exit_peak_accel = float(max(0.0, np.max(a_t[t_min:ex_hi]))) if ex_hi > t_min else 0.0
    exit_speed_1s = float(v[min(n - 1, t_min + 10)])
    exit_recovery_ratio = float(exit_speed_1s / max(stem_entry_speed, 1.0))

    return {
        "release_1s_dist": release_1s_dist,
        "stem_entry_speed": stem_entry_speed,
        "stem_peak_accel": stem_peak_accel,
        "decel_duration": decel_duration,
        "decel_distance": decel_distance,
        "peak_decel": peak_decel,
        "mean_decel": mean_decel,
        "min_break_speed": min_break_speed,
        "speed_drop_pct": speed_drop_pct,
        "apex_ac": apex_ac,
        "apex_bend_power": apex_bend_power,
        "apex_turn_radius": apex_turn_radius,
        "apex_kappa": apex_kappa,
        "turn_angle_deg": turn_angle_deg,
        "cut_crispness_ratio": cut_crispness_ratio,
        "apex_jerk": apex_jerk,
        "exit_1s_dist": exit_1s_dist,
        "exit_peak_accel": exit_peak_accel,
        "exit_speed_1s": exit_speed_1s,
        "exit_recovery_ratio": exit_recovery_ratio,
    }


def extract_combine_wr_phases(
    combine_tracking: pd.DataFrame,
    combine_results: pd.DataFrame,
) -> tuple[list[dict[str, Any]], pd.DataFrame]:
    """Stage 1: Combine 4-phase route kinematics, calibration ANOVA, and tracked 40-yd features."""
    wr_ids = set(combine_results.loc[combine_results["combine_position"] == "WR", "nfl_id"].astype(int))
    pf = combine_tracking[
        (combine_tracking["entity_type"] == "PLAYER") & (combine_tracking["nfl_id"].isin(wr_ids))
    ].copy()
    pf["drill_name"] = pf["drill_name"].replace(DRILL_NAME_MAP)
    pf["ts"] = pd.to_datetime(pf["time"], errors="coerce")
    pf = pf.sort_values(["drill_name", "event_id", "ts"]).reset_index(drop=True)

    # 1A: Breaking routes
    brk_df = pf[pf["drill_name"].isin(WR_BREAK_DRILLS)].copy().reset_index(drop=True)
    ev_codes, _ = pd.factorize(brk_df["drill_name"].astype(str) + "|" + brk_df["event_id"].astype(str))
    starts = np.flatnonzero(np.concatenate(([True], ev_codes[1:] != ev_codes[:-1])))
    ends = np.concatenate((starts[1:], [len(brk_df)]))

    x_all = brk_df["x"].to_numpy(dtype=np.float64)
    y_all = brk_df["y"].to_numpy(dtype=np.float64)
    dir_all = brk_df["dir"].to_numpy(dtype=np.float64)
    dnames = brk_df["drill_name"].to_numpy()
    ev_ids = brk_df["event_id"].to_numpy()
    nfl_ids = brk_df["nfl_id"].to_numpy(dtype=np.int64)
    years = brk_df["draft_year"].to_numpy(dtype=np.int64)

    rep_rows = []
    for st, en in zip(starts, ends):
        x = x_all[st:en]
        y = y_all[st:en]
        dir_deg = dir_all[st:en]
        if len(x) < 12:
            continue
        kin = compute_kinematics_arrays(x, y, dir_deg, dt=0.1, max_window=7)
        onset_arr = np.flatnonzero(kin["v"] >= 0.5)
        onset = int(onset_arr[0]) if len(onset_arr) else 0
        if len(x) - onset < 10:
            continue
        feats = extract_4phase_from_traj(x, y, kin, onset)
        feats["nfl_id"] = int(nfl_ids[st])
        feats["draft_year"] = int(years[st])
        feats["drill_name"] = str(dnames[st])
        feats["event_id"] = str(ev_ids[st])
        rep_rows.append(feats)

    reps_df = pd.DataFrame(rep_rows)

    # Draft-year calibration ANOVA per drill
    anova_cols = [
        "stem_entry_speed",
        "apex_bend_power",
        "apex_ac",
        "peak_decel",
        "apex_turn_radius",
        "min_break_speed",
    ]
    anova_rows = []
    for dname in WR_BREAK_DRILLS:
        dsub = reps_df[reps_df["drill_name"] == dname]
        for col in anova_cols:
            groups = [dsub.loc[dsub["draft_year"] == yr, col].dropna().to_numpy() for yr in [2023, 2024, 2025]]
            groups_ok = [g for g in groups if len(g) >= 3]
            if len(groups_ok) >= 2:
                f_stat, p_val = f_oneway(*groups_ok)
            else:
                f_stat, p_val = np.nan, np.nan
            anova_rows.append(
                {
                    "drill_name": dname,
                    "metric": col,
                    "mean_2023": float(np.mean(groups[0])) if len(groups[0]) else np.nan,
                    "mean_2024": float(np.mean(groups[1])) if len(groups[1]) else np.nan,
                    "mean_2025": float(np.mean(groups[2])) if len(groups[2]) else np.nan,
                    "anova_F": float(f_stat) if not np.isnan(f_stat) else np.nan,
                    "anova_p": float(p_val) if not np.isnan(p_val) else np.nan,
                }
            )

    # Compute within-(drill_name, draft_year) z-scores
    z_df = reps_df[["nfl_id", "drill_name", "draft_year"]].copy()
    for col in PHASE_FEATURES:
        grp = reps_df.groupby(["drill_name", "draft_year"])[col]
        mu = grp.transform("mean")
        sd = grp.transform("std").replace(0.0, np.nan)
        z_df[f"{col}_z"] = ((reps_df[col] - mu) / sd).fillna(0.0)

    raw_player = reps_df.groupby("nfl_id", as_index=False)[PHASE_FEATURES].mean()
    z_cols = [f"{col}_z" for col in PHASE_FEATURES]
    z_player = z_df.groupby("nfl_id", as_index=False)[z_cols].mean()

    # Drill-specific z-scored features for Top 5 drills
    drill_key_cols = ["apex_bend_power", "apex_ac", "peak_decel", "apex_turn_radius", "min_break_speed"]
    indiv_parts = []
    for dname in TOP5_INDIV_DRILLS:
        short = dname.split("_")[0].lower()
        sub_d = z_df[z_df["drill_name"] == dname][["nfl_id"] + [f"{c}_z" for c in drill_key_cols]].copy()
        sub_d = sub_d.groupby("nfl_id", as_index=False).mean()
        sub_d = sub_d.rename(columns={f"{c}_z": f"{short}_{c}_z" for c in drill_key_cols})
        indiv_parts.append(sub_d)

    # 1B: Tracked 40-yard dash for WRs
    f40_df = pf[pf["drill_name"] == "FORTY_YARD_DASH"].copy().reset_index(drop=True)
    ev40, _ = pd.factorize(f40_df["event_id"].astype(str))
    s40 = np.flatnonzero(np.concatenate(([True], ev40[1:] != ev40[:-1])))
    e40 = np.concatenate((s40[1:], [len(f40_df)]))
    x40 = f40_df["x"].to_numpy(dtype=np.float64)
    y40 = f40_df["y"].to_numpy(dtype=np.float64)
    d40 = f40_df["dir"].to_numpy(dtype=np.float64)
    n40 = f40_df["nfl_id"].to_numpy(dtype=np.int64)

    f40_rows = []
    for st, en in zip(s40, e40):
        x = x40[st:en]
        y = y40[st:en]
        if len(x) < 20:
            continue
        kin = compute_kinematics_arrays(x, y, d40[st:en], dt=0.1, max_window=7)
        v = kin["v"]
        a_t = kin["a_t"]
        onset_arr = np.flatnonzero(v >= 0.5)
        onset = int(onset_arr[0]) if len(onset_arr) else 0
        if len(x) - onset < 20:
            continue
        peak_v = float(np.max(v[onset:]))
        first_1s_dist = float(np.sum(kin["step_dis"][onset : min(len(x), onset + 11)]))
        peak_acc = float(np.max(a_t[onset : min(len(x), onset + 20)]))
        t90_arr = np.flatnonzero(v[onset:] >= 0.90 * peak_v)
        t_90 = float(t90_arr[0] * 0.1) if len(t90_arr) else np.nan
        idx_4s = min(len(x) - 1, onset + 40)
        late_ret = float(v[idx_4s] / max(peak_v, 1.0))
        f40_rows.append(
            {
                "nfl_id": int(n40[st]),
                "f40_peak_speed": peak_v,
                "f40_first_1s_dist": first_1s_dist,
                "f40_peak_accel": peak_acc,
                "f40_time_to_90pct_vmax": t_90,
                "f40_late_speed_retention": late_ret,
            }
        )
    f40_player = pd.DataFrame(f40_rows).groupby("nfl_id", as_index=False).mean() if f40_rows else pd.DataFrame(columns=["nfl_id"])

    wr_combine = raw_player.merge(z_player, on="nfl_id", how="inner")
    for part in indiv_parts:
        wr_combine = wr_combine.merge(part, on="nfl_id", how="left")
    wr_combine = wr_combine.merge(f40_player, on="nfl_id", how="left")

    return anova_rows, wr_combine


def extract_wr_game_routes_v2(wr_plays: pd.DataFrame) -> pd.DataFrame:
    """Stage 2: Extract alignment, time_to_throw, and 4-phase kinematics for REG WR route plays."""
    keys = wr_plays[["game_id", "play_id", "nfl_id", "play_direction"]].drop_duplicates().copy()
    target_nfl = set(keys["nfl_id"].astype(int).tolist())
    target_games = set(keys["game_id"].astype(int).tolist())

    rows: list[dict[str, Any]] = []
    for year in [2023, 2024, 2025]:
        t0 = time.time()
        gt = read_csv_fast(
            DATA_DIR / f"game_tracking_{year}.csv",
            usecols=["game_id", "play_id", "nfl_id", "time", "x", "y", "s", "a", "dis", "o", "dir", "event"],
        )
        gt = gt[gt["nfl_id"].isin(target_nfl) & gt["game_id"].isin(target_games)].copy()
        gt = gt.merge(keys, on=["game_id", "play_id", "nfl_id"], how="inner")
        if gt.empty:
            continue

        gt["ts_sec"] = pd.to_datetime(gt["time"], errors="coerce").astype("int64") / 1e9
        gt = gt.sort_values(["game_id", "play_id", "nfl_id", "ts_sec"]).reset_index(drop=True)

        g_arr = gt["game_id"].to_numpy(dtype=np.int64)
        p_arr = gt["play_id"].to_numpy(dtype=np.int64)
        n_arr = gt["nfl_id"].to_numpy(dtype=np.int64)
        same_prev = (g_arr[1:] == g_arr[:-1]) & (p_arr[1:] == p_arr[:-1]) & (n_arr[1:] == n_arr[:-1])
        starts = np.flatnonzero(np.concatenate(([True], ~same_prev)))
        ends = np.concatenate((starts[1:], [len(gt)]))

        ts_all = gt["ts_sec"].to_numpy(dtype=np.float64)
        x_all = gt["x"].to_numpy(dtype=np.float64)
        y_all = gt["y"].to_numpy(dtype=np.float64)
        o_all = gt["o"].to_numpy(dtype=np.float64)
        dir_all = gt["dir"].to_numpy(dtype=np.float64)
        ev_all = gt["event"].fillna("").to_numpy(dtype=object)
        pdir_all = gt["play_direction"].to_numpy(dtype=object)

        for st, en in zip(starts, ends):
            evs = ev_all[st:en]
            snap_arr = np.flatnonzero(evs == "ball_snap")
            if len(snap_arr) == 0:
                continue
            snap_i = int(snap_arr[0])
            t_rel = ts_all[st:en] - ts_all[st + snap_i]
            post_ev = evs[snap_i + 1 :]
            pf_arr = np.flatnonzero(post_ev == "pass_forward")
            ttt = float(t_rel[snap_i + 1 + int(pf_arr[0])]) if len(pf_arr) else np.nan
            end_arr = np.flatnonzero(
                (post_ev == "pass_forward") | (post_ev == "pass_arrived") | (post_ev == "qb_sack")
            )
            t_end_ev = float(t_rel[snap_i + 1 + int(end_arr[0])]) if len(end_arr) else 99.0

            x = x_all[st:en].copy()
            y = y_all[st:en].copy()
            o_deg = o_all[st:en].copy()
            dir_deg = dir_all[st:en].copy()
            if pdir_all[st] == "left":
                x = 120.0 - x
                y = 53.33 - y
                o_deg = (o_deg + 180.0) % 360.0
                dir_deg = (dir_deg + 180.0) % 360.0

            y_snap = float(y[snap_i])
            sideline_dist_snap = float(max(0.0, min(y_snap, 53.33 - y_snap)))

            max_t = min(3.55, t_end_ev + 0.05)
            win_mask = (t_rel >= -1e-6) & (t_rel <= max_t)
            if np.sum(win_mask) < 10:
                continue

            xw = x[win_mask]
            yw = y[win_mask]
            ow = o_deg[win_mask]
            dw = dir_deg[win_mask]
            kin = compute_kinematics_arrays(xw, yw, dw, dt=0.1, max_window=5)
            ph = extract_4phase_from_traj(xw, yw, kin, onset=0)
            v2 = kin["v"] >= 2.0
            odir_cos = float(np.mean(np.cos(np.deg2rad(ow[v2] - dw[v2])))) if np.any(v2) else np.nan

            rows.append(
                {
                    "game_id": int(g_arr[st]),
                    "play_id": int(p_arr[st]),
                    "nfl_id": int(n_arr[st]),
                    "sideline_dist_snap": sideline_dist_snap,
                    "is_slot_snap": bool(sideline_dist_snap > 10.5),
                    "time_to_throw": ttt,
                    "g_release_1s_dist": ph["release_1s_dist"],
                    "g_stem_speed": ph["stem_entry_speed"],
                    "g_peak_decel": ph["peak_decel"],
                    "g_min_break_speed": ph["min_break_speed"],
                    "g_speed_drop_pct": ph["speed_drop_pct"],
                    "g_apex_ac": ph["apex_ac"],
                    "g_apex_bend_power": ph["apex_bend_power"],
                    "g_apex_turn_radius": ph["apex_turn_radius"],
                    "g_cut_crispness_ratio": ph["cut_crispness_ratio"],
                    "g_exit_1s_dist": ph["exit_1s_dist"],
                    "g_exit_peak_accel": ph["exit_peak_accel"],
                    "g_o_dir_cos": odir_cos,
                }
            )
        print(f"    Processed WR game_tracking_{year}.csv in {time.time() - t0:.1f}s")

    return pd.DataFrame(rows)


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


def build_wr_outcomes_v2(
    players: pd.DataFrame,
    combine_results: pd.DataFrame,
    games: pd.DataFrame,
    player_play: pd.DataFrame,
    wr_game_df: pd.DataFrame,
) -> tuple[dict[str, Any], pd.DataFrame, pd.DataFrame]:
    """Stage 3: Build sep_oe_v1, sep_oe_v2 (slot/ttt/pass_length controlled), tprr_oe, yprr, epa."""
    pp = player_play.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left")
    pp = pp.merge(combine_results[["nfl_id", "combine_position"]], on="nfl_id", how="left")
    wr_plays = pp[
        (pp["season_type"] == "REG")
        & (pp["play_nullified_by_penalty"] != "Y")
        & (pp["combine_position"] == "WR")
        & (pp["route_ran"].notna())
    ].copy()

    wr_plays = wr_plays.merge(
        wr_game_df[["game_id", "play_id", "nfl_id", "sideline_dist_snap", "is_slot_snap", "time_to_throw"]],
        on=["game_id", "play_id", "nfl_id"],
        how="left",
    )
    wr_plays["down_str"] = wr_plays["down"].fillna(-1).astype(int).astype(str)
    wr_plays["season_str"] = wr_plays["season"].astype(str)
    wr_plays["motion_str"] = np.where(wr_plays["in_motion_at_ball_snap"] == True, "True", "False")
    wr_plays["is_target"] = (wr_plays["target"] == True).astype(float)
    wr_plays["target_str"] = np.where(wr_plays["target"] == True, "True", "False")
    wr_plays["slot_str"] = wr_plays["is_slot_snap"].fillna(False).astype(str)
    wr_plays["is_break_route"] = wr_plays["route_ran"].isin(WR_NFL_BREAK_ROUTES)
    wr_plays["is_man"] = wr_plays["team_coverage_man_zone"] == "MAN_COVERAGE"
    wr_plays["rec_yards_clean"] = np.where(wr_plays["target"] == True, wr_plays["rec_yards"].fillna(0.0), 0.0)
    wr_plays["epa_target"] = np.where(wr_plays["target"] == True, wr_plays["expected_points_added"], np.nan)
    wr_plays["yac_oe_play"] = wr_plays["yards_after_catch"] - wr_plays["expected_yards_after_catch"]

    lined_up_counts = wr_plays["lined_up_position"].value_counts(dropna=False).to_dict()

    # TPRR Over Expected (v2 adds slot & alignment)
    tprr_cat = [
        "route_ran",
        "team_coverage_man_zone",
        "motion_str",
        "offense_formation",
        "lined_up_position",
        "receiver_alignment",
        "slot_str",
        "down_str",
        "season_str",
    ]
    wr_plays["tprr_oe"] = residualize_context(
        wr_plays, "is_target", tprr_cat, ["cushion", "yards_to_go", "sideline_dist_snap"], alpha=10.0
    )

    # Separation Over Expected v1 and v2
    sep_df = wr_plays[wr_plays["separation_at_pass_forward"].notna()].copy()
    sep_df["sep"] = sep_df["separation_at_pass_forward"].astype(float)

    v1_cat = ["route_ran", "team_coverage_man_zone", "team_coverage_type", "motion_str", "offense_formation", "down_str", "season_str"]
    sep_df["sep_oe_v1"] = residualize_context(sep_df, "sep", v1_cat, ["cushion", "yards_to_go"], alpha=10.0)

    v2_cat = v1_cat + ["lined_up_position", "receiver_alignment", "slot_str", "target_str"]
    v2_num = ["cushion", "yards_to_go", "sideline_dist_snap", "time_to_throw", "pass_length"]
    sep_df["sep_oe_v2"] = residualize_context(sep_df, "sep", v2_cat, v2_num, alpha=10.0)

    # Aggregate to player level
    route_agg = wr_plays.groupby("nfl_id", as_index=False).agg(
        n_routes=("play_id", "size"),
        slot_rate=("is_slot_snap", "mean"),
        mean_sideline_dist=("sideline_dist_snap", "mean"),
        tprr_raw=("is_target", "mean"),
        tprr_oe=("tprr_oe", "mean"),
        yprr=("rec_yards_clean", "mean"),
        epa_per_target=("epa_target", "mean"),
        epa_per_route=("epa_target", lambda s: float(np.nansum(s)) / max(len(s), 1)),
    )
    sep_agg = sep_df.groupby("nfl_id", as_index=False).agg(
        n_sep_plays=("play_id", "size"),
        sep_raw=("sep", "mean"),
        sep_oe_v1=("sep_oe_v1", "mean"),
        sep_oe_v2=("sep_oe_v2", "mean"),
    )
    sep_brk = (
        sep_df[sep_df["is_break_route"]]
        .groupby("nfl_id", as_index=False)
        .agg(n_sep_breaks=("play_id", "size"), sep_oe_v2_breaks=("sep_oe_v2", "mean"))
    )
    sep_man = (
        sep_df[sep_df["is_man"]]
        .groupby("nfl_id", as_index=False)
        .agg(n_sep_man=("play_id", "size"), sep_oe_v2_man=("sep_oe_v2", "mean"))
    )
    sep_tgt = (
        sep_df[sep_df["target"] == True]
        .groupby("nfl_id", as_index=False)
        .agg(n_sep_tgt=("play_id", "size"), sep_oe_v2_targeted=("sep_oe_v2", "mean"))
    )
    sep_untgt = (
        sep_df[sep_df["target"] != True]
        .groupby("nfl_id", as_index=False)
        .agg(n_sep_untgt=("play_id", "size"), sep_oe_v2_untargeted=("sep_oe_v2", "mean"))
    )
    yac_agg = (
        wr_plays[wr_plays["yac_oe_play"].notna()]
        .groupby("nfl_id", as_index=False)
        .agg(n_yac=("play_id", "size"), yac_oe_mean=("yac_oe_play", "mean"))
    )

    wr_player = (
        route_agg.merge(sep_agg, on="nfl_id", how="outer")
        .merge(sep_brk, on="nfl_id", how="left")
        .merge(sep_man, on="nfl_id", how="left")
        .merge(sep_tgt, on="nfl_id", how="left")
        .merge(sep_untgt, on="nfl_id", how="left")
        .merge(yac_agg, on="nfl_id", how="left")
    )
    wr_player["sep_oe_v2_eb"] = wr_player["sep_oe_v2"] * (wr_player["n_sep_plays"] / (wr_player["n_sep_plays"] + 50.0))
    wr_player["tprr_oe_eb"] = wr_player["tprr_oe"] * (wr_player["n_routes"] / (wr_player["n_routes"] + 50.0))

    # Game kinematics aggregated to player
    g_cols = [c for c in wr_game_df.columns if c.startswith("g_")]
    game_player = wr_game_df.groupby("nfl_id", as_index=False)[g_cols].mean()

    meta = {"lined_up_position_counts": lined_up_counts, "n_wr_route_plays": int(len(wr_plays)), "n_wr_sep_plays": int(len(sep_df))}
    return meta, wr_player, game_player


def partial_pearson(x: np.ndarray, y: np.ndarray, controls: np.ndarray) -> tuple[float, float]:
    """Compute partial Pearson r and two-sided p-value."""
    n = len(x)
    if n < controls.shape[1] + 5:
        return np.nan, np.nan
    C = np.column_stack([np.ones(n), controls])
    bx, _, _, _ = np.linalg.lstsq(C, x, rcond=None)
    by, _, _, _ = np.linalg.lstsq(C, y, rcond=None)
    rx = x - C @ bx
    ry = y - C @ by
    if np.std(rx) < 1e-12 or np.std(ry) < 1e-12:
        return np.nan, np.nan
    r, p = pearsonr(rx, ry)
    return float(r), float(p)


def run_confounder_stress_test(df: pd.DataFrame, feature_cols: list[str], outcome_col: str) -> pd.DataFrame:
    """Compute raw, weight/height-partial, full-confounder-partial, and per-draft-year correlations."""
    rows = []
    ctrl_wh = ["combine_weight", "combine_height"]
    ctrl_full = ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025"]

    for f in feature_cols:
        if f not in df.columns:
            continue
        sub = df[[f, outcome_col, "draft_year"] + ctrl_full].dropna()
        if len(sub) < 20 or sub[f].std() < 1e-12:
            continue
        x = sub[f].to_numpy(dtype=np.float64)
        y = sub[outcome_col].to_numpy(dtype=np.float64)
        pr, pp = pearsonr(x, y)
        sr, sp = spearmanr(x, y)
        r_wh, p_wh = partial_pearson(x, y, sub[ctrl_wh].to_numpy(dtype=np.float64))
        r_full, p_full = partial_pearson(x, y, sub[ctrl_full].to_numpy(dtype=np.float64))

        yr_r = {}
        for yr in [2023, 2024, 2025]:
            ysub = sub[sub["draft_year"] == yr]
            if len(ysub) >= 8 and ysub[f].std() > 1e-12:
                ry, _ = pearsonr(ysub[f], ysub[outcome_col])
                yr_r[yr] = float(ry)
            else:
                yr_r[yr] = np.nan

        rows.append(
            {
                "outcome": outcome_col,
                "feature": f,
                "n": int(len(sub)),
                "pearson_r": float(pr),
                "spearman_r": float(sr),
                "partial_wh_r": float(r_wh),
                "partial_wh_p": float(p_wh),
                "partial_full_r": float(r_full),
                "partial_full_p": float(p_full),
                "r_2023": yr_r[2023],
                "r_2024": yr_r[2024],
                "r_2025": yr_r[2025],
            }
        )
    out = pd.DataFrame(rows)
    if not out.empty:
        out["abs_full"] = out["partial_full_r"].abs()
        out = out.sort_values("abs_full", ascending=False).drop(columns=["abs_full"]).reset_index(drop=True)
    return out


def run_oos_validation(df: pd.DataFrame, target_col: str, track_cols: list[str]) -> list[dict[str, Any]]:
    """Run 5x10 RepeatedKFold and Leave-One-Draft-Year-Out CV."""
    anthro_cols = ["combine_weight", "combine_height", "arm_length", "slot_rate", "is_2024", "is_2025"]
    sw_cols = ["forty", "ten_yd_split", "ngs_athleticism_score"]
    f40_cols = ["f40_peak_speed", "f40_first_1s_dist", "f40_late_speed_retention"]
    draft_cols = ["log_draft_pick"]

    req = list(dict.fromkeys([target_col, "draft_year"] + anthro_cols + sw_cols + f40_cols + draft_cols + track_cols))
    sub = df.dropna(subset=req).reset_index(drop=True)
    if len(sub) < 25:
        return []

    y = sub[target_col].to_numpy(dtype=np.float64)
    groups = sub["draft_year"].to_numpy()
    rkf_splits = list(RepeatedKFold(n_splits=5, n_repeats=10, random_state=42).split(sub))
    lodo_splits = list(LeaveOneGroupOut().split(sub, y, groups))

    model_specs = {
        "M0_Anthro_Slot_Yr": anthro_cols,
        "M1_Stopwatch_NGS": anthro_cols + sw_cols,
        "M1b_Tracked_40": anthro_cols + sw_cols + f40_cols,
        "M2_Add_Draft": anthro_cols + sw_cols + draft_cols,
        "M3_Route_Kinematics_Over_SW": anthro_cols + sw_cols + track_cols,
        "M4_Route_Kinematics_Over_Draft": anthro_cols + sw_cols + draft_cols + track_cols,
    }
    alphas = np.logspace(-1, 4, 30)
    rows = []

    for cv_name, splits in [("5x10_RepeatedKFold", rkf_splits), ("LODO_CV", lodo_splits)]:
        for mname, cols in model_specs.items():
            X = sub[cols].to_numpy(dtype=np.float64)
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
            rmse = float(root_mean_squared_error(yt, yp))
            pr, pp = pearsonr(yt, yp) if np.std(yp) > 1e-12 else (0.0, 1.0)
            rows.append(
                {
                    "cv_scheme": cv_name,
                    "n_players": int(len(sub)),
                    "target": target_col,
                    "model": mname,
                    "oos_r2": round(r2, 4),
                    "oos_rmse": round(rmse, 5),
                    "oos_pearson_r": round(float(pr), 4),
                    "oos_pearson_p": round(float(pp), 4),
                }
            )
    return rows


def build_markdown(payload: dict[str, Any]) -> str:
    """Format Phase 3 forensic diagnostic report with zero em/en dashes."""
    lines = [
        "# Phase 3: WR Route Break Mechanism Diagnostic & Calibration Audit",
        "",
        "## 1. Draft-Year Calibration ANOVA (Combine Breaking Routes)",
        md_table(pd.DataFrame(payload["calibration_anova"]), float_fmt=".3f"),
        "",
        "## 2. NFL WR Outcome Metadata & Draft-Year Means",
        f"- Route plays: **{payload['outcome_meta']['n_wr_route_plays']:,}** | Separation plays: **{payload['outcome_meta']['n_wr_sep_plays']:,}**",
        f"- `lined_up_position` counts: `{payload['outcome_meta']['lined_up_position_counts']}`",
        "",
        "### Outcome Means by Draft Year (`>=30` Sep Plays)",
        md_table(pd.DataFrame(payload["year_outcome_means"]), float_fmt=".3f"),
        "",
        "## 3. Confounder Stress Test vs. `sep_oe_v2` (Slot, TTT, Pass Length, Cushion, Route, Coverage, Year Controlled)",
        md_table(pd.DataFrame(payload["stress_sep_v2"]), max_rows=25, float_fmt=".3f"),
        "",
        "### Confounder Stress Test vs. `sep_oe_v2_breaks`",
        md_table(pd.DataFrame(payload["stress_sep_v2_breaks"]), max_rows=18, float_fmt=".3f"),
        "",
        "### Confounder Stress Test vs. `sep_oe_v2_targeted` vs. `sep_oe_v2_untargeted`",
        "**Targeted Plays Only:**",
        md_table(pd.DataFrame(payload["stress_sep_v2_tgt"]), max_rows=12, float_fmt=".3f"),
        "",
        "**Untargeted Plays Only:**",
        md_table(pd.DataFrame(payload["stress_sep_v2_untgt"]), max_rows=12, float_fmt=".3f"),
        "",
        "### Confounder Stress Test vs. `tprr_oe`",
        md_table(pd.DataFrame(payload["stress_tprr_oe"]), max_rows=18, float_fmt=".3f"),
        "",
        "### Confounder Stress Test vs. `yprr`",
        md_table(pd.DataFrame(payload["stress_yprr"]), max_rows=18, float_fmt=".3f"),
        "",
        "### Confounder Stress Test vs. `yac_oe_mean`",
        md_table(pd.DataFrame(payload["stress_yac"]), max_rows=15, float_fmt=".3f"),
        "",
        "## 4. Drill-by-Drill Breakdown (Within-Year Z-Scored Features vs. `sep_oe_v2` & `tprr_oe`)",
        md_table(pd.DataFrame(payload["drill_breakdown"]), float_fmt=".3f"),
        "",
        "## 5. Combine -> Game 4-Phase Kinematic Translation (Controlling for Weight, Height, Slot Rate, Draft Year)",
        md_table(pd.DataFrame(payload["combine_to_game_diag"]), float_fmt=".3f"),
        "",
        "## 6. Real-Player Sanity Audit (`>=50` Routes, Ranked by `apex_bend_power_z`)",
        "**Highest `apex_bend_power_z` (Top 12):**",
        md_table(pd.DataFrame(payload["top12_players"]), float_fmt=".3f"),
        "",
        "**Lowest `apex_bend_power_z` (Bottom 12):**",
        md_table(pd.DataFrame(payload["bottom12_players"]), float_fmt=".3f"),
        "",
        "## 7. Strict Out-of-Sample Validation (`5x10_RepeatedKFold` & `LODO_CV`)",
        md_table(pd.DataFrame(payload["oos_cv"]), float_fmt=".4f"),
        "",
    ]
    return "\n".join(lines).replace("\u2014", "-").replace("\u2013", "-")


def main() -> None:
    t0 = time.time()
    PROC_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/5] Loading core tables...")
    players = read_csv_fast(DATA_DIR / "players.csv")
    combine_results = read_csv_fast(DATA_DIR / "combine_results.csv")
    games = read_csv_fast(DATA_DIR / "games.csv")
    player_play = read_csv_fast(DATA_DIR / "player_play.csv")
    combine_tracking = read_csv_fast(DATA_DIR / "combine_tracking.csv")

    print("[2/5] Extracting Combine WR 4-phase kinematics + calibration ANOVA + tracked 40...")
    anova_rows, wr_combine = extract_combine_wr_phases(combine_tracking, combine_results)
    wr_combine.to_parquet(PROC_DIR / "wr_combine_phases.parquet", index=False)

    pp_reg = player_play.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left").merge(
        combine_results[["nfl_id", "combine_position"]], on="nfl_id", how="left"
    )
    wr_route_plays = pp_reg[
        (pp_reg["season_type"] == "REG")
        & (pp_reg["play_nullified_by_penalty"] != "Y")
        & (pp_reg["combine_position"] == "WR")
        & (pp_reg["route_ran"].notna())
    ]

    print("[3/5] Extracting enriched in-game 10 Hz WR route kinematics...")
    wr_game_df = extract_wr_game_routes_v2(wr_route_plays)
    wr_game_df.to_parquet(PROC_DIR / "wr_game_routes_v2.parquet", index=False)

    print("[4/5] Computing gold-standard controlled WR NFL outcomes...")
    outcome_meta, wr_player, wr_game_player = build_wr_outcomes_v2(
        players, combine_results, games, player_play, wr_game_df
    )

    master = (
        players[["nfl_id", "display_name", "draft_overall_pick"]]
        .merge(combine_results, on="nfl_id", how="inner")
        .query("combine_position == 'WR'")
        .merge(wr_combine, on="nfl_id", how="inner")
        .merge(wr_player, on="nfl_id", how="inner")
        .merge(wr_game_player, on="nfl_id", how="left")
    )
    master["log_draft_pick"] = np.log1p(master["draft_overall_pick"].fillna(270.0))
    master["is_2024"] = (master["draft_year"] == 2024).astype(float)
    master["is_2025"] = (master["draft_year"] == 2025).astype(float)

    df30 = master[master["n_sep_plays"] >= 30].copy()

    year_means = (
        df30.groupby("draft_year", as_index=False)
        .agg(
            n_wrs=("nfl_id", "nunique"),
            slot_rate=("slot_rate", "mean"),
            sep_oe_v1=("sep_oe_v1", "mean"),
            sep_oe_v2=("sep_oe_v2", "mean"),
            tprr_oe=("tprr_oe", "mean"),
            yprr=("yprr", "mean"),
        )
        .to_dict(orient="records")
    )

    print("[5/5] Running confounder stress tests, drill breakdowns, and OOS CV...")
    scan_feats = (
        [f"{c}_z" for c in PHASE_FEATURES]
        + ["apex_bend_power", "apex_ac", "peak_decel", "apex_turn_radius", "min_break_speed", "cut_crispness_ratio", "exit_peak_accel"]
        + ["f40_peak_speed", "f40_first_1s_dist", "f40_peak_accel", "f40_time_to_90pct_vmax", "f40_late_speed_retention"]
        + ["forty", "ten_yd_split", "three_cone", "short_shuttle", "vertical", "broad_jump", "ngs_athleticism_score", "ngs_final_score", "log_draft_pick"]
    )
    stress_sep_v2 = run_confounder_stress_test(df30, scan_feats, "sep_oe_v2")
    stress_sep_brk = run_confounder_stress_test(df30, scan_feats, "sep_oe_v2_breaks")
    stress_sep_tgt = run_confounder_stress_test(df30[df30["n_sep_tgt"] >= 10], scan_feats, "sep_oe_v2_targeted")
    stress_sep_untgt = run_confounder_stress_test(df30, scan_feats, "sep_oe_v2_untargeted")
    stress_tprr = run_confounder_stress_test(df30, scan_feats, "tprr_oe")
    stress_yprr = run_confounder_stress_test(df30, scan_feats, "yprr")
    stress_yac = run_confounder_stress_test(df30, scan_feats, "yac_oe_mean")

    # Drill-by-drill breakdown
    drill_cols = [c for c in df30.columns if any(c.startswith(d.split("_")[0].lower() + "_") for d in TOP5_INDIV_DRILLS)]
    drill_rows = []
    ctrl_full = ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025"]
    for oc in ["sep_oe_v2", "tprr_oe"]:
        stbl = run_confounder_stress_test(df30, drill_cols, oc)
        if not stbl.empty:
            drill_rows.extend(stbl.to_dict(orient="records"))

    # Combine -> Game 4-Phase translation
    pairs = [
        ("release_1s_dist_z", "g_release_1s_dist"),
        ("stem_entry_speed_z", "g_stem_speed"),
        ("peak_decel_z", "g_peak_decel"),
        ("min_break_speed_z", "g_min_break_speed"),
        ("speed_drop_pct_z", "g_speed_drop_pct"),
        ("apex_ac_z", "g_apex_ac"),
        ("apex_bend_power_z", "g_apex_bend_power"),
        ("apex_turn_radius_z", "g_apex_turn_radius"),
        ("cut_crispness_ratio_z", "g_cut_crispness_ratio"),
        ("exit_1s_dist_z", "g_exit_1s_dist"),
        ("exit_peak_accel_z", "g_exit_peak_accel"),
        ("apex_ac", "g_apex_ac"),
        ("apex_bend_power", "g_apex_bend_power"),
        ("f40_peak_speed", "g_stem_speed"),
        ("forty", "g_stem_speed"),
    ]
    c2g_rows = []
    for c_feat, g_feat in pairs:
        sub = df30[[c_feat, g_feat] + ctrl_full].dropna()
        if len(sub) < 20:
            continue
        pr, _ = pearsonr(sub[c_feat], sub[g_feat])
        sr, _ = spearmanr(sub[c_feat], sub[g_feat])
        rf, pf_p = partial_pearson(
            sub[c_feat].to_numpy(dtype=np.float64),
            sub[g_feat].to_numpy(dtype=np.float64),
            sub[ctrl_full].to_numpy(dtype=np.float64),
        )
        c2g_rows.append(
            {
                "combine_feature": c_feat,
                "game_feature": g_feat,
                "n": int(len(sub)),
                "pearson_r": float(pr),
                "spearman_r": float(sr),
                "partial_full_r": float(rf),
                "partial_full_p": float(pf_p),
            }
        )

    # Real-player sanity audit (>= 50 routes)
    df50r = master[master["n_routes"] >= 50].copy().sort_values("apex_bend_power_z", ascending=False)
    player_cols = [
        "display_name",
        "draft_year",
        "draft_overall_pick",
        "combine_height",
        "combine_weight",
        "forty",
        "three_cone",
        "n_routes",
        "slot_rate",
        "apex_bend_power_z",
        "apex_ac_z",
        "peak_decel_z",
        "sep_oe_v2",
        "tprr_oe",
        "yprr",
    ]
    top12 = df50r[player_cols].head(12).to_dict(orient="records")
    bottom12 = df50r[player_cols].tail(12).sort_values("apex_bend_power_z", ascending=True).to_dict(orient="records")

    # Strict OOS CV (5x10 RepeatedKFold & LODO-CV)
    z_trio = ["apex_bend_power_z", "peak_decel_z", "exit_peak_accel_z"]
    oos_rows = []
    for target in ["sep_oe_v2", "sep_oe_v2_eb", "tprr_oe", "yprr"]:
        oos_rows.extend(run_oos_validation(df30, target, z_trio))

    payload = {
        "calibration_anova": anova_rows,
        "outcome_meta": outcome_meta,
        "year_outcome_means": year_means,
        "stress_sep_v2": stress_sep_v2.to_dict(orient="records"),
        "stress_sep_v2_breaks": stress_sep_brk.to_dict(orient="records"),
        "stress_sep_v2_tgt": stress_sep_tgt.to_dict(orient="records"),
        "stress_sep_v2_untgt": stress_sep_untgt.to_dict(orient="records"),
        "stress_tprr_oe": stress_tprr.to_dict(orient="records"),
        "stress_yprr": stress_yprr.to_dict(orient="records"),
        "stress_yac": stress_yac.to_dict(orient="records"),
        "drill_breakdown": drill_rows,
        "combine_to_game_diag": c2g_rows,
        "top12_players": top12,
        "bottom12_players": bottom12,
        "oos_cv": oos_rows,
    }

    json_path = REPORTS_DIR / "phase3_wr_mechanism_diagnostic.json"
    md_path = REPORTS_DIR / "phase3_wr_mechanism_diagnostic.md"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(to_native(payload), f, indent=2)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(build_markdown(payload))

    print(f"\n=== PHASE 3 DIAGNOSTIC COMPLETE in {time.time() - t0:.1f}s ===")
    print("Top 10 Stress Test vs sep_oe_v2:")
    print(stress_sep_v2[["feature", "n", "pearson_r", "partial_wh_r", "partial_full_r", "partial_full_p", "r_2023", "r_2024", "r_2025"]].head(10).to_string(index=False))
    print("\nTop 8 Stress Test vs tprr_oe:")
    print(stress_tprr[["feature", "n", "pearson_r", "partial_wh_r", "partial_full_r", "partial_full_p", "r_2023", "r_2024", "r_2025"]].head(8).to_string(index=False))
    print("\nOOS CV Summary:")
    print(pd.DataFrame(oos_rows).to_string(index=False))


if __name__ == "__main__":
    main()
