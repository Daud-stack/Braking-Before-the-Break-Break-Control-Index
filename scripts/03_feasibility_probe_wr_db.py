"""Phase 2B fast multi-angle feasibility probe: Angle 3 (WR) vs. Angle 4 (DB)."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.signal import savgol_filter
from scipy.stats import pearsonr, spearmanr
from sklearn.linear_model import Ridge, RidgeCV
from sklearn.metrics import r2_score, root_mean_squared_error
from sklearn.model_selection import LeaveOneOut, RepeatedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

BASE_DIR = Path(r"c:\Users\daud\Desktop\NFL Big Data Bowl 2027")
DATA_DIR = BASE_DIR / "data" / "nfl-big-data-bowl-2027"
PROC_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"

DRILL_NAME_MAP = {
    "PASS_PRO-MIRROR_DRILL": "PASS_PRO_MIRROR_DRILL",
    "OVER_THE_SHOULDER_ADJUST": "OVER_SHOULDER_ADJUST",
    "SPEED_OUT_LEFT": "SPEED_OUT_ROUTE_LEFT",
    "LINE": "LINE_DRILL",
}

WR_BREAK_DRILLS = {
    "COMEBACK_ROUTE_RIGHT",
    "CURL_ROUTE_RIGHT",
    "DAGGER_ROUTE_LEFT",
    "SLANT_ROUTE_LEFT",
    "SPEED_OUT_ROUTE_LEFT",
    "POST_CORNER_ROUTE_RIGHT",
    "POST_CORNER_ROUTE_LEFT",
    "SLOT_STRIKE_ROUTE_LEFT",
    "SLOT_SAIL_ROUTE_RIGHT",
}
WR_HARD_STOP_DRILLS = {"COMEBACK_ROUTE_RIGHT", "CURL_ROUTE_RIGHT"}
WR_SHARP_CUT_DRILLS = {"DAGGER_ROUTE_LEFT", "SLANT_ROUTE_LEFT", "SPEED_OUT_ROUTE_LEFT"}
WR_VERT_DRILLS = {"GO_ROUTE_RIGHT", "OVER_SHOULDER_ADJUST", "RED_ZONE_FADE_RIGHT"}

DB_TRANSITION_DRILLS = {
    "BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION",
    "BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL",
    "BOX_DRILL",
    "W_DRILL",
}

WR_NFL_BREAK_ROUTES = {"IN", "OUT", "HITCH", "SLANT", "POST", "CORNER", "CROSS"}

WR_PHYSICS_TRIO = ["wr_brk_peak_decel", "wr_brk_reaccel", "wr_brk_peak_ac"]
DB_PHYSICS_TRIO = ["bp45_peak_decel", "bp45_peak_ac", "bp90_reaccel"]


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
    """Compute smoothed 10 Hz kinematics for a single trajectory."""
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
        omega = np.abs(np.gradient(np.unwrap(np.deg2rad(dir_deg)), dt))
        o_rate = np.abs(np.gradient(np.unwrap(np.deg2rad(o_deg)), dt)) if o_deg is not None else np.zeros(n)
    else:
        j = np.zeros(n)
        omega = np.zeros(n)
        o_rate = np.zeros(n)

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
        "omega": omega,
        "o_rate": o_rate,
        "step_dis": step_dis,
    }


def compute_gauntlet_metrics(x: np.ndarray, y: np.ndarray, v: np.ndarray) -> tuple[float, float, float, float]:
    """Compute Gauntlet mean speed, peak speed, middle-60% speed CV, and perpendicular path drift."""
    act = np.flatnonzero(v >= 1.0)
    if len(act) < 6:
        return float(np.mean(v)), float(np.quantile(v, 0.98)), 0.0, 0.0
    v_act = v[act]
    mean_v = float(np.mean(v_act))
    peak_v = float(np.quantile(v_act, 0.98))

    i0 = int(0.2 * len(act))
    i1 = max(i0 + 3, int(0.8 * len(act)))
    mid_idx = act[i0:i1]
    v_mid = v[mid_idx]
    speed_cv = float(np.std(v_mid) / max(float(np.mean(v_mid)), 0.5))

    p_start = np.array([x[act[i0]], y[act[i0]]])
    p_end = np.array([x[act[min(i1 - 1, len(act) - 1)]], y[act[min(i1 - 1, len(act) - 1)]]])
    vec = p_end - p_start
    norm = float(np.hypot(vec[0], vec[1]))
    if norm < 1.0:
        path_drift = 0.0
    else:
        pts = np.column_stack([x[mid_idx] - p_start[0], y[mid_idx] - p_start[1]])
        perp = np.abs(pts[:, 0] * vec[1] - pts[:, 1] * vec[0]) / norm
        path_drift = float(np.std(perp))
    return mean_v, peak_v, speed_cv, path_drift


def extract_wr_db_combine_kinematics(
    combine_tracking: pd.DataFrame,
) -> tuple[dict[str, Any], pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Stage A & B: Audit BALL years, geometry diagnostics, and WR/DB 10 Hz Combine kinematics."""
    ball_frames = combine_tracking[combine_tracking["entity_type"] == "BALL"]
    ball_by_year = (
        ball_frames.groupby("draft_year", dropna=False)
        .agg(
            n_ball_frames=("event_id", "size"),
            n_ball_events=("event_id", "nunique"),
            n_ball_players=("nfl_id", "nunique"),
        )
        .reset_index()
        .to_dict(orient="records")
    )

    pf = combine_tracking[combine_tracking["entity_type"] == "PLAYER"].copy()
    pf["drill_name"] = pf["drill_name"].replace(DRILL_NAME_MAP)
    pf = pf[pf["drill_type"].isin(["SKILL_DRILLS_WR", "SKILL_DRILLS_DB"])].copy()
    pf["ts"] = pd.to_datetime(pf["time"], errors="coerce")
    pf = pf.sort_values(["drill_type", "drill_name", "event_id", "ts"]).reset_index(drop=True)

    ev_codes, _ = pd.factorize(pf["drill_type"].astype(str) + "|" + pf["drill_name"].astype(str) + "|" + pf["event_id"].astype(str))
    starts = np.flatnonzero(np.concatenate(([True], ev_codes[1:] != ev_codes[:-1])))
    ends = np.concatenate((starts[1:], [len(pf)]))

    x_all = pf["x"].to_numpy(dtype=np.float64)
    y_all = pf["y"].to_numpy(dtype=np.float64)
    dir_all = pf["dir"].to_numpy(dtype=np.float64)
    dis_all = pf["dis"].to_numpy(dtype=np.float64)
    dtypes = pf["drill_type"].to_numpy()
    dnames = pf["drill_name"].to_numpy()
    ev_ids = pf["event_id"].to_numpy()
    nfl_ids = pf["nfl_id"].to_numpy(dtype=np.int64)

    geom_rows = []
    wr_break_rows, wr_vert_rows, wr_gaunt_rows = [], [], []
    db_ev_rows = []

    for st, en in zip(starts, ends):
        dtype = str(dtypes[st])
        dname = str(dnames[st])
        ev_id = str(ev_ids[st])
        nfl_id = int(nfl_ids[st])
        x = x_all[st:en]
        y = y_all[st:en]
        dir_deg = dir_all[st:en]
        dis = dis_all[st:en]
        n = len(x)
        if n < 5:
            continue

        kin = compute_kinematics_arrays(x, y, dir_deg, dt=0.1, max_window=7)
        v = kin["v"]
        a_t = kin["a_t"]
        a_c = kin["a_c"]
        bend_power = kin["bend_power"]
        kappa = kin["kappa"]
        j = kin["j"]
        omega = kin["omega"]

        peak_v = float(np.quantile(v, 0.98))
        geom_rows.append(
            {
                "drill_type": dtype,
                "drill_name": dname,
                "event_id": ev_id,
                "nfl_id": nfl_id,
                "x_range": float(np.max(x) - np.min(x)),
                "y_range": float(np.max(y) - np.min(y)),
                "total_distance": float(np.sum(dis)),
                "peak_speed": peak_v,
                "duration_sec": float((n - 1) * 0.1),
            }
        )

        onset_arr = np.flatnonzero(v >= 0.5)
        onset = int(onset_arr[0]) if len(onset_arr) else 0
        w1s_end = min(n, onset + 11)
        first_1s_dist = float(np.sum(kin["step_dis"][onset:w1s_end]))
        active_mask = v >= 1.0
        active_dur = float(np.sum(active_mask) * 0.1)
        v15_mask = v >= 1.5
        v2_mask = v >= 2.0

        if dtype == "SKILL_DRILLS_WR":
            if dname in WR_BREAK_DRILLS:
                post_onset_lo = min(n - 1, onset + 5)
                peak_decel = float(-np.min(a_t[post_onset_lo:])) if post_onset_lo < n else float(-np.min(a_t))
                peak_ac = float(np.quantile(a_c[v2_mask], 0.95)) if np.any(v2_mask) else float(np.quantile(a_c, 0.95))
                peak_bp = float(np.quantile(bend_power[v2_mask], 0.95)) if np.any(v2_mask) else float(np.quantile(bend_power, 0.95))

                lo = min(n - 2, onset + 10)
                hi = max(lo + 1, n - 5)
                win_slice = np.arange(lo, hi)
                cand = win_slice[v[win_slice] >= 2.0]
                if len(cand) > 0:
                    score = a_c[cand] + 0.5 * np.maximum(-a_t[cand], 0.0)
                    t_brk = int(cand[int(np.argmax(score))])
                else:
                    t_brk = int(win_slice[int(np.argmax(a_c[win_slice]))])

                min_at_cand = np.arange(lo, hi)
                idx_min_at = int(min_at_cand[int(np.argmin(a_t[min_at_cand]))])
                re_lo = min(n - 1, idx_min_at + 1)
                re_hi = min(n, idx_min_at + 15)
                reaccel = float(max(0.0, np.max(a_t[re_lo:re_hi]))) if re_hi > re_lo else 0.0

                brk_lo = max(0, t_brk - 3)
                brk_hi = min(n, t_brk + 4)
                speed_ret = float(np.min(v[brk_lo:brk_hi]) / max(peak_v, 1.0))

                peak_jerk = float(np.quantile(j[v15_mask], 0.95)) if np.any(v15_mask) else float(np.quantile(j, 0.95))
                peak_omega = float(np.quantile(omega[v15_mask], 0.95)) if np.any(v15_mask) else float(np.quantile(omega, 0.95))

                wr_break_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "drill_name": dname,
                        "peak_decel": peak_decel,
                        "peak_ac": peak_ac,
                        "peak_bend_power": peak_bp,
                        "reaccel": reaccel,
                        "speed_ret": speed_ret,
                        "peak_jerk": peak_jerk,
                        "peak_omega": peak_omega,
                        "stem_speed": peak_v,
                        "first_1s_dist": first_1s_dist,
                        "active_duration": active_dur,
                    }
                )
            elif dname in WR_VERT_DRILLS:
                wr_vert_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "wr_vert_peak_speed": peak_v,
                        "wr_vert_first_1s_dist": first_1s_dist,
                    }
                )
            elif dname == "GAUNTLET_DRILL":
                gm, gp, gcv, gdrift = compute_gauntlet_metrics(x, y, v)
                wr_gaunt_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "gaunt_mean_speed": gm,
                        "gaunt_peak_speed": gp,
                        "gaunt_speed_cv": gcv,
                        "gaunt_path_drift": gdrift,
                    }
                )

        elif dtype == "SKILL_DRILLS_DB":
            post_onset_lo = min(n - 1, onset + 5)
            peak_decel = float(-np.min(a_t[post_onset_lo:])) if post_onset_lo < n else float(-np.min(a_t))
            peak_ac = float(np.quantile(a_c[v2_mask], 0.95)) if np.any(v2_mask) else float(np.quantile(a_c, 0.95))
            peak_bp = float(np.quantile(bend_power[v2_mask], 0.95)) if np.any(v2_mask) else float(np.quantile(bend_power, 0.95))
            peak_jerk = float(np.quantile(j[v15_mask], 0.95)) if np.any(v15_mask) else float(np.quantile(j, 0.95))
            peak_omega = float(np.quantile(omega[v15_mask], 0.95)) if np.any(v15_mask) else float(np.quantile(omega, 0.95))

            lo = min(n - 2, onset + 5)
            hi = max(lo + 1, n - 3)
            idx_min_at = int(lo + np.argmin(a_t[lo:hi]))
            re_lo = min(n - 1, idx_min_at + 1)
            re_hi = min(n, idx_min_at + 15)
            reaccel = float(max(0.0, np.max(a_t[re_lo:re_hi]))) if re_hi > re_lo else 0.0
            v_act_mean = float(np.mean(v[active_mask])) if np.any(active_mask) else float(np.mean(v))

            if dname == "GAUNTLET_DRILL":
                gm, gp, gcv, gdrift = compute_gauntlet_metrics(x, y, v)
                db_ev_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "drill_name": dname,
                        "db_gaunt_mean_speed": gm,
                        "db_gaunt_speed_cv": gcv,
                        "db_gaunt_path_drift": gdrift,
                    }
                )
            elif dname == "BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION":
                db_ev_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "drill_name": dname,
                        "bp45_peak_speed": peak_v,
                        "bp45_peak_decel": peak_decel,
                        "bp45_peak_ac": peak_ac,
                        "bp45_peak_bend_power": peak_bp,
                        "bp45_reaccel": reaccel,
                        "bp45_peak_jerk": peak_jerk,
                        "bp45_peak_omega": peak_omega,
                        "bp45_active_duration": active_dur,
                    }
                )
            elif dname == "BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL":
                db_ev_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "drill_name": dname,
                        "bp90_peak_speed": peak_v,
                        "bp90_peak_decel": peak_decel,
                        "bp90_peak_ac": peak_ac,
                        "bp90_reaccel": reaccel,
                        "bp90_peak_jerk": peak_jerk,
                        "bp90_peak_omega": peak_omega,
                        "bp90_active_duration": active_dur,
                    }
                )
            elif dname == "BOX_DRILL":
                db_ev_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "drill_name": dname,
                        "box_mean_speed": v_act_mean,
                        "box_peak_ac": peak_ac,
                        "box_peak_decel": peak_decel,
                        "box_peak_jerk": peak_jerk,
                        "box_active_duration": active_dur,
                    }
                )
            elif dname == "W_DRILL":
                db_ev_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "drill_name": dname,
                        "w_mean_speed": v_act_mean,
                        "w_peak_ac": peak_ac,
                        "w_peak_decel": peak_decel,
                        "w_peak_jerk": peak_jerk,
                        "w_active_duration": active_dur,
                    }
                )
            if dname in DB_TRANSITION_DRILLS:
                db_ev_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "drill_name": "DB_POOL",
                        "db_pool_peak_decel": peak_decel,
                        "db_pool_peak_ac": peak_ac,
                        "db_pool_peak_jerk": peak_jerk,
                        "db_pool_peak_speed": peak_v,
                    }
                )

    geom_df = pd.DataFrame(geom_rows)
    geom_summary = (
        geom_df.groupby(["drill_type", "drill_name"], dropna=False)
        .agg(
            n_players=("nfl_id", "nunique"),
            n_events=("event_id", "nunique"),
            median_x_range=("x_range", "median"),
            median_y_range=("y_range", "median"),
            median_total_distance=("total_distance", "median"),
            median_peak_speed=("peak_speed", "median"),
            median_duration_sec=("duration_sec", "median"),
        )
        .reset_index()
        .sort_values(["drill_type", "n_players"], ascending=[True, False])
    )

    # Aggregate WR features
    wr_brk_df = pd.DataFrame(wr_break_rows)
    wr_brk_agg = (
        wr_brk_df.groupby("nfl_id", as_index=False)
        .agg(
            wr_brk_n_reps=("drill_name", "size"),
            wr_brk_peak_decel=("peak_decel", "mean"),
            wr_brk_peak_ac=("peak_ac", "mean"),
            wr_brk_peak_bend_power=("peak_bend_power", "mean"),
            wr_brk_reaccel=("reaccel", "mean"),
            wr_brk_speed_ret=("speed_ret", "mean"),
            wr_brk_peak_jerk=("peak_jerk", "mean"),
            wr_brk_peak_omega=("peak_omega", "mean"),
            wr_brk_stem_speed=("stem_speed", "mean"),
            wr_brk_first_1s_dist=("first_1s_dist", "mean"),
        )
    )
    wr_stop_agg = (
        wr_brk_df[wr_brk_df["drill_name"].isin(WR_HARD_STOP_DRILLS)]
        .groupby("nfl_id", as_index=False)
        .agg(wr_stop_peak_decel=("peak_decel", "mean"), wr_stop_reaccel=("reaccel", "mean"))
    )
    wr_cut_agg = (
        wr_brk_df[wr_brk_df["drill_name"].isin(WR_SHARP_CUT_DRILLS)]
        .groupby("nfl_id", as_index=False)
        .agg(
            wr_cut_peak_ac=("peak_ac", "mean"),
            wr_cut_speed_ret=("speed_ret", "mean"),
            wr_cut_peak_bend_power=("peak_bend_power", "mean"),
        )
    )
    wr_vert_agg = pd.DataFrame(wr_vert_rows).groupby("nfl_id", as_index=False).mean()
    wr_gaunt_agg = pd.DataFrame(wr_gaunt_rows).groupby("nfl_id", as_index=False).mean()

    wr_combine = (
        wr_brk_agg.merge(wr_stop_agg, on="nfl_id", how="outer")
        .merge(wr_cut_agg, on="nfl_id", how="outer")
        .merge(wr_vert_agg, on="nfl_id", how="outer")
        .merge(wr_gaunt_agg, on="nfl_id", how="outer")
    )

    # Aggregate DB features
    db_ev_df = pd.DataFrame(db_ev_rows)
    db_feat_cols = [c for c in db_ev_df.columns if c not in ("nfl_id", "drill_name")]
    db_combine = db_ev_df.groupby("nfl_id", as_index=False)[db_feat_cols].mean()

    meta = {"ball_by_year": ball_by_year}
    return meta, geom_summary, wr_combine, db_combine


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
        work[c] = pd.to_numeric(work[c], errors="coerce").fillna(work[c].median())

    enc = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    X_cat = enc.fit_transform(work[cat_cols])
    X_num = StandardScaler().fit_transform(work[num_cols]) if num_cols else np.empty((len(work), 0))
    X = np.hstack([X_cat, X_num])
    y = work[target_col].to_numpy(dtype=np.float64)
    model = Ridge(alpha=alpha)
    model.fit(X, y)
    pred = model.predict(X)
    return pd.Series(y - pred, index=df.index)


