"""Phase 2 fast multi-angle feasibility probe: Angle 1 (DL/EDGE) vs. Angle 2 (OL)."""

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

DL_TARGET_DRILLS = [
    "RUN_THE_HOOP_DRILL",
    "PASS_RUSH_DRILL",
    "FOUR_BAG_AGILITY_DRILL",
    "BODY_CONTROL_DRILL",
]

OL_TARGET_DRILLS = [
    "PASS_PRO_MIRROR_DRILL",
    "PASS_RUSH_DROP",
    "FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE",
    "OL_PULL_DRILL_FOLD_BLOCK_RIGHT",
]

DL_PHYSICS_TRIO = [
    "hoop_peak_bend_power",
    "hoop_speed_retention_arc",
    "pr_first_1s_dist",
]

OL_PHYSICS_TRIO = [
    "mirror_p95_ac",
    "mirror_reversal_dwell_sec",
    "drop_first_1s_dist",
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
    else:
        j = np.zeros(n)
        omega = np.zeros(n)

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
        "step_dis": step_dis,
    }


def extract_combine_kinematics(combine_tracking: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Stage A & B: Geometry diagnostics and Savitzky-Golay kinematics for DL and OL drills."""
    pf = combine_tracking[combine_tracking["entity_type"] == "PLAYER"].copy()
    pf["drill_name"] = pf["drill_name"].replace(DRILL_NAME_MAP)

    target_drills = set(DL_TARGET_DRILLS + OL_TARGET_DRILLS)
    sub = pf[pf["drill_name"].isin(target_drills)].copy()
    sub["ts"] = pd.to_datetime(sub["time"], errors="coerce")
    sub = sub.sort_values(["drill_name", "event_id", "ts"]).reset_index(drop=True)

    # Slice by event_id boundaries
    ev_codes, _ = pd.factorize(sub["drill_name"].astype(str) + "|" + sub["event_id"].astype(str))
    starts = np.flatnonzero(np.concatenate(([True], ev_codes[1:] != ev_codes[:-1])))
    ends = np.concatenate((starts[1:], [len(sub)]))

    x_all = sub["x"].to_numpy(dtype=np.float64)
    y_all = sub["y"].to_numpy(dtype=np.float64)
    dir_all = sub["dir"].to_numpy(dtype=np.float64)
    dis_all = sub["dis"].to_numpy(dtype=np.float64)
    dnames = sub["drill_name"].to_numpy()
    ev_ids = sub["event_id"].to_numpy()
    nfl_ids = sub["nfl_id"].to_numpy(dtype=np.int64)

    geom_rows = []
    dl_event_rows = []
    ol_event_rows = []

    for st, en in zip(starts, ends):
        dname = str(dnames[st])
        nfl_id = int(nfl_ids[st])
        ev_id = str(ev_ids[st])
        x = x_all[st:en]
        y = y_all[st:en]
        dir_deg = dir_all[st:en]
        dis = dis_all[st:en]
        n = len(x)
        if n < 5:
            continue

        kin = compute_kinematics_arrays(x, y, dir_deg, dt=0.1, max_window=7)
        v = kin["v"]
        amag = kin["amag"]
        a_t = kin["a_t"]
        a_c = kin["a_c"]
        bend_power = kin["bend_power"]
        kappa = kin["kappa"]
        j = kin["j"]
        omega = kin["omega"]

        x_range = float(np.max(x) - np.min(x))
        y_range = float(np.max(y) - np.min(y))
        tot_dis = float(np.sum(dis))
        peak_v = float(np.quantile(v, 0.98))
        dur_sec = float((n - 1) * 0.1)
        geom_rows.append(
            {
                "drill_name": dname,
                "event_id": ev_id,
                "nfl_id": nfl_id,
                "x_range": x_range,
                "y_range": y_range,
                "total_distance": tot_dis,
                "peak_speed": peak_v,
                "duration_sec": dur_sec,
            }
        )

        # Onset index: first frame with v >= 0.5
        onset_idx_arr = np.flatnonzero(v >= 0.5)
        onset = int(onset_idx_arr[0]) if len(onset_idx_arr) else 0
        w1s_end = min(n, onset + 11)
        w15s_end = min(n, onset + 16)
        first_1s_dist = float(np.sum(kin["step_dis"][onset:w1s_end]))
        first_1_5s_dist = float(np.sum(kin["step_dis"][onset:w15s_end]))
        first_1s_peak_at = float(np.max(a_t[onset:w1s_end])) if w1s_end > onset else 0.0

        active_mask = v >= 1.0
        active_dur = float(np.sum(active_mask) * 0.1)
        v2_mask = v >= 2.0

        if dname in DL_TARGET_DRILLS:
            if dname == "RUN_THE_HOOP_DRILL":
                peak_ac = float(np.quantile(a_c[v2_mask], 0.95)) if np.any(v2_mask) else float(np.quantile(a_c, 0.95))
                arc_mask = (kappa >= 0.08) & v2_mask
                mean_ac_arc = float(np.mean(a_c[arc_mask])) if np.any(arc_mask) else float(np.mean(a_c[v2_mask])) if np.any(v2_mask) else float(np.mean(a_c))
                peak_bp = float(np.quantile(bend_power[v2_mask], 0.95)) if np.any(v2_mask) else float(np.quantile(bend_power, 0.95))
                v_high_mask = v >= max(3.5, 0.5 * peak_v)
                p90_kappa = float(np.quantile(kappa[v_high_mask], 0.90)) if np.any(v_high_mask) else float(np.quantile(kappa, 0.90))
                if np.any(v2_mask):
                    k_thresh = np.quantile(kappa[v2_mask], 0.75)
                    top_k_mask = v2_mask & (kappa >= k_thresh)
                    speed_ret = float(np.mean(v[top_k_mask]) / max(peak_v, 1.0)) if np.any(top_k_mask) else 0.0
                else:
                    speed_ret = 0.0
                dl_event_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "drill_name": dname,
                        "hoop_peak_speed": peak_v,
                        "hoop_peak_ac": peak_ac,
                        "hoop_mean_ac_arc": mean_ac_arc,
                        "hoop_peak_bend_power": peak_bp,
                        "hoop_p90_kappa_at_speed": p90_kappa,
                        "hoop_speed_retention_arc": speed_ret,
                        "hoop_first_1s_dist": first_1s_dist,
                        "hoop_first_1s_peak_at": first_1s_peak_at,
                        "hoop_peak_decel": float(-np.min(a_t)),
                        "hoop_peak_omega": float(np.quantile(omega, 0.95)),
                        "hoop_active_duration": active_dur,
                    }
                )
            elif dname == "PASS_RUSH_DRILL":
                peak_ac = float(np.quantile(a_c[v2_mask], 0.95)) if np.any(v2_mask) else float(np.quantile(a_c, 0.95))
                peak_bp = float(np.quantile(bend_power[v2_mask], 0.95)) if np.any(v2_mask) else float(np.quantile(bend_power, 0.95))
                dl_event_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "drill_name": dname,
                        "pr_first_1s_dist": first_1s_dist,
                        "pr_first_1s_peak_at": first_1s_peak_at,
                        "pr_peak_speed": peak_v,
                        "pr_peak_ac": peak_ac,
                        "pr_peak_bend_power": peak_bp,
                        "pr_peak_decel": float(-np.min(a_t)),
                        "pr_active_duration": active_dur,
                    }
                )
            elif dname == "FOUR_BAG_AGILITY_DRILL":
                v_act = v[active_mask] if np.any(active_mask) else v
                dl_event_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "drill_name": dname,
                        "bag_mean_speed": float(np.mean(v_act)),
                        "bag_peak_ac": float(np.quantile(a_c, 0.95)),
                        "bag_peak_jerk": float(np.quantile(j, 0.95)),
                        "bag_active_duration": active_dur,
                    }
                )
            elif dname == "BODY_CONTROL_DRILL":
                dl_event_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "drill_name": dname,
                        "bc_peak_speed": peak_v,
                        "bc_peak_ac": float(np.quantile(a_c, 0.95)),
                        "bc_peak_decel": float(-np.min(a_t)),
                        "bc_peak_jerk": float(np.quantile(j, 0.95)),
                    }
                )

        if dname in OL_TARGET_DRILLS:
            v05_mask = v >= 0.5
            if dname == "PASS_PRO_MIRROR_DRILL":
                v_sub = v[v05_mask] if np.any(v05_mask) else v
                mean_v = float(np.mean(v_sub))
                std_v = float(np.std(v_sub))
                # Reversal dwell: frames with v < 1.2 yd/s between first and last frame with v >= 2.0
                fast_idx = np.flatnonzero(v >= 2.0)
                if len(fast_idx) >= 2:
                    span = slice(int(fast_idx[0]), int(fast_idx[-1]) + 1)
                    span_v = v[span]
                    dwell_sec = float(np.sum(span_v < 1.2) * 0.1)
                else:
                    dwell_sec = 0.0
                high_ac_frac = float(np.mean(a_c[v05_mask] >= 2.5)) if np.any(v05_mask) else 0.0
                ol_event_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "drill_name": dname,
                        "mirror_peak_speed": peak_v,
                        "mirror_mean_speed": mean_v,
                        "mirror_p95_accel": float(np.quantile(amag, 0.95)),
                        "mirror_p95_ac": float(np.quantile(a_c, 0.95)),
                        "mirror_peak_decel": float(-np.quantile(a_t, 0.05)),
                        "mirror_p95_jerk": float(np.quantile(j, 0.95)),
                        "mirror_p95_omega": float(np.quantile(omega, 0.95)),
                        "mirror_active_duration": active_dur,
                        "mirror_reversal_dwell_sec": dwell_sec,
                        "mirror_speed_std_to_mean": float(std_v / max(mean_v, 0.25)),
                        "mirror_high_ac_frac": high_ac_frac,
                    }
                )
            elif dname == "PASS_RUSH_DROP":
                peak_idx = int(np.argmax(v))
                t_to_peak = float(max(0, peak_idx - onset) * 0.1)
                ol_event_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "drill_name": dname,
                        "drop_first_1s_dist": first_1s_dist,
                        "drop_first_1_5s_dist": first_1_5s_dist,
                        "drop_peak_speed": peak_v,
                        "drop_p95_accel": float(np.quantile(amag, 0.95)),
                        "drop_peak_decel": float(-np.quantile(a_t, 0.05)),
                        "drop_p95_ac": float(np.quantile(a_c, 0.95)),
                        "drop_time_to_peak_speed": t_to_peak,
                        "drop_active_duration": active_dur,
                    }
                )
            elif dname == "FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE":
                v_sub = v[v05_mask] if np.any(v05_mask) else v
                ol_event_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "drill_name": dname,
                        "wave_mean_speed": float(np.mean(v_sub)),
                        "wave_p95_accel": float(np.quantile(amag, 0.95)),
                        "wave_p95_ac": float(np.quantile(a_c, 0.95)),
                        "wave_p95_jerk": float(np.quantile(j, 0.95)),
                        "wave_peak_decel": float(-np.quantile(a_t, 0.05)),
                        "wave_active_duration": active_dur,
                    }
                )
            elif dname == "OL_PULL_DRILL_FOLD_BLOCK_RIGHT":
                ol_event_rows.append(
                    {
                        "nfl_id": nfl_id,
                        "drill_name": dname,
                        "pull_first_1s_dist": first_1s_dist,
                        "pull_peak_speed": peak_v,
                        "pull_p95_accel": float(np.quantile(amag, 0.95)),
                        "pull_p95_ac": float(np.quantile(a_c, 0.95)),
                        "pull_peak_bend_power": float(np.quantile(bend_power, 0.95)),
                    }
                )

    geom_df = pd.DataFrame(geom_rows)
    geom_summary = (
        geom_df.groupby("drill_name", dropna=False)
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
        .sort_values("drill_name")
    )

    def agg_player_drills(event_rows: list[dict[str, Any]]) -> pd.DataFrame:
        ev_df = pd.DataFrame(event_rows)
        feat_cols = [c for c in ev_df.columns if c not in ("nfl_id", "drill_name")]
        return ev_df.groupby("nfl_id", as_index=False)[feat_cols].mean()

    dl_combine = agg_player_drills(dl_event_rows)
    ol_combine = agg_player_drills(ol_event_rows)
    return geom_summary, dl_combine, ol_combine


def residualize_context(
    df: pd.DataFrame,
    target_col: str,
    cat_cols: list[str],
    num_cols: list[str],
    alpha: float = 10.0,
) -> pd.Series:
    """Fit Ridge model on play context and return actual minus expected residuals."""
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


def build_nfl_outcomes(
    players: pd.DataFrame,
    combine_results: pd.DataFrame,
    games: pd.DataFrame,
    player_play: pd.DataFrame,
) -> tuple[dict[str, Any], pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Stage C: Build context-adjusted play-level and player-level NFL outcomes."""
    pp = player_play.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left")
    pp = pp.merge(players[["nfl_id", "nfl_position", "draft_overall_pick"]], on="nfl_id", how="left")
    pp = pp.merge(combine_results[["nfl_id", "combine_position"]], on="nfl_id", how="left")

    reg_valid = pp[(pp["season_type"] == "REG") & (pp["play_nullified_by_penalty"] != "Y")].copy()

    # --- Angle 1: DL / EDGE ---
    dl_plays = reg_valid[(reg_valid["combine_position"] == "DL") & (reg_valid["player_get_off"].notna())].copy()
    dl_plays["dl_subpos"] = np.where(
        dl_plays["nfl_position"].isin(["DE", "OLB", "EDGE"]),
        "EDGE",
        np.where(dl_plays["nfl_position"].isin(["DT", "NT"]), "IDL", "OTHER"),
    )
    dl_pos_counts = (
        dl_plays[["nfl_id", "nfl_position", "dl_subpos"]]
        .drop_duplicates()
        .groupby(["nfl_position", "dl_subpos"])
        .size()
        .reset_index(name="n_players")
        .to_dict(orient="records")
    )
    dl_linedup_counts = dl_plays["lined_up_position"].value_counts(dropna=False).head(12).to_dict()

    dl_plays["get_off"] = dl_plays["player_get_off"].astype(float)
    dl_plays["is_pressure"] = dl_plays["time_to_pressure"].notna().astype(float)
    dl_plays["is_quick_pressure"] = (dl_plays["quick_pressure"] == 1.0).fillna(False).astype(float)
    dl_plays["is_sack"] = (dl_plays["sack"] > 0).fillna(False).astype(float)
    dl_plays["blitzing_str"] = dl_plays["blitzing"].fillna(False).astype(str)
    dl_plays["down_str"] = dl_plays["down"].fillna(-1).astype(int).astype(str)
    dl_plays["season_str"] = dl_plays["season"].astype(str)

    dl_cat = ["lined_up_position", "blitzing_str", "down_str", "offense_formation", "season_str"]
    dl_num = ["yards_to_go"]
    dl_plays["get_off_oe"] = residualize_context(dl_plays, "get_off", dl_cat, dl_num, alpha=10.0)
    dl_plays["pressure_oe"] = residualize_context(dl_plays, "is_pressure", dl_cat, dl_num, alpha=10.0)
    dl_plays["quick_pressure_oe"] = residualize_context(dl_plays, "is_quick_pressure", dl_cat, dl_num, alpha=10.0)

    dl_player = (
        dl_plays.groupby("nfl_id", as_index=False)
        .agg(
            dl_subpos=("dl_subpos", "first"),
            n_rush_snaps=("play_id", "size"),
            get_off_raw=("get_off", "mean"),
            pressure_rate_raw=("is_pressure", "mean"),
            quick_pressure_rate_raw=("is_quick_pressure", "mean"),
            sack_rate_raw=("is_sack", "mean"),
            get_off_oe=("get_off_oe", "mean"),
            pressure_oe=("pressure_oe", "mean"),
            quick_pressure_oe=("quick_pressure_oe", "mean"),
        )
    )
    dl_player["get_off_oe_eb"] = dl_player["get_off_oe"] * (dl_player["n_rush_snaps"] / (dl_player["n_rush_snaps"] + 20.0))
    dl_player["pressure_oe_eb"] = dl_player["pressure_oe"] * (dl_player["n_rush_snaps"] / (dl_player["n_rush_snaps"] + 50.0))
    dl_player["quick_pressure_oe_eb"] = dl_player["quick_pressure_oe"] * (dl_player["n_rush_snaps"] / (dl_player["n_rush_snaps"] + 50.0))

    # --- Angle 2: OL ---
    ol_all = reg_valid[(reg_valid["combine_position"] == "OL") & (reg_valid["peak_pressure_probability_allowed"].notna())].copy()
    n_ol_total = int(len(ol_all))
    n_ol_unblocked = int((ol_all["unblocked_pressure"] == 1.0).sum())
    ol_plays = ol_all[ol_all["unblocked_pressure"] != 1.0].copy()
    n_ol_blocked_only = int(len(ol_plays))

    ol_plays["ol_subpos"] = np.where(
        ol_plays["nfl_position"] == "T",
        "OT",
        np.where(ol_plays["nfl_position"].isin(["G", "C"]), "IOL", "OTHER"),
    )
    ol_pos_counts = (
        ol_plays[["nfl_id", "nfl_position", "ol_subpos"]]
        .drop_duplicates()
        .groupby(["nfl_position", "ol_subpos"])
        .size()
        .reset_index(name="n_players")
        .to_dict(orient="records")
    )

    ol_plays["peak_prob"] = ol_plays["peak_pressure_probability_allowed"].astype(float)
    ol_plays["pressure_allowed_num"] = ol_plays["pressure_allowed"].fillna(False).astype(float)
    ol_plays["sack_allowed_num"] = (ol_plays["sack_allowed"] > 0).fillna(False).astype(float)
    ol_plays["dropback_dur"] = pd.to_numeric(ol_plays["dropback_duration"], errors="coerce")
    ol_plays["dropback_dur_sq"] = ol_plays["dropback_dur"].fillna(ol_plays["dropback_dur"].median()) ** 2
    ol_plays["down_str"] = ol_plays["down"].fillna(-1).astype(int).astype(str)
    ol_plays["season_str"] = ol_plays["season"].astype(str)

    ol_cat = ["lined_up_position", "down_str", "offense_formation", "season_str"]
    ol_num = ["dropback_dur", "dropback_dur_sq", "pass_rushers_encountered", "yards_to_go"]
    ol_plays["peak_prob_oe"] = residualize_context(ol_plays, "peak_prob", ol_cat, ol_num, alpha=10.0)
    ol_plays["pressure_allowed_oe"] = residualize_context(ol_plays, "pressure_allowed_num", ol_cat, ol_num, alpha=10.0)

    ol_player = (
        ol_plays.groupby("nfl_id", as_index=False)
        .agg(
            ol_subpos=("ol_subpos", "first"),
            n_passpro_snaps=("play_id", "size"),
            peak_prob_raw=("peak_prob", "mean"),
            pressure_allowed_raw=("pressure_allowed_num", "mean"),
            sack_allowed_raw=("sack_allowed_num", "mean"),
            peak_prob_oe=("peak_prob_oe", "mean"),
            pressure_allowed_oe=("pressure_allowed_oe", "mean"),
        )
    )
    ol_player["peak_prob_oe_eb"] = ol_player["peak_prob_oe"] * (ol_player["n_passpro_snaps"] / (ol_player["n_passpro_snaps"] + 50.0))
    ol_player["pressure_allowed_oe_eb"] = ol_player["pressure_allowed_oe"] * (ol_player["n_passpro_snaps"] / (ol_player["n_passpro_snaps"] + 50.0))

    meta = {
        "dl_pos_counts": dl_pos_counts,
        "dl_linedup_top12": dl_linedup_counts,
        "dl_total_valid_snaps": int(len(dl_plays)),
        "ol_pos_counts": ol_pos_counts,
        "ol_total_snaps_with_peak_prob": n_ol_total,
        "ol_unblocked_pressure_snaps_excluded": n_ol_unblocked,
        "ol_blocked_only_snaps": n_ol_blocked_only,
    }
    return meta, dl_plays, ol_plays, dl_player, ol_player


def extract_game_kinematics(
    dl_plays: pd.DataFrame,
    ol_plays: pd.DataFrame,
) -> tuple[dict[str, Any], pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Stage D: Extract in-game 10 Hz kinematics via boundary slicing without groupby-apply."""
    dl_keys = dl_plays[["game_id", "play_id", "nfl_id", "play_direction"]].drop_duplicates().copy()
    dl_keys["is_dl"] = True
    ol_keys = ol_plays[["game_id", "play_id", "nfl_id", "play_direction"]].drop_duplicates().copy()
    ol_keys["is_ol"] = True

    all_keys = dl_keys.merge(ol_keys, on=["game_id", "play_id", "nfl_id", "play_direction"], how="outer")
    all_keys["is_dl"] = all_keys["is_dl"].fillna(False)
    all_keys["is_ol"] = all_keys["is_ol"].fillna(False)

    target_nfl_ids = set(all_keys["nfl_id"].astype(int).tolist())
    target_game_ids = set(all_keys["game_id"].astype(int).tolist())

    dl_rows: list[dict[str, Any]] = []
    ol_rows: list[dict[str, Any]] = []
    dl_missing_snap = 0
    ol_missing_snap = 0
    dl_total_seen = 0
    ol_total_seen = 0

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
        is_dl_all = gt["is_dl"].to_numpy(dtype=bool)
        is_ol_all = gt["is_ol"].to_numpy(dtype=bool)

        for st, en in zip(starts, ends):
            is_dl = bool(is_dl_all[st])
            is_ol = bool(is_ol_all[st])
            evs = ev_all[st:en]
            snap_idx_arr = np.flatnonzero(evs == "ball_snap")
            if len(snap_idx_arr) == 0:
                if is_dl:
                    dl_missing_snap += 1
                    dl_total_seen += 1
                if is_ol:
                    ol_missing_snap += 1
                    ol_total_seen += 1
                continue

            snap_i = int(snap_idx_arr[0])
            t_rel = ts_all[st:en] - ts_all[st + snap_i]
            # Find first end event after snap
            post_ev = evs[snap_i + 1 :]
            end_rel_arr = np.flatnonzero((post_ev == "pass_forward") | (post_ev == "qb_sack"))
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

            # Compute kinematics on post-snap frames up to 2.6s (covers both 2.0s OL and 2.5s DL windows)
            max_t = min(2.55, max(t_end_event, 1.05))
            win_mask = (t_rel >= -1e-6) & (t_rel <= max_t)
            if np.sum(win_mask) < 10:
                if is_dl:
                    dl_total_seen += 1
                if is_ol:
                    ol_total_seen += 1
                continue

            xw = x[win_mask]
            yw = y[win_mask]
            ow = o_deg[win_mask]
            dw = dir_deg[win_mask]
            tw = t_rel[win_mask]
            kin = compute_kinematics_arrays(xw, yw, dw, dt=0.1, max_window=5)

            gid = int(g_arr[st])
            pid = int(p_arr[st])
            nid = int(n_arr[st])

            if is_dl:
                dl_total_seen += 1
                dl_t_end = min(2.5, t_end_event)
                m_dl = tw <= dl_t_end + 1e-6
                if np.sum(m_dl) >= 10:
                    m_1s = tw <= 1.0 + 1e-6
                    m_arc = (tw >= 0.5 - 1e-6) & m_dl
                    v_dl = kin["v"][m_dl]
                    a_dl = kin["amag"][m_dl]
                    ac_arc = kin["a_c"][m_arc] if np.any(m_arc) else kin["a_c"][m_dl]
                    bp_arc = kin["bend_power"][m_arc] if np.any(m_arc) else kin["bend_power"][m_dl]
                    k_dl = kin["kappa"][m_dl]
                    v_fast_k = k_dl[v_dl >= 2.5]
                    p90_k = float(np.quantile(v_fast_k, 0.90)) if len(v_fast_k) else 0.0
                    m_odir = m_dl & (kin["v"] >= 1.5)
                    odir_cos = float(np.mean(np.cos(np.deg2rad(ow[m_odir] - dw[m_odir])))) if np.any(m_odir) else np.nan
                    x_1s = xw[m_1s]
                    # DL moves opposite +x (toward offensive backfield = negative x change)
                    x_burst_1s = float(x_1s[0] - x_1s[-1]) if len(x_1s) >= 2 else 0.0
                    dl_rows.append(
                        {
                            "game_id": gid,
                            "play_id": pid,
                            "nfl_id": nid,
                            "game_dl_first_1s_dist": float(np.sum(kin["step_dis"][m_1s])),
                            "game_dl_x_burst_1s": x_burst_1s,
                            "game_dl_peak_speed": float(np.max(v_dl)),
                            "game_dl_p95_accel": float(np.quantile(a_dl, 0.95)),
                            "game_dl_p95_ac": float(np.quantile(ac_arc, 0.95)),
                            "game_dl_p95_bend_power": float(np.quantile(bp_arc, 0.95)),
                            "game_dl_p90_kappa": p90_k,
                            "game_dl_o_dir_cos": odir_cos,
                        }
                    )

            if is_ol:
                ol_total_seen += 1
                ol_t_end = min(2.0, t_end_event)
                m_ol = tw <= ol_t_end + 1e-6
                if np.sum(m_ol) >= 10:
                    m_1s = tw <= 1.0 + 1e-6
                    x_1s = xw[m_1s]
                    # OL kicks backward along -x
                    kick_depth_1s = float(x_1s[0] - x_1s[-1]) if len(x_1s) >= 2 else 0.0
                    m_o = (tw >= 0.3 - 1e-6) & m_ol
                    o_unw = np.rad2deg(np.unwrap(np.deg2rad(ow[m_o]))) if np.sum(m_o) >= 2 else ow[m_ol]
                    ol_rows.append(
                        {
                            "game_id": gid,
                            "play_id": pid,
                            "nfl_id": nid,
                            "game_ol_kick_depth_1s": kick_depth_1s,
                            "game_ol_p95_lat_speed": float(np.quantile(np.abs(kin["vy"][m_ol]), 0.95)),
                            "game_ol_p95_lat_accel": float(np.quantile(np.abs(kin["ay"][m_ol]), 0.95)),
                            "game_ol_p95_ac": float(np.quantile(kin["a_c"][m_ol], 0.95)),
                            "game_ol_p95_jerk": float(np.quantile(kin["j"][m_ol], 0.95)),
                            "game_ol_anchor_decel": float(-np.quantile(kin["a_t"][m_ol], 0.05)),
                            "game_ol_o_std_deg": float(np.std(o_unw)),
                        }
                    )
        print(f"    Processed game_tracking_{year}.csv in {time.time() - t0:.1f}s")

    dl_game_df = pd.DataFrame(dl_rows)
    ol_game_df = pd.DataFrame(ol_rows)

    dl_feat_cols = [c for c in dl_game_df.columns if c.startswith("game_dl_")]
    ol_feat_cols = [c for c in ol_game_df.columns if c.startswith("game_ol_")]

    dl_game_player = dl_game_df.groupby("nfl_id", as_index=False)[dl_feat_cols].mean()
    ol_game_player = ol_game_df.groupby("nfl_id", as_index=False)[ol_feat_cols].mean()

    meta = {
        "dl_plays_matched_in_gt": dl_total_seen,
        "dl_plays_missing_ball_snap": dl_missing_snap,
        "dl_plays_extracted": int(len(dl_game_df)),
        "ol_plays_matched_in_gt": ol_total_seen,
        "ol_plays_missing_ball_snap": ol_missing_snap,
        "ol_plays_extracted": int(len(ol_game_df)),
    }
    return meta, dl_game_df, ol_game_df, dl_game_player, ol_game_player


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
    """Compute Spearman r, Pearson r, and weight/subpos-partialed Pearson r across feature-outcome pairs."""
    rows = []
    for y_col in outcome_cols:
        for f_col in feature_cols:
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
        "M0_Anthro_Pos": anthro_cols,
        "M1_Stopwatch_NGS": anthro_cols + stopwatch_cols,
        "M2_Add_Draft": anthro_cols + stopwatch_cols + draft_cols,
        "M3_Track_Over_Stopwatch_Trio": anthro_cols + stopwatch_cols + trio_cols,
        "M4_Track_Over_Draft_Trio": anthro_cols + stopwatch_cols + draft_cols + trio_cols,
    }

    alphas = np.logspace(-1, 3, 25)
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

    # Inner-CV selected top-3 tracking features (leak-free feature selection inside training fold)
    valid_track_cols = [c for c in all_track_cols if c in sub.columns and sub[c].notna().sum() >= int(0.85 * len(sub))]
    for base_label, base_cols in [
        ("M3b_Track_Over_Stopwatch_InnerSel3", anthro_cols + stopwatch_cols),
        ("M4b_Track_Over_Draft_InnerSel3", anthro_cols + stopwatch_cols + draft_cols),
    ]:
        y_true_all, y_pred_all = [], []
        sel_counts: dict[str, int] = {}
        for tr, te in splits:
            # Score candidate tracking features on training fold only using partial r controlling for control_cols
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


def build_angle_analysis(
    angle_name: str,
    master_df: pd.DataFrame,
    snap_col: str,
    subpos_col: str,
    subpos_values: list[str],
    outcome_cols: list[str],
    primary_outcome: str,
    combine_track_cols: list[str],
    game_track_cols: list[str],
    trio_cols: list[str],
) -> dict[str, Any]:
    """Run full statistical feasibility suite for one angle (overall + subpositions + opt-outs)."""
    baseline_cols = [
        "forty",
        "ten_yd_split",
        "three_cone",
        "short_shuttle",
        "vertical",
        "broad_jump",
        "combine_weight",
        "arm_length",
        "ngs_athleticism_score",
        "ngs_final_score",
        "log_draft_pick",
    ]
    all_scan_cols = baseline_cols + combine_track_cols

    df_30 = master_df[master_df[snap_col] >= 30].copy()
    df_50 = master_df[master_df[snap_col] >= 50].copy()

    # Sub-position dummy for control
    sub_dum = subpos_values[0]
    df_30["is_subpos0"] = (df_30[subpos_col] == sub_dum).astype(float)
    df_50["is_subpos0"] = (df_50[subpos_col] == sub_dum).astype(float)

    uni_all_30 = univariate_scan(df_30, all_scan_cols, outcome_cols, ["combine_weight", "is_subpos0"])
    uni_combine_to_game = univariate_scan(df_30, combine_track_cols + ["forty", "ten_yd_split", "three_cone"], game_track_cols, ["combine_weight", "is_subpos0"])
    uni_game_to_nfl = univariate_scan(df_30, game_track_cols, outcome_cols, ["combine_weight", "is_subpos0"])

    # Sub-position univariate scans (controlling only for combine_weight)
    subpos_scans = {}
    for sp_val in subpos_values:
        sub_sp = df_30[df_30[subpos_col] == sp_val].copy()
        if len(sub_sp) >= 15:
            subpos_scans[sp_val] = univariate_scan(sub_sp, all_scan_cols, [primary_outcome], ["combine_weight"]).head(12).to_dict(orient="records")
        else:
            subpos_scans[sp_val] = []

    # Nested OOS CV at >= 30 and >= 50 snaps
    anthro_cols = ["combine_weight", "combine_height", "arm_length", "is_subpos0"]
    stopwatch_cols = ["forty", "ten_yd_split", "ngs_athleticism_score"]
    draft_cols = ["log_draft_pick"]

    cv_30 = eval_nested_cv(
        df_30, primary_outcome, anthro_cols, stopwatch_cols, draft_cols, trio_cols, combine_track_cols, ["combine_weight", "is_subpos0"], use_loocv=False
    )
    cv_50 = eval_nested_cv(
        df_50, primary_outcome, anthro_cols, stopwatch_cols, draft_cols, trio_cols, combine_track_cols, ["combine_weight", "is_subpos0"], use_loocv=False
    )

    # Secondary outcomes OOS CV at >= 30 snaps
    sec_cv = []
    for oc in outcome_cols:
        if oc == primary_outcome:
            continue
        sec_cv.extend(
            eval_nested_cv(
                df_30, oc, anthro_cols, stopwatch_cols, draft_cols, trio_cols, combine_track_cols, ["combine_weight", "is_subpos0"], use_loocv=False
            )
        )

    # Sub-position OOS CV (LOOCV due to smaller n)
    subpos_cv = {}
    for sp_val in subpos_values:
        sub_sp = df_30[df_30[subpos_col] == sp_val].copy()
        subpos_cv[sp_val] = eval_nested_cv(
            sub_sp,
            primary_outcome,
            ["combine_weight", "combine_height", "arm_length"],
            stopwatch_cols,
            draft_cols,
            trio_cols,
            combine_track_cols,
            ["combine_weight"],
            use_loocv=True,
        )

    # 3-Cone opt-out subgroup check
    opt_out_df = df_30[df_30["three_cone"].isna()].copy()
    opt_out_scan = univariate_scan(opt_out_df, combine_track_cols + ["forty", "ngs_athleticism_score"], [primary_outcome], ["combine_weight", "is_subpos0"])

    return {
        "angle": angle_name,
        "n_players_ge30": int(len(df_30)),
        "n_players_ge50": int(len(df_50)),
        "n_optout_3cone_ge30": int(len(opt_out_df)),
        "univariate_primary_top18": uni_all_30[uni_all_30["outcome"] == primary_outcome].head(18).to_dict(orient="records"),
        "univariate_all_outcomes_top12_each": (
            uni_all_30.groupby("outcome", as_index=False).head(12).to_dict(orient="records")
        ),
        "combine_to_game_top15": (
            uni_combine_to_game.assign(abs_r=uni_combine_to_game["partial_r"].abs())
            .sort_values("abs_r", ascending=False)
            .drop(columns=["abs_r"])
            .head(15)
            .to_dict(orient="records")
        ),
        "game_to_nfl_top15": (
            uni_game_to_nfl.assign(abs_r=uni_game_to_nfl["partial_r"].abs())
            .sort_values("abs_r", ascending=False)
            .drop(columns=["abs_r"])
            .head(15)
            .to_dict(orient="records")
        ),
        "subpos_top12": subpos_scans,
        "cv_ge30_primary": cv_30,
        "cv_ge50_primary": cv_50,
        "cv_ge30_secondary": sec_cv,
        "subpos_cv": subpos_cv,
        "optout_3cone_top10": opt_out_scan.head(10).to_dict(orient="records"),
    }


def build_markdown(payload: dict[str, Any]) -> str:
    """Build clean Markdown comparison report with zero em/en dashes."""
    lines: list[str] = [
        "# Phase 2 Multi-Angle Feasibility Probe: DL/EDGE vs. OL",
        "",
        "## 1. Combine Drill Geometry Diagnostics (Normalized Drill Names)",
        md_table(pd.DataFrame(payload["geom_summary"]), float_fmt=".2f"),
        "",
        "## 2. Regular-Season Outcome & Game-Tracking Coverage",
        f"- **DL/EDGE**: {payload['outcome_meta']['dl_total_valid_snaps']:,} valid REG plays | Matched in `game_tracking`: {payload['gt_meta']['dl_plays_matched_in_gt']:,} | Missing `ball_snap`: {payload['gt_meta']['dl_plays_missing_ball_snap']:,} | Extracted: {payload['gt_meta']['dl_plays_extracted']:,}",
        f"- **DL sub-positions**: `{payload['outcome_meta']['dl_pos_counts']}`",
        f"- **OL**: {payload['outcome_meta']['ol_total_snaps_with_peak_prob']:,} snaps with `peak_pressure_probability_allowed` | Excluded `unblocked_pressure==1.0`: {payload['outcome_meta']['ol_unblocked_pressure_snaps_excluded']:,} | Blocked-only snaps: {payload['outcome_meta']['ol_blocked_only_snaps']:,}",
        f"- **OL in `game_tracking`**: Matched: {payload['gt_meta']['ol_plays_matched_in_gt']:,} | Missing `ball_snap`: {payload['gt_meta']['ol_plays_missing_ball_snap']:,} | Extracted: {payload['gt_meta']['ol_plays_extracted']:,}",
        f"- **OL sub-positions**: `{payload['outcome_meta']['ol_pos_counts']}`",
        "",
    ]

    for key in ["dl_angle", "ol_angle"]:
        ang = payload[key]
        lines.append(f"## 3. {ang['angle']}")
        lines.append(
            f"- Players `>=30` snaps: **{ang['n_players_ge30']}** | `>=50` snaps: **{ang['n_players_ge50']}** | 3-Cone opt-outs (`>=30` snaps): **{ang['n_optout_3cone_ge30']}**"
        )
        lines.append("")
        lines.append("### Top Combine & Baseline Correlations vs. Primary Outcome (Controlling for Weight & Sub-Position)")
        lines.append(md_table(pd.DataFrame(ang["univariate_primary_top18"]), float_fmt=".3f"))
        lines.append("")
        lines.append("### Combine -> Game 10 Hz Kinematic Translation (Top 15 by |partial_r|)")
        lines.append(md_table(pd.DataFrame(ang["combine_to_game_top15"]), float_fmt=".3f"))
        lines.append("")
        lines.append("### Game 10 Hz Kinematics -> NFL Outcomes (Top 15 by |partial_r|)")
        lines.append(md_table(pd.DataFrame(ang["game_to_nfl_top15"]), float_fmt=".3f"))
        lines.append("")
        lines.append("### Out-of-Sample Cross-Validation (`>=30` Snaps, Primary Outcome)")
        lines.append(md_table(pd.DataFrame(ang["cv_ge30_primary"]), float_fmt=".4f"))
        lines.append("")
        lines.append("### Out-of-Sample Cross-Validation (`>=50` Snaps, Primary Outcome)")
        lines.append(md_table(pd.DataFrame(ang["cv_ge50_primary"]), float_fmt=".4f"))
        lines.append("")
        if ang["cv_ge30_secondary"]:
            lines.append("### Out-of-Sample Cross-Validation (`>=30` Snaps, Secondary Outcomes)")
            lines.append(md_table(pd.DataFrame(ang["cv_ge30_secondary"]), float_fmt=".4f"))
            lines.append("")
        lines.append("### 3-Cone Opt-Out Subgroup Signal (`>=30` Snaps, `three_cone` is null)")
        lines.append(md_table(pd.DataFrame(ang["optout_3cone_top10"]), float_fmt=".3f"))
        lines.append("")
        for sp_val, rows in ang["subpos_top12"].items():
            lines.append(f"### Sub-Position `{sp_val}`: Top Univariate Correlations")
            lines.append(md_table(pd.DataFrame(rows), float_fmt=".3f"))
            lines.append("")
        for sp_val, rows in ang["subpos_cv"].items():
            if rows:
                lines.append(f"### Sub-Position `{sp_val}`: LOOCV Benchmark")
                lines.append(md_table(pd.DataFrame(rows), float_fmt=".4f"))
                lines.append("")

    text = "\n".join(lines).replace("\u2014", "-").replace("\u2013", "-")
    return text


def main() -> None:
    t_start = time.time()
    PROC_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/5] Loading core tables...")
    players = read_csv_fast(DATA_DIR / "players.csv")
    combine_results = read_csv_fast(DATA_DIR / "combine_results.csv")
    games = read_csv_fast(DATA_DIR / "games.csv")
    player_play = read_csv_fast(DATA_DIR / "player_play.csv")
    combine_tracking = read_csv_fast(DATA_DIR / "combine_tracking.csv")

    print("[2/5] Extracting 10 Hz Savitzky-Golay Combine kinematics (DL & OL)...")
    geom_summary, dl_combine, ol_combine = extract_combine_kinematics(combine_tracking)
    dl_combine.to_parquet(PROC_DIR / "dl_combine_features.parquet", index=False)
    ol_combine.to_parquet(PROC_DIR / "ol_combine_features.parquet", index=False)

    print("[3/5] Computing context-adjusted regular-season NFL outcomes...")
    outcome_meta, dl_plays, ol_plays, dl_player, ol_player = build_nfl_outcomes(
        players, combine_results, games, player_play
    )

    print("[4/5] Extracting in-game 10 Hz kinematics across 2023-2025...")
    gt_meta, dl_game_df, ol_game_df, dl_game_player, ol_game_player = extract_game_kinematics(dl_plays, ol_plays)
    dl_game_df.to_parquet(PROC_DIR / "dl_game_kinematics.parquet", index=False)
    ol_game_df.to_parquet(PROC_DIR / "ol_game_kinematics.parquet", index=False)

    print("[5/5] Running head-to-head statistical feasibility & OOS CV...")
    base_player = players[["nfl_id", "nfl_position", "draft_overall_pick"]].merge(
        combine_results, on="nfl_id", how="inner"
    )
    base_player["log_draft_pick"] = np.log1p(base_player["draft_overall_pick"].fillna(270.0))

    dl_master = (
        base_player[base_player["combine_position"] == "DL"]
        .merge(dl_combine, on="nfl_id", how="inner")
        .merge(dl_player, on="nfl_id", how="inner")
        .merge(dl_game_player, on="nfl_id", how="left")
    )
    ol_master = (
        base_player[base_player["combine_position"] == "OL"]
        .merge(ol_combine, on="nfl_id", how="inner")
        .merge(ol_player, on="nfl_id", how="inner")
        .merge(ol_game_player, on="nfl_id", how="left")
    )

    dl_combine_cols = [c for c in dl_combine.columns if c != "nfl_id"]
    ol_combine_cols = [c for c in ol_combine.columns if c != "nfl_id"]
    dl_game_cols = [c for c in dl_game_player.columns if c != "nfl_id"]
    ol_game_cols = [c for c in ol_game_player.columns if c != "nfl_id"]

    dl_analysis = build_angle_analysis(
        angle_name="Angle 1: DL/EDGE Pass Rush (Hoop + Pass Rush + Agility)",
        master_df=dl_master,
        snap_col="n_rush_snaps",
        subpos_col="dl_subpos",
        subpos_values=["EDGE", "IDL"],
        outcome_cols=["get_off_oe", "pressure_oe", "quick_pressure_oe", "get_off_oe_eb", "pressure_oe_eb"],
        primary_outcome="get_off_oe",
        combine_track_cols=dl_combine_cols,
        game_track_cols=dl_game_cols,
        trio_cols=DL_PHYSICS_TRIO,
    )

    ol_analysis = build_angle_analysis(
        angle_name="Angle 2: OL Pass Protection (Mirror + Drop + Wave + Pull)",
        master_df=ol_master,
        snap_col="n_passpro_snaps",
        subpos_col="ol_subpos",
        subpos_values=["OT", "IOL"],
        outcome_cols=["peak_prob_oe", "pressure_allowed_oe", "peak_prob_oe_eb", "pressure_allowed_oe_eb"],
        primary_outcome="peak_prob_oe",
        combine_track_cols=ol_combine_cols,
        game_track_cols=ol_game_cols,
        trio_cols=OL_PHYSICS_TRIO,
    )

    payload = {
        "geom_summary": geom_summary.to_dict(orient="records"),
        "outcome_meta": outcome_meta,
        "gt_meta": gt_meta,
        "dl_angle": dl_analysis,
        "ol_angle": ol_analysis,
    }

    json_path = REPORTS_DIR / "phase2_feasibility_probe.json"
    md_path = REPORTS_DIR / "phase2_feasibility_probe.md"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(to_native(payload), f, indent=2)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(build_markdown(payload))

    print(f"\n=== PROBE COMPLETE in {time.time() - t_start:.1f}s ===")
    print("DL OOS CV (get_off_oe, >=30 snaps):")
    print(pd.DataFrame(dl_analysis["cv_ge30_primary"]).to_string(index=False))
    print("\nDL OOS CV (secondary outcomes, >=30 snaps):")
    print(pd.DataFrame(dl_analysis["cv_ge30_secondary"]).to_string(index=False))
    print("\nOL OOS CV (peak_prob_oe, >=30 snaps):")
    print(pd.DataFrame(ol_analysis["cv_ge30_primary"]).to_string(index=False))
    print("\nOL OOS CV (secondary outcomes, >=30 snaps):")
    print(pd.DataFrame(ol_analysis["cv_ge30_secondary"]).to_string(index=False))


if __name__ == "__main__":
    main()