def build_wr_db_outcomes(
    players: pd.DataFrame,
    combine_results: pd.DataFrame,
    career: pd.DataFrame,
    games: pd.DataFrame,
    player_play: pd.DataFrame,
) -> tuple[dict[str, Any], pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Stage C: Context-adjusted regular-season NFL outcomes for WR and DB."""
    pp = player_play.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left")
    pp = pp.merge(players[["nfl_id", "nfl_position", "draft_year", "draft_overall_pick"]], on="nfl_id", how="left")
    pp = pp.merge(combine_results[["nfl_id", "combine_position"]], on="nfl_id", how="left")

    reg_valid = pp[(pp["season_type"] == "REG") & (pp["play_nullified_by_penalty"] != "Y")].copy()
    reg_valid["down_str"] = reg_valid["down"].fillna(-1).astype(int).astype(str)
    reg_valid["season_str"] = reg_valid["season"].astype(str)
    reg_valid["motion_str"] = np.where(reg_valid["in_motion_at_ball_snap"] == True, "True", "False")

    # --- Angle 3: WR ---
    wr_plays = reg_valid[(reg_valid["combine_position"] == "WR") & (reg_valid["route_ran"].notna())].copy()
    wr_plays["is_target"] = (wr_plays["target"] == True).astype(float)
    wr_plays["is_break_route"] = wr_plays["route_ran"].isin(WR_NFL_BREAK_ROUTES)
    wr_plays["is_man"] = wr_plays["team_coverage_man_zone"] == "MAN_COVERAGE"
    wr_plays["yac_oe_play"] = wr_plays["yards_after_catch"] - wr_plays["expected_yards_after_catch"]

    wr_tprr_cat = ["route_ran", "team_coverage_man_zone", "motion_str", "offense_formation", "down_str", "season_str"]
    wr_plays["tprr_oe"] = residualize_context(wr_plays, "is_target", wr_tprr_cat, ["cushion", "yards_to_go"], alpha=10.0)

    wr_sep_plays = wr_plays[wr_plays["separation_at_pass_forward"].notna()].copy()
    wr_sep_plays["sep"] = wr_sep_plays["separation_at_pass_forward"].astype(float)
    wr_sep_cat = [
        "route_ran",
        "team_coverage_man_zone",
        "team_coverage_type",
        "motion_str",
        "offense_formation",
        "down_str",
        "season_str",
    ]
    wr_sep_plays["sep_oe"] = residualize_context(wr_sep_plays, "sep", wr_sep_cat, ["cushion", "yards_to_go"], alpha=10.0)

    wr_route_agg = wr_plays.groupby("nfl_id", as_index=False).agg(
        n_routes=("play_id", "size"),
        tprr_raw=("is_target", "mean"),
        tprr_oe=("tprr_oe", "mean"),
    )
    wr_sep_agg = wr_sep_plays.groupby("nfl_id", as_index=False).agg(
        n_sep_plays=("play_id", "size"),
        sep_raw=("sep", "mean"),
        sep_oe_all=("sep_oe", "mean"),
    )
    wr_brk_agg = (
        wr_sep_plays[wr_sep_plays["is_break_route"]]
        .groupby("nfl_id", as_index=False)
        .agg(n_sep_break_plays=("play_id", "size"), sep_oe_breaks=("sep_oe", "mean"))
    )
    wr_man_agg = (
        wr_sep_plays[wr_sep_plays["is_man"]]
        .groupby("nfl_id", as_index=False)
        .agg(n_sep_man_plays=("play_id", "size"), sep_oe_man=("sep_oe", "mean"))
    )
    wr_yac_agg = (
        wr_plays[wr_plays["yac_oe_play"].notna()]
        .groupby("nfl_id", as_index=False)
        .agg(n_yac_plays=("play_id", "size"), yac_oe_mean=("yac_oe_play", "mean"))
    )

    wr_player = (
        wr_route_agg.merge(wr_sep_agg, on="nfl_id", how="outer")
        .merge(wr_brk_agg, on="nfl_id", how="left")
        .merge(wr_man_agg, on="nfl_id", how="left")
        .merge(wr_yac_agg, on="nfl_id", how="left")
    )
    wr_player["sep_oe_all_eb"] = wr_player["sep_oe_all"] * (wr_player["n_sep_plays"] / (wr_player["n_sep_plays"] + 50.0))
    wr_player["sep_oe_breaks_eb"] = wr_player["sep_oe_breaks"] * (wr_player["n_sep_break_plays"] / (wr_player["n_sep_break_plays"] + 30.0))
    wr_player["sep_oe_man_eb"] = wr_player["sep_oe_man"] * (wr_player["n_sep_man_plays"] / (wr_player["n_sep_man_plays"] + 25.0))
    wr_player["tprr_oe_eb"] = wr_player["tprr_oe"] * (wr_player["n_routes"] / (wr_player["n_routes"] + 50.0))

    # --- Angle 4: DB ---
    db_plays = reg_valid[(reg_valid["combine_position"] == "DB") & (reg_valid["coverage_assignment"].notna())].copy()
    db_plays["db_subpos"] = np.where(db_plays["nfl_position"] == "CB", "CB", "S")
    db_pos_counts = (
        db_plays[["nfl_id", "nfl_position", "db_subpos"]]
        .drop_duplicates()
        .groupby(["nfl_position", "db_subpos"])
        .size()
        .reset_index(name="n_players")
        .to_dict(orient="records")
    )

    db_plays["is_tackle"] = ((db_plays["tackle"] > 0) | (db_plays["assist"] > 0)).astype(float)
    db_plays["def_epa"] = -pd.to_numeric(db_plays["expected_points_added"], errors="coerce").fillna(0.0)

    db_cat = [
        "coverage_assignment_at_snap",
        "lined_up_position",
        "team_coverage_man_zone",
        "team_coverage_type",
        "down_str",
        "offense_formation",
        "season_str",
    ]
    db_plays["tackle_oe"] = residualize_context(db_plays, "is_tackle", db_cat, ["yards_to_go"], alpha=10.0)
    db_plays["def_epa_oe"] = residualize_context(db_plays, "def_epa", db_cat, ["yards_to_go"], alpha=10.0)

    db_player = db_plays.groupby("nfl_id", as_index=False).agg(
        db_subpos=("db_subpos", "first"),
        n_cov_snaps=("play_id", "size"),
        tackle_rate_raw=("is_tackle", "mean"),
        tackle_oe=("tackle_oe", "mean"),
        def_epa_oe=("def_epa_oe", "mean"),
    )
    db_player = db_player.merge(
        players[["nfl_id", "draft_year"]].merge(career[["nfl_id", "career_defensive_snaps"]], on="nfl_id", how="left"),
        on="nfl_id",
        how="left",
    )
    seasons_elapsed = np.maximum(1, 2026 - db_player["draft_year"])
    db_player["log_def_snaps_per_season"] = np.log1p(db_player["career_defensive_snaps"].fillna(0.0) / seasons_elapsed)
    db_player["tackle_oe_eb"] = db_player["tackle_oe"] * (db_player["n_cov_snaps"] / (db_player["n_cov_snaps"] + 50.0))
    db_player["def_epa_oe_eb"] = db_player["def_epa_oe"] * (db_player["n_cov_snaps"] / (db_player["n_cov_snaps"] + 100.0))

    meta = {
        "wr_total_route_plays": int(len(wr_plays)),
        "wr_total_sep_plays": int(len(wr_sep_plays)),
        "wr_break_sep_plays": int(wr_sep_plays["is_break_route"].sum()),
        "wr_man_sep_plays": int(wr_sep_plays["is_man"].sum()),
        "db_total_cov_snaps": int(len(db_plays)),
        "db_pos_counts": db_pos_counts,
    }
    return meta, wr_plays, db_plays, wr_player, db_player


def extract_wr_db_game_kinematics(
    wr_plays: pd.DataFrame,
    db_plays: pd.DataFrame,
) -> tuple[dict[str, Any], pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Stage D: Extract in-game 10 Hz kinematics for WR route plays and DB coverage snaps."""
    wr_keys = wr_plays[["game_id", "play_id", "nfl_id", "play_direction", "is_break_route"]].drop_duplicates().copy()
    wr_keys["is_wr"] = True
    db_keys = db_plays[["game_id", "play_id", "nfl_id", "play_direction"]].drop_duplicates().copy()
    db_keys["is_db"] = True

    all_keys = wr_keys.merge(db_keys, on=["game_id", "play_id", "nfl_id", "play_direction"], how="outer")
    all_keys["is_wr"] = all_keys["is_wr"].eq(True)
    all_keys["is_db"] = all_keys["is_db"].eq(True)
    all_keys["is_break_route"] = all_keys["is_break_route"].eq(True)

    target_nfl_ids = set(all_keys["nfl_id"].astype(int).tolist())
    target_game_ids = set(all_keys["game_id"].astype(int).tolist())

    wr_rows: list[dict[str, Any]] = []
    db_rows: list[dict[str, Any]] = []
    wr_missing_snap, db_missing_snap = 0, 0
    wr_seen, db_seen = 0, 0

    for year in [2023, 2024, 2025]:
        t0 = time.time()
        path = DATA_DIR / f"game_tracking_{year}.csv"
        gt = read_csv_fast(
            path,
            usecols=["game_id", "play_id", "nfl_id", "time", "x", "y", "s", "a", "dis", "o", "dir", "event"],
        )
        gt = gt[gt["nfl_id"].isin(target_nfl_ids) & gt["game_id"].isin(target_game_ids)].copy()
        gt = gt.merge(all_keys, on=["game_id", "play_id", "nfl_id"], how="inner")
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
        is_wr_all = gt["is_wr"].to_numpy(dtype=bool)
        is_db_all = gt["is_db"].to_numpy(dtype=bool)
        is_brk_all = gt["is_break_route"].to_numpy(dtype=bool)

        for st, en in zip(starts, ends):
            is_wr = bool(is_wr_all[st])
            is_db = bool(is_db_all[st])
            evs = ev_all[st:en]
            snap_idx_arr = np.flatnonzero(evs == "ball_snap")
            if len(snap_idx_arr) == 0:
                if is_wr:
                    wr_missing_snap += 1
                    wr_seen += 1
                if is_db:
                    db_missing_snap += 1
                    db_seen += 1
                continue

            snap_i = int(snap_idx_arr[0])
            t_rel = ts_all[st:en] - ts_all[st + snap_i]
            post_ev = evs[snap_i + 1 :]
            end_rel_arr = np.flatnonzero(
                (post_ev == "pass_forward") | (post_ev == "pass_arrived") | (post_ev == "qb_sack")
            )
            t_end_event = float(t_rel[snap_i + 1 + int(end_rel_arr[0])]) if len(end_rel_arr) else 99.0

            x = x_all[st:en].copy()
            y = y_all[st:en].copy()
            o_deg = o_all[st:en].copy()
            dir_deg = dir_all[st:en].copy()
            if pdir_all[st] == "left":
                x = 120.0 - x
                y = 53.33 - y
                o_deg = (o_deg + 180.0) % 360.0
                dir_deg = (dir_deg + 180.0) % 360.0

            max_t = min(3.55, t_end_event + 0.05)
            win_mask = (t_rel >= -1e-6) & (t_rel <= max_t)
            if np.sum(win_mask) < 10:
                if is_wr:
                    wr_seen += 1
                if is_db:
                    db_seen += 1
                continue

            xw = x[win_mask]
            yw = y[win_mask]
            ow = o_deg[win_mask]
            dw = dir_deg[win_mask]
            tw = t_rel[win_mask]
            kin = compute_kinematics_arrays(xw, yw, dw, o_deg=ow, dt=0.1, max_window=5)

            gid = int(g_arr[st])
            pid = int(p_arr[st])
            nid = int(n_arr[st])
            v = kin["v"]
            a_t = kin["a_t"]
            a_c = kin["a_c"]
            bp = kin["bend_power"]
            j = kin["j"]

            m_1s = tw <= 1.0 + 1e-6
            m_post05 = tw >= 0.5 - 1e-6

            if is_wr:
                wr_seen += 1
                v2 = v >= 2.0
                p_dec = float(-np.min(a_t[m_post05])) if np.any(m_post05) else float(-np.min(a_t))
                p95_ac = float(np.quantile(a_c[v2], 0.95)) if np.any(v2) else float(np.quantile(a_c, 0.95))
                p95_bp = float(np.quantile(bp[v2], 0.95)) if np.any(v2) else float(np.quantile(bp, 0.95))
                odir = float(np.mean(np.cos(np.deg2rad(ow[v2] - dw[v2])))) if np.any(v2) else np.nan
                wr_rows.append(
                    {
                        "game_id": gid,
                        "play_id": pid,
                        "nfl_id": nid,
                        "is_break_route": bool(is_brk_all[st]),
                        "game_wr_first_1s_dist": float(np.sum(kin["step_dis"][m_1s])),
                        "game_wr_peak_speed": float(np.max(v)),
                        "game_wr_peak_decel": p_dec,
                        "game_wr_p95_ac": p95_ac,
                        "game_wr_p95_bend_power": p95_bp,
                        "game_wr_p95_jerk": float(np.quantile(j, 0.95)),
                        "game_wr_o_dir_cos": odir,
                    }
                )

            if is_db:
                db_seen += 1
                v15 = v >= 1.5
                p_dec = float(-np.min(a_t[m_post05])) if np.any(m_post05) else float(-np.min(a_t))
                odir = float(np.mean(np.cos(np.deg2rad(ow[v15] - dw[v15])))) if np.any(v15) else np.nan
                db_rows.append(
                    {
                        "game_id": gid,
                        "play_id": pid,
                        "nfl_id": nid,
                        "game_db_peak_speed": float(np.max(v)),
                        "game_db_p95_accel": float(np.quantile(kin["amag"], 0.95)),
                        "game_db_peak_decel": p_dec,
                        "game_db_p95_ac": float(np.quantile(a_c, 0.95)),
                        "game_db_p95_jerk": float(np.quantile(j, 0.95)),
                        "game_db_o_rate_p95": float(np.quantile(kin["o_rate"], 0.95)),
                        "game_db_o_dir_cos": odir,
                    }
                )
        print(f"    Processed game_tracking_{year}.csv in {time.time() - t0:.1f}s")

    wr_game_df = pd.DataFrame(wr_rows)
    db_game_df = pd.DataFrame(db_rows)

    wr_feat_cols = [c for c in wr_game_df.columns if c.startswith("game_wr_")]
    wr_all_agg = wr_game_df.groupby("nfl_id", as_index=False)[wr_feat_cols].mean()
    wr_brk_agg = wr_game_df[wr_game_df["is_break_route"]].groupby("nfl_id", as_index=False)[wr_feat_cols].mean()
    wr_brk_agg = wr_brk_agg.rename(columns={c: f"{c}_brk" for c in wr_feat_cols})
    wr_game_player = wr_all_agg.merge(wr_brk_agg, on="nfl_id", how="left")

    db_feat_cols = [c for c in db_game_df.columns if c.startswith("game_db_")]
    db_game_player = db_game_df.groupby("nfl_id", as_index=False)[db_feat_cols].mean()

    meta = {
        "wr_plays_matched_in_gt": wr_seen,
        "wr_plays_missing_ball_snap": wr_missing_snap,
        "wr_plays_extracted": int(len(wr_game_df)),
        "db_plays_matched_in_gt": db_seen,
        "db_plays_missing_ball_snap": db_missing_snap,
        "db_plays_extracted": int(len(db_game_df)),
    }
    return meta, wr_game_df, db_game_df, wr_game_player, db_game_player


def partial_pearson(x: np.ndarray, y: np.ndarray, controls: np.ndarray) -> tuple[float, float]:
    """Compute partial Pearson r and two-sided p-value controlling for linear covariates."""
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


def univariate_scan(
    df: pd.DataFrame,
    feature_cols: list[str],
    outcome_cols: list[str],
    control_cols: list[str],
) -> pd.DataFrame:
    """Compute Spearman r, Pearson r, and partial Pearson r across feature-outcome pairs."""
    rows = []
    for y_col in outcome_cols:
        for f_col in feature_cols:
            if f_col not in df.columns or y_col not in df.columns:
                continue
            need = list(dict.fromkeys([f_col, y_col] + control_cols))
            sub = df[need].dropna()
            n = len(sub)
            if n < 15 or sub[f_col].std() < 1e-12 or sub[y_col].std() < 1e-12:
                continue
            sr, sp = spearmanr(sub[f_col], sub[y_col])
            pr, pp = pearsonr(sub[f_col], sub[y_col])
            if control_cols:
                part_r, part_p = partial_pearson(
                    sub[f_col].to_numpy(dtype=np.float64),
                    sub[y_col].to_numpy(dtype=np.float64),
                    sub[control_cols].to_numpy(dtype=np.float64),
                )
            else:
                part_r, part_p = pr, pp
            rows.append(
                {
                    "outcome": y_col,
                    "feature": f_col,
                    "n": int(n),
                    "spearman_r": float(sr),
                    "spearman_p": float(sp),
                    "pearson_r": float(pr),
                    "pearson_p": float(pp),
                    "partial_r": float(part_r),
                    "partial_p": float(part_p),
                }
            )
    out = pd.DataFrame(rows)
    if not out.empty:
        out["abs_partial_r"] = out["partial_r"].abs()
        out = out.sort_values(["outcome", "abs_partial_r"], ascending=[True, False]).drop(columns=["abs_partial_r"]).reset_index(drop=True)
    return out


def eval_nested_cv(
    df: pd.DataFrame,
    target_col: str,
    anthro_cols: list[str],
    stopwatch_cols: list[str],
    draft_cols: list[str],
    trio_cols: list[str],
    all_track_cols: list[str],
    control_cols: list[str],
    use_loocv: bool = False,
) -> list[dict[str, Any]]:
    """Run strict out-of-sample CV comparing baseline models vs. tracking-augmented models."""
    req = list(dict.fromkeys([target_col] + anthro_cols + stopwatch_cols + draft_cols + trio_cols))
    sub = df.dropna(subset=req).reset_index(drop=True)
    if len(sub) < 20:
        return []

    y = sub[target_col].to_numpy(dtype=np.float64)
    if use_loocv:
        splits = list(LeaveOneOut().split(sub))
        cv_label = "LOOCV"
    else:
        rkf = RepeatedKFold(n_splits=5, n_repeats=10, random_state=42)
        splits = list(rkf.split(sub))
        cv_label = "5x10_RepeatedKFold"

    model_specs = {
        "M0_Anthro": anthro_cols,
        "M1_Stopwatch_NGS": anthro_cols + stopwatch_cols,
        "M2_Add_Draft": anthro_cols + stopwatch_cols + draft_cols,
        "M3_Track_Only_Trio": trio_cols,
        "M4_Track_Over_Stopwatch_Trio": anthro_cols + stopwatch_cols + trio_cols,
        "M5_Track_Over_Draft_Trio": anthro_cols + stopwatch_cols + draft_cols + trio_cols,
    }

    alphas = np.logspace(-1, 4, 30)
    results = []

    for mname, cols in model_specs.items():
        X = sub[cols].to_numpy(dtype=np.float64)
        y_true_all, y_pred_all = [], []
        for tr, te in splits:
            pipe = Pipeline([("scaler", StandardScaler()), ("ridge", RidgeCV(alphas=alphas))])
            pipe.fit(X[tr], y[tr])
            preds = pipe.predict(X[te])
            y_true_all.extend(y[te].tolist())
            y_pred_all.extend(preds.tolist())
        yt = np.asarray(y_true_all)
        yp = np.asarray(y_pred_all)
        r2 = float(r2_score(yt, yp))
        rmse = float(root_mean_squared_error(yt, yp))
        pr, pp = pearsonr(yt, yp) if np.std(yp) > 1e-12 else (0.0, 1.0)
        results.append(
            {
                "cv_scheme": cv_label,
                "n_players": int(len(sub)),
                "target": target_col,
                "model": mname,
                "oos_r2": round(r2, 4),
                "oos_rmse": round(rmse, 5),
                "oos_pearson_r": round(float(pr), 4),
                "oos_pearson_p": round(float(pp), 4),
            }
        )

    valid_track_cols = [c for c in all_track_cols if c in sub.columns and sub[c].notna().sum() >= int(0.85 * len(sub))]
    for base_label, base_cols in [
        ("M4b_Track_Over_Stopwatch_InnerSel3", anthro_cols + stopwatch_cols),
        ("M5b_Track_Over_Draft_InnerSel3", anthro_cols + stopwatch_cols + draft_cols),
    ]:
        y_true_all, y_pred_all = [], []
        sel_counts: dict[str, int] = {}
        for tr, te in splits:
            scored = []
            tr_df = sub.iloc[tr]
            for fc in valid_track_cols:
                need = list(dict.fromkeys([fc, target_col] + control_cols))
                tr_ok = tr_df[need].dropna()
                if len(tr_ok) < 15 or tr_ok[fc].std() < 1e-12:
                    continue
                r_val, _ = partial_pearson(
                    tr_ok[fc].to_numpy(dtype=np.float64),
                    tr_ok[target_col].to_numpy(dtype=np.float64),
                    tr_ok[control_cols].to_numpy(dtype=np.float64),
                )
                if not np.isnan(r_val):
                    scored.append((abs(r_val), fc))
            scored.sort(reverse=True)
            top3 = [fc for _, fc in scored[:3]]
            for fc in top3:
                sel_counts[fc] = sel_counts.get(fc, 0) + 1

            cols = base_cols + top3
            X_tr_df = sub.iloc[tr][cols].copy()
            X_te_df = sub.iloc[te][cols].copy()
            med = X_tr_df.median()
            X_tr = X_tr_df.fillna(med).to_numpy(dtype=np.float64)
            X_te = X_te_df.fillna(med).to_numpy(dtype=np.float64)
            pipe = Pipeline([("scaler", StandardScaler()), ("ridge", RidgeCV(alphas=alphas))])
            pipe.fit(X_tr, y[tr])
            preds = pipe.predict(X_te)
            y_true_all.extend(y[te].tolist())
            y_pred_all.extend(preds.tolist())

        yt = np.asarray(y_true_all)
        yp = np.asarray(y_pred_all)
        r2 = float(r2_score(yt, yp))
        rmse = float(root_mean_squared_error(yt, yp))
        pr, pp = pearsonr(yt, yp) if np.std(yp) > 1e-12 else (0.0, 1.0)
        top_chosen = ", ".join(f"{k}({v})" for k, v in sorted(sel_counts.items(), key=lambda kv: -kv[1])[:4])
        results.append(
            {
                "cv_scheme": cv_label,
                "n_players": int(len(sub)),
                "target": target_col,
                "model": base_label,
                "oos_r2": round(r2, 4),
                "oos_rmse": round(rmse, 5),
                "oos_pearson_r": round(float(pr), 4),
                "oos_pearson_p": round(float(pp), 4),
                "top_selected_features": top_chosen,
            }
        )

    return results


def build_wr_analysis(
    wr_master: pd.DataFrame,
    wr_combine_cols: list[str],
    wr_game_cols: list[str],
) -> dict[str, Any]:
    """Run statistical feasibility suite for Angle 3 (WR)."""
    baseline_cols = [
        "forty",
        "ten_yd_split",
        "three_cone",
        "short_shuttle",
        "vertical",
        "broad_jump",
        "combine_weight",
        "combine_height",
        "arm_length",
        "hand_size",
        "ngs_athleticism_score",
        "ngs_final_score",
        "log_draft_pick",
    ]
    all_scan_cols = baseline_cols + wr_combine_cols
    outcome_cols = [
        "sep_oe_all",
        "sep_oe_breaks",
        "sep_oe_man",
        "tprr_oe",
        "yac_oe_mean",
        "sep_oe_all_eb",
        "sep_oe_breaks_eb",
        "tprr_oe_eb",
    ]
    control_cols = ["combine_weight", "combine_height"]

    df_30 = wr_master[wr_master["n_sep_plays"] >= 30].copy()
    df_50 = wr_master[wr_master["n_sep_plays"] >= 50].copy()

    uni_30 = univariate_scan(df_30, all_scan_cols, outcome_cols, control_cols)
    uni_c2g = univariate_scan(df_30, wr_combine_cols + ["forty", "ten_yd_split", "three_cone"], wr_game_cols, control_cols)
    uni_g2n = univariate_scan(df_30, wr_game_cols, outcome_cols, control_cols)

    anthro_cols = ["combine_weight", "combine_height", "arm_length"]
    stopwatch_cols = ["forty", "ten_yd_split", "ngs_athleticism_score"]
    draft_cols = ["log_draft_pick"]

    cv_30_all = eval_nested_cv(
        df_30, "sep_oe_all", anthro_cols, stopwatch_cols, draft_cols, WR_PHYSICS_TRIO, wr_combine_cols, control_cols, use_loocv=False
    )
    cv_50_all = eval_nested_cv(
        df_50, "sep_oe_all", anthro_cols, stopwatch_cols, draft_cols, WR_PHYSICS_TRIO, wr_combine_cols, control_cols, use_loocv=False
    )
    cv_30_other = []
    for oc in ["sep_oe_breaks", "sep_oe_man", "tprr_oe", "yac_oe_mean", "sep_oe_all_eb", "tprr_oe_eb"]:
        cv_30_other.extend(
            eval_nested_cv(
                df_30, oc, anthro_cols, stopwatch_cols, draft_cols, WR_PHYSICS_TRIO, wr_combine_cols, control_cols, use_loocv=False
            )
        )

    opt_df = df_30[df_30["three_cone"].isna()].copy()
    opt_scan = univariate_scan(opt_df, wr_combine_cols + ["forty", "ngs_athleticism_score"], ["sep_oe_all", "sep_oe_breaks", "tprr_oe"], control_cols)

    return {
        "angle": "Angle 3: WR Route Running & Break Mechanics",
        "n_players_ge30": int(len(df_30)),
        "n_players_ge50": int(len(df_50)),
        "n_optout_3cone_ge30": int(len(opt_df)),
        "uni_sep_all_top18": uni_30[uni_30["outcome"] == "sep_oe_all"].head(18).to_dict(orient="records"),
        "uni_sep_breaks_top15": uni_30[uni_30["outcome"] == "sep_oe_breaks"].head(15).to_dict(orient="records"),
        "uni_sep_man_top15": uni_30[uni_30["outcome"] == "sep_oe_man"].head(15).to_dict(orient="records"),
        "uni_tprr_top15": uni_30[uni_30["outcome"] == "tprr_oe"].head(15).to_dict(orient="records"),
        "uni_yac_top12": uni_30[uni_30["outcome"] == "yac_oe_mean"].head(12).to_dict(orient="records"),
        "combine_to_game_top15": (
            uni_c2g.assign(abs_r=uni_c2g["partial_r"].abs()).sort_values("abs_r", ascending=False).drop(columns=["abs_r"]).head(15).to_dict(orient="records")
        ),
        "game_to_nfl_top15": (
            uni_g2n.assign(abs_r=uni_g2n["partial_r"].abs()).sort_values("abs_r", ascending=False).drop(columns=["abs_r"]).head(15).to_dict(orient="records")
        ),
        "cv_ge30_sep_all": cv_30_all,
        "cv_ge50_sep_all": cv_50_all,
        "cv_ge30_secondary": cv_30_other,
        "optout_3cone_top12": opt_scan.sort_values("partial_p").head(12).to_dict(orient="records") if not opt_scan.empty else [],
    }


def build_db_analysis(
    db_master: pd.DataFrame,
    db_combine_cols: list[str],
    db_game_cols: list[str],
) -> dict[str, Any]:
    """Run statistical feasibility suite for Angle 4 (DB)."""
    baseline_cols = [
        "forty",
        "ten_yd_split",
        "three_cone",
        "short_shuttle",
        "vertical",
        "broad_jump",
        "combine_weight",
        "combine_height",
        "arm_length",
        "hand_size",
        "ngs_athleticism_score",
        "ngs_final_score",
        "log_draft_pick",
    ]
    all_scan_cols = baseline_cols + db_combine_cols
    outcome_cols = ["tackle_oe", "def_epa_oe", "tackle_oe_eb", "log_def_snaps_per_season"]

    df_30 = db_master[db_master["n_cov_snaps"] >= 30].copy()
    df_50 = db_master[db_master["n_cov_snaps"] >= 50].copy()
    df_30["is_cb"] = (df_30["db_subpos"] == "CB").astype(float)
    df_50["is_cb"] = (df_50["db_subpos"] == "CB").astype(float)
    control_cols = ["combine_weight", "combine_height", "is_cb"]

    uni_30 = univariate_scan(df_30, all_scan_cols, outcome_cols, control_cols)
    uni_c2g = univariate_scan(df_30, db_combine_cols + ["forty", "ten_yd_split", "three_cone"], db_game_cols, control_cols)
    uni_g2n = univariate_scan(df_30, db_game_cols, outcome_cols, control_cols)

    anthro_cols = ["combine_weight", "combine_height", "arm_length", "is_cb"]
    stopwatch_cols = ["forty", "ten_yd_split", "ngs_athleticism_score"]
    draft_cols = ["log_draft_pick"]

    cv_30_tackle = eval_nested_cv(
        df_30, "tackle_oe", anthro_cols, stopwatch_cols, draft_cols, DB_PHYSICS_TRIO, db_combine_cols, control_cols, use_loocv=False
    )
    cv_50_tackle = eval_nested_cv(
        df_50, "tackle_oe", anthro_cols, stopwatch_cols, draft_cols, DB_PHYSICS_TRIO, db_combine_cols, control_cols, use_loocv=False
    )
    cv_30_other = []
    for oc in ["def_epa_oe", "tackle_oe_eb", "log_def_snaps_per_season"]:
        cv_30_other.extend(
            eval_nested_cv(
                df_30, oc, anthro_cols, stopwatch_cols, draft_cols, DB_PHYSICS_TRIO, db_combine_cols, control_cols, use_loocv=False
            )
        )

    subpos_scans = {}
    subpos_cv = {}
    for sp in ["CB", "S"]:
        sub_sp = df_30[df_30["db_subpos"] == sp].copy()
        if len(sub_sp) >= 15:
            subpos_scans[sp] = univariate_scan(sub_sp, all_scan_cols, ["tackle_oe", "def_epa_oe"], ["combine_weight", "combine_height"]).head(12).to_dict(orient="records")
            subpos_cv[sp] = eval_nested_cv(
                sub_sp,
                "tackle_oe",
                ["combine_weight", "combine_height", "arm_length"],
                stopwatch_cols,
                draft_cols,
                DB_PHYSICS_TRIO,
                db_combine_cols,
                ["combine_weight", "combine_height"],
                use_loocv=True,
            )
        else:
            subpos_scans[sp] = []
            subpos_cv[sp] = []

    opt_df = df_30[df_30["three_cone"].isna()].copy()
    opt_scan = univariate_scan(opt_df, db_combine_cols + ["forty", "ngs_athleticism_score"], ["tackle_oe", "def_epa_oe", "log_def_snaps_per_season"], control_cols)

    return {
        "angle": "Angle 4: DB Coverage & Backpedal Transitions",
        "n_players_ge30": int(len(df_30)),
        "n_players_ge50": int(len(df_50)),
        "n_optout_3cone_ge30": int(len(opt_df)),
        "uni_tackle_top18": uni_30[uni_30["outcome"] == "tackle_oe"].head(18).to_dict(orient="records"),
        "uni_def_epa_top15": uni_30[uni_30["outcome"] == "def_epa_oe"].head(15).to_dict(orient="records"),
        "uni_snaps_top15": uni_30[uni_30["outcome"] == "log_def_snaps_per_season"].head(15).to_dict(orient="records"),
        "combine_to_game_top15": (
            uni_c2g.assign(abs_r=uni_c2g["partial_r"].abs()).sort_values("abs_r", ascending=False).drop(columns=["abs_r"]).head(15).to_dict(orient="records")
        ),
        "game_to_nfl_top15": (
            uni_g2n.assign(abs_r=uni_g2n["partial_r"].abs()).sort_values("abs_r", ascending=False).drop(columns=["abs_r"]).head(15).to_dict(orient="records")
        ),
        "cv_ge30_tackle": cv_30_tackle,
        "cv_ge50_tackle": cv_50_tackle,
        "cv_ge30_secondary": cv_30_other,
        "subpos_top12": subpos_scans,
        "subpos_cv": subpos_cv,
        "optout_3cone_top12": opt_scan.sort_values("partial_p").head(12).to_dict(orient="records") if not opt_scan.empty else [],
    }


def build_markdown(payload: dict[str, Any]) -> str:
    """Format WR & DB feasibility probe results into clean Markdown with zero em/en dashes."""
    lines: list[str] = [
        "# Phase 2B Multi-Angle Feasibility Probe: WR vs. DB",
        "",
        "## 1. BALL Tracking Coverage by Draft Year",
        md_table(pd.DataFrame(payload["combine_meta"]["ball_by_year"]), float_fmt=".0f"),
        "",
        "## 2. Combine Drill Geometry Diagnostics (WR & DB, Normalized Names)",
        md_table(pd.DataFrame(payload["geom_summary"]), float_fmt=".2f"),
        "",
        "## 3. Regular-Season Outcome & Game-Tracking Coverage",
        f"- **WR**: {payload['outcome_meta']['wr_total_route_plays']:,} route plays | {payload['outcome_meta']['wr_total_sep_plays']:,} separation plays "
        f"({payload['outcome_meta']['wr_break_sep_plays']:,} break routes, {payload['outcome_meta']['wr_man_sep_plays']:,} man coverage)",
        f"- **WR in `game_tracking`**: Matched: {payload['gt_meta']['wr_plays_matched_in_gt']:,} | Missing `ball_snap`: {payload['gt_meta']['wr_plays_missing_ball_snap']:,} | Extracted: {payload['gt_meta']['wr_plays_extracted']:,}",
        f"- **DB**: {payload['outcome_meta']['db_total_cov_snaps']:,} coverage snaps | Sub-positions: `{payload['outcome_meta']['db_pos_counts']}`",
        f"- **DB in `game_tracking`**: Matched: {payload['gt_meta']['db_plays_matched_in_gt']:,} | Missing `ball_snap`: {payload['gt_meta']['db_plays_missing_ball_snap']:,} | Extracted: {payload['gt_meta']['db_plays_extracted']:,}",
        "",
    ]

    wr = payload["wr_angle"]
    lines.extend(
        [
            f"## 4. {wr['angle']}",
            f"- Players `>=30` sep plays: **{wr['n_players_ge30']}** | `>=50` sep plays: **{wr['n_players_ge50']}** | 3-Cone opt-outs (`>=30`): **{wr['n_optout_3cone_ge30']}**",
            "",
            "### WR Top Univariate Correlations vs. `sep_oe_all` (Controlling for Weight & Height)",
            md_table(pd.DataFrame(wr["uni_sep_all_top18"]), float_fmt=".3f"),
            "",
            "### WR Top Univariate Correlations vs. `sep_oe_breaks`",
            md_table(pd.DataFrame(wr["uni_sep_breaks_top15"]), float_fmt=".3f"),
            "",
            "### WR Top Univariate Correlations vs. `sep_oe_man`",
            md_table(pd.DataFrame(wr["uni_sep_man_top15"]), float_fmt=".3f"),
            "",
            "### WR Top Univariate Correlations vs. `tprr_oe`",
            md_table(pd.DataFrame(wr["uni_tprr_top15"]), float_fmt=".3f"),
            "",
            "### WR Top Univariate Correlations vs. `yac_oe_mean`",
            md_table(pd.DataFrame(wr["uni_yac_top12"]), float_fmt=".3f"),
            "",
            "### WR Combine -> Game 10 Hz Translation (Top 15 by |partial_r|)",
            md_table(pd.DataFrame(wr["combine_to_game_top15"]), float_fmt=".3f"),
            "",
            "### WR Game 10 Hz -> NFL Outcomes (Top 15 by |partial_r|)",
            md_table(pd.DataFrame(wr["game_to_nfl_top15"]), float_fmt=".3f"),
            "",
            "### WR Out-of-Sample CV (`>=30` Sep Plays, `sep_oe_all`)",
            md_table(pd.DataFrame(wr["cv_ge30_sep_all"]), float_fmt=".4f"),
            "",
            "### WR Out-of-Sample CV (`>=50` Sep Plays, `sep_oe_all`)",
            md_table(pd.DataFrame(wr["cv_ge50_sep_all"]), float_fmt=".4f"),
            "",
            "### WR Out-of-Sample CV (`>=30` Sep Plays, Secondary Outcomes)",
            md_table(pd.DataFrame(wr["cv_ge30_secondary"]), float_fmt=".4f"),
            "",
            "### WR 3-Cone Opt-Out Subgroup (`three_cone` is null)",
            md_table(pd.DataFrame(wr["optout_3cone_top12"]), float_fmt=".3f"),
            "",
        ]
    )

    db = payload["db_angle"]
    lines.extend(
        [
            f"## 5. {db['angle']}",
            f"- Players `>=30` cov snaps: **{db['n_players_ge30']}** | `>=50` cov snaps: **{db['n_players_ge50']}** | 3-Cone opt-outs (`>=30`): **{db['n_optout_3cone_ge30']}**",
            "",
            "### DB Top Univariate Correlations vs. `tackle_oe` (Controlling for Weight, Height, CB/S)",
            md_table(pd.DataFrame(db["uni_tackle_top18"]), float_fmt=".3f"),
            "",
            "### DB Top Univariate Correlations vs. `def_epa_oe`",
            md_table(pd.DataFrame(db["uni_def_epa_top15"]), float_fmt=".3f"),
            "",
            "### DB Top Univariate Correlations vs. `log_def_snaps_per_season`",
            md_table(pd.DataFrame(db["uni_snaps_top15"]), float_fmt=".3f"),
            "",
            "### DB Combine -> Game 10 Hz Translation (Top 15 by |partial_r|)",
            md_table(pd.DataFrame(db["combine_to_game_top15"]), float_fmt=".3f"),
            "",
            "### DB Game 10 Hz -> NFL Outcomes (Top 15 by |partial_r|)",
            md_table(pd.DataFrame(db["game_to_nfl_top15"]), float_fmt=".3f"),
            "",
            "### DB Out-of-Sample CV (`>=30` Cov Snaps, `tackle_oe`)",
            md_table(pd.DataFrame(db["cv_ge30_tackle"]), float_fmt=".4f"),
            "",
            "### DB Out-of-Sample CV (`>=50` Cov Snaps, `tackle_oe`)",
            md_table(pd.DataFrame(db["cv_ge50_tackle"]), float_fmt=".4f"),
            "",
            "### DB Out-of-Sample CV (`>=30` Cov Snaps, Secondary Outcomes)",
            md_table(pd.DataFrame(db["cv_ge30_secondary"]), float_fmt=".4f"),
            "",
            "### DB 3-Cone Opt-Out Subgroup (`three_cone` is null)",
            md_table(pd.DataFrame(db["optout_3cone_top12"]), float_fmt=".3f"),
            "",
        ]
    )
    for sp, rows in db["subpos_top12"].items():
        if rows:
            lines.append(f"### DB Sub-Position `{sp}`: Top Univariate Correlations")
            lines.append(md_table(pd.DataFrame(rows), float_fmt=".3f"))
            lines.append("")
    for sp, rows in db["subpos_cv"].items():
        if rows:
            lines.append(f"### DB Sub-Position `{sp}`: LOOCV Benchmark (`tackle_oe`)")
            lines.append(md_table(pd.DataFrame(rows), float_fmt=".4f"))
            lines.append("")

    return "\n".join(lines).replace("\u2014", "-").replace("\u2013", "-")


def main() -> None:
    t0 = time.time()
    PROC_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/5] Loading core tables...")
    players = read_csv_fast(DATA_DIR / "players.csv")
    combine_results = read_csv_fast(DATA_DIR / "combine_results.csv")
    career = read_csv_fast(DATA_DIR / "player_career_successes.csv")
    games = read_csv_fast(DATA_DIR / "games.csv")
    player_play = read_csv_fast(DATA_DIR / "player_play.csv")
    combine_tracking = read_csv_fast(DATA_DIR / "combine_tracking.csv")

    print("[2/5] Extracting 10 Hz Savitzky-Golay Combine kinematics (WR & DB)...")
    combine_meta, geom_summary, wr_combine, db_combine = extract_wr_db_combine_kinematics(combine_tracking)
    wr_combine.to_parquet(PROC_DIR / "wr_combine_features.parquet", index=False)
    db_combine.to_parquet(PROC_DIR / "db_combine_features.parquet", index=False)

    print("[3/5] Computing context-adjusted regular-season NFL outcomes (WR & DB)...")
    outcome_meta, wr_plays, db_plays, wr_player, db_player = build_wr_db_outcomes(
        players, combine_results, career, games, player_play
    )

    print("[4/5] Extracting in-game 10 Hz kinematics across 2023-2025 (WR & DB)...")
    gt_meta, wr_game_df, db_game_df, wr_game_player, db_game_player = extract_wr_db_game_kinematics(wr_plays, db_plays)
    wr_game_df.to_parquet(PROC_DIR / "wr_game_kinematics.parquet", index=False)
    db_game_df.to_parquet(PROC_DIR / "db_game_kinematics.parquet", index=False)

    print("[5/5] Running statistical feasibility & OOS CV (WR & DB)...")
    base_player = players[["nfl_id", "nfl_position", "draft_overall_pick"]].merge(
        combine_results, on="nfl_id", how="inner"
    )
    base_player["log_draft_pick"] = np.log1p(base_player["draft_overall_pick"].fillna(270.0))

    wr_master = (
        base_player[base_player["combine_position"] == "WR"]
        .merge(wr_combine, on="nfl_id", how="inner")
        .merge(wr_player, on="nfl_id", how="inner")
        .merge(wr_game_player, on="nfl_id", how="left")
    )
    db_master = (
        base_player[base_player["combine_position"] == "DB"]
        .merge(db_combine, on="nfl_id", how="inner")
        .merge(db_player, on="nfl_id", how="inner")
        .merge(db_game_player, on="nfl_id", how="left")
    )

    wr_combine_cols = [c for c in wr_combine.columns if c not in ("nfl_id", "wr_brk_n_reps")]
    db_combine_cols = [c for c in db_combine.columns if c != "nfl_id"]
    wr_game_cols = [c for c in wr_game_player.columns if c != "nfl_id"]
    db_game_cols = [c for c in db_game_player.columns if c != "nfl_id"]

    wr_analysis = build_wr_analysis(wr_master, wr_combine_cols, wr_game_cols)
    db_analysis = build_db_analysis(db_master, db_combine_cols, db_game_cols)

    payload = {
        "combine_meta": combine_meta,
        "geom_summary": geom_summary.to_dict(orient="records"),
        "outcome_meta": outcome_meta,
        "gt_meta": gt_meta,
        "wr_angle": wr_analysis,
        "db_angle": db_analysis,
    }

    json_path = REPORTS_DIR / "phase2b_feasibility_probe_wr_db.json"
    md_path = REPORTS_DIR / "phase2b_feasibility_probe_wr_db.md"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(to_native(payload), f, indent=2)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(build_markdown(payload))

    print(f"\n=== WR/DB PROBE COMPLETE in {time.time() - t0:.1f}s ===")
    print("BALL BY YEAR:", combine_meta["ball_by_year"])
    print("\nWR OOS CV (sep_oe_all, >=30 sep plays):")
    print(pd.DataFrame(wr_analysis["cv_ge30_sep_all"]).to_string(index=False))
    print("\nWR OOS CV (secondary, >=30 sep plays):")
    print(pd.DataFrame(wr_analysis["cv_ge30_secondary"]).to_string(index=False))
    print("\nDB OOS CV (tackle_oe, >=30 cov snaps):")
    print(pd.DataFrame(db_analysis["cv_ge30_tackle"]).to_string(index=False))
    print("\nDB OOS CV (secondary, >=30 cov snaps):")
    print(pd.DataFrame(db_analysis["cv_ge30_secondary"]).to_string(index=False))


if __name__ == "__main__":
    main()
