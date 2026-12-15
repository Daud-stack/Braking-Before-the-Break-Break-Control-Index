"""Phase 4A-bis: Truncated-rep QC audit and clean WR break-physics verification."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.signal import savgol_filter
from scipy.stats import f as f_dist
from scipy.stats import pearsonr
from sklearn.linear_model import Ridge, RidgeCV
from sklearn.metrics import r2_score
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

HARD_STOP_DRILLS = {"COMEBACK_ROUTE_RIGHT", "CURL_ROUTE_RIGHT", "SLOT_STRIKE_ROUTE_LEFT"}
SPEED_CUT_DRILLS = {"SLANT_ROUTE_LEFT", "SPEED_OUT_ROUTE_LEFT", "DAGGER_ROUTE_LEFT", "SLOT_SAIL_ROUTE_RIGHT"}
ALL_7_DRILLS = sorted(HARD_STOP_DRILLS | SPEED_CUT_DRILLS)

SHORT_DRILL_PREFIX = {
    "COMEBACK_ROUTE_RIGHT": "comeback",
    "CURL_ROUTE_RIGHT": "curl",
    "SLOT_STRIKE_ROUTE_LEFT": "slotstrike",
    "SLANT_ROUTE_LEFT": "slant",
    "SPEED_OUT_ROUTE_LEFT": "speedout",
    "DAGGER_ROUTE_LEFT": "dagger",
    "SLOT_SAIL_ROUTE_RIGHT": "slotsail",
}

KEY_METRICS = ["apex_bend_power", "apex_ac", "peak_decel", "apex_turn_radius", "min_break_speed", "speed_drop_pct"]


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


def compute_rep_features(x: np.ndarray, y: np.ndarray, dir_deg: np.ndarray, dt: float = 0.1) -> dict[str, float]:
    """Compute Savitzky-Golay kinematics and QC metrics for a single Combine rep."""
    n = len(x)
    if n < 5:
        return {"n_frames": float(n), "total_turn_deg": 0.0, "v_entry": 0.0}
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

    act = v >= 1.5
    total_turn_deg = float(np.rad2deg(np.max(dir_unw[act]) - np.min(dir_unw[act]))) if np.sum(act) >= 2 else 0.0

    onset_arr = np.flatnonzero(v >= 0.5)
    onset = int(onset_arr[0]) if len(onset_arr) else 0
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

    v_entry = float(v[t_entry])
    v_min = float(v[t_min])
    ap_lo, ap_hi = max(0, t_brk - 2), min(n, t_brk + 3)
    w_lo, w_hi = max(0, t_brk - 5), min(n - 1, t_brk + 5)

    return {
        "n_frames": float(n),
        "duration_sec": float((n - 1) * dt),
        "total_turn_deg": total_turn_deg,
        "apex_turn_deg": float(np.rad2deg(abs(dir_unw[w_hi] - dir_unw[w_lo]))),
        "v_entry": v_entry,
        "v_brk": float(v[t_brk]),
        "min_break_speed": v_min,
        "speed_drop_pct": float((v_entry - v_min) / max(v_entry, 1.0)),
        "peak_decel": float(-np.min(a_t[t_entry : min(n, t_min + 3)])) if min(n, t_min + 3) > t_entry else float(-a_t[t_entry]),
        "apex_ac": float(np.max(a_c[ap_lo:ap_hi])),
        "apex_bend_power": float(np.max(bend_power[ap_lo:ap_hi])),
        "apex_turn_radius": float(min(20.0, (v[t_brk] ** 2) / max(a_c[t_brk], 0.5))),
    }


def partial_pearson(x: np.ndarray, y: np.ndarray, controls: np.ndarray) -> tuple[float, float]:
    """Compute partial Pearson r and two-sided p-value."""
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    controls = np.asarray(controls, dtype=np.float64)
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


def ols_nested_ftest(X_base: np.ndarray, X_add: np.ndarray, y: np.ndarray) -> dict[str, float]:
    """Exact OLS nested F-test comparing X_base vs [X_base, X_add]."""
    X_base = np.asarray(X_base, dtype=np.float64)
    X_add = np.asarray(X_add, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n = len(y)
    X_red = np.column_stack([np.ones(n), X_base])
    X_full = np.column_stack([X_red, X_add])
    b_red, _, _, _ = np.linalg.lstsq(X_red, y, rcond=None)
    b_full, _, _, _ = np.linalg.lstsq(X_full, y, rcond=None)
    rss_red = float(np.sum((y - X_red @ b_red) ** 2))
    rss_full = float(np.sum((y - X_full @ b_full) ** 2))
    tss = float(np.sum((y - np.mean(y)) ** 2))
    df1 = X_full.shape[1] - X_red.shape[1]
    df2 = n - X_full.shape[1]
    r2_red = 1.0 - rss_red / tss
    r2_full = 1.0 - rss_full / tss
    f_inc = ((rss_red - rss_full) / df1) / (rss_full / df2) if df2 > 0 and rss_full > 0 else np.nan
    p_inc = float(f_dist.sf(f_inc, df1, df2)) if not np.isnan(f_inc) else np.nan
    return {"r2_red": r2_red, "r2_full": r2_full, "delta_r2": r2_full - r2_red, "F_inc": float(f_inc), "p_inc": p_inc}


def cv_r2_compare(
    df: pd.DataFrame,
    base_cols: list[str],
    track_cols: list[str],
    target_col: str,
    cv_type: str = "LODO",
) -> tuple[float, float, float]:
    """Compute OOS R2 for base_cols vs base_cols + track_cols."""
    y = df[target_col].to_numpy(dtype=np.float64)
    if cv_type == "LODO":
        splits = list(LeaveOneGroupOut().split(df, y, df["draft_year"].to_numpy()))
    else:
        splits = list(RepeatedKFold(n_splits=5, n_repeats=10, random_state=42).split(df))
    alphas = np.logspace(0, 4, 25)
    r2s = []
    for cols in [base_cols, base_cols + track_cols]:
        X = df[cols].to_numpy(dtype=np.float64)
        yt_all, yp_all = [], []
        for tr, te in splits:
            pipe = Pipeline([("scaler", StandardScaler()), ("ridge", RidgeCV(alphas=alphas))])
            pipe.fit(X[tr], y[tr])
            preds = pipe.predict(X[te])
            yt_all.extend(y[te].tolist())
            yp_all.extend(preds.tolist())
        r2s.append(float(r2_score(yt_all, yp_all)))
    return r2s[0], r2s[1], r2s[1] - r2s[0]


def main() -> None:
    t0 = time.time()
    PROC_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/5] Loading tables and extracting all WR reps for physical completeness QC...")
    players = read_csv_fast(DATA_DIR / "players.csv")
    combine_results = read_csv_fast(DATA_DIR / "combine_results.csv")
    games = read_csv_fast(DATA_DIR / "games.csv")
    player_play = read_csv_fast(DATA_DIR / "player_play.csv")
    combine_tracking = read_csv_fast(DATA_DIR / "combine_tracking.csv")
    wr_game_v2 = pd.read_parquet(PROC_DIR / "wr_game_routes_v2.parquet")

    name_map = players.set_index("nfl_id")["display_name"].to_dict()
    wr_ids = set(combine_results.loc[combine_results["combine_position"] == "WR", "nfl_id"].astype(int))

    pf = combine_tracking[
        (combine_tracking["entity_type"] == "PLAYER") & (combine_tracking["nfl_id"].isin(wr_ids))
    ].copy()
    pf["drill_name"] = pf["drill_name"].replace(DRILL_NAME_MAP)
    pf = pf[pf["drill_name"].isin(ALL_7_DRILLS)].copy()
    pf["ts"] = pd.to_datetime(pf["time"], errors="coerce")
    pf = pf.sort_values(["drill_name", "event_id", "ts"]).reset_index(drop=True)

    ev_codes, _ = pd.factorize(pf["drill_name"].astype(str) + "|" + pf["event_id"].astype(str))
    starts = np.flatnonzero(np.concatenate(([True], ev_codes[1:] != ev_codes[:-1])))
    ends = np.concatenate((starts[1:], [len(pf)]))

    x_all = pf["x"].to_numpy(dtype=np.float64)
    y_all = pf["y"].to_numpy(dtype=np.float64)
    d_all = pf["dir"].to_numpy(dtype=np.float64)
    dn_all = pf["drill_name"].to_numpy()
    ev_all = pf["event_id"].to_numpy()
    nid_all = pf["nfl_id"].to_numpy(dtype=np.int64)
    yr_all = pf["draft_year"].to_numpy(dtype=np.int64)

    rep_rows = []
    for st, en in zip(starts, ends):
        dname = str(dn_all[st])
        nid = int(nid_all[st])
        yr = int(yr_all[st])
        ev = str(ev_all[st])
        feats = compute_rep_features(x_all[st:en], y_all[st:en], d_all[st:en])
        n_fr = feats["n_frames"]
        t_deg = feats["total_turn_deg"]
        ve = feats["v_entry"]

        if dname in HARD_STOP_DRILLS:
            min_n, min_turn = 40, 75.0
        else:
            min_n, min_turn = 28, 25.0

        reasons = []
        if n_fr < min_n:
            reasons.append(f"short_n({int(n_fr)})")
        if t_deg < min_turn:
            reasons.append(f"low_turn({t_deg:.1f})")
        if ve < 4.0:
            reasons.append(f"low_speed({ve:.1f})")

        feats["drill_name"] = dname
        feats["event_id"] = ev
        feats["nfl_id"] = nid
        feats["display_name"] = name_map.get(nid, str(nid))
        feats["draft_year"] = yr
        feats["passed_qc"] = len(reasons) == 0
        feats["fail_reason"] = ";".join(reasons)
        rep_rows.append(feats)

    reps_df = pd.DataFrame(rep_rows)

    qc_audit_rows = []
    for dname in ALL_7_DRILLS:
        sub = reps_df[reps_df["drill_name"] == dname]
        failed = sub[~sub["passed_qc"]]
        passed = sub[sub["passed_qc"]]
        ex_list = [f"{r['display_name']}({int(r['draft_year'])}: {r['fail_reason']})" for _, r in failed.head(3).iterrows()]
        qc_audit_rows.append(
            {
                "drill_name": dname,
                "family": "HARD_STOP" if dname in HARD_STOP_DRILLS else "SPEED_CUT",
                "total_reps": int(len(sub)),
                "failed_qc_reps": int(len(failed)),
                "passed_qc_reps": int(len(passed)),
                "wrs_retained": int(passed["nfl_id"].nunique()),
                "failed_examples": " | ".join(ex_list) if ex_list else "None",
            }
        )

    print("[2/5] Computing clean within-(drill, year) z-scores on QC-passed reps only...")
    clean_reps = reps_df[reps_df["passed_qc"]].copy()
    for m in KEY_METRICS:
        grp = clean_reps.groupby(["drill_name", "draft_year"])[m]
        mu = grp.transform("mean")
        sd = grp.transform("std").replace(0.0, np.nan)
        clean_reps[f"{m}_z"] = (clean_reps[m] - mu) / sd

    # Build unified composites and per-drill player tables
    wr_clean = pd.DataFrame({"nfl_id": sorted(wr_ids)})

    for dname in ALL_7_DRILLS:
        pref = SHORT_DRILL_PREFIX[dname]
        dsub = clean_reps[clean_reps["drill_name"] == dname].groupby("nfl_id", as_index=False)[
            [f"{m}_z" for m in KEY_METRICS]
        ].mean()
        dsub = dsub.rename(columns={f"{m}_z": f"{pref}_{m}_z" for m in KEY_METRICS})
        wr_clean = wr_clean.merge(dsub, on="nfl_id", how="left")

    hs_reps = clean_reps[clean_reps["drill_name"].isin(HARD_STOP_DRILLS)]
    hs_agg = hs_reps.groupby("nfl_id", as_index=False).agg(
        clean_hardstop_bci=("apex_bend_power_z", lambda s: float(-np.mean(s))),
        clean_hardstop_ac=("apex_ac_z", lambda s: float(-np.mean(s))),
        clean_hardstop_minv=("min_break_speed_z", lambda s: float(-np.mean(s))),
    )
    all_agg = clean_reps.groupby("nfl_id", as_index=False).agg(
        clean_allcut_bci=("apex_bend_power_z", lambda s: float(-np.mean(s))),
        clean_allcut_ac=("apex_ac_z", lambda s: float(-np.mean(s))),
        clean_allcut_minv=("min_break_speed_z", lambda s: float(-np.mean(s))),
        clean_n_qc_reps=("event_id", "size"),
    )
    cc_reps = clean_reps[clean_reps["drill_name"].isin(["COMEBACK_ROUTE_RIGHT", "CURL_ROUTE_RIGHT"])]
    cc_agg = cc_reps.groupby("nfl_id", as_index=False).agg(
        clean_comeback_curl_bci=("apex_bend_power_z", lambda s: float(-np.mean(s))),
        clean_comeback_curl_ac=("apex_ac_z", lambda s: float(-np.mean(s))),
    )

    wr_clean = wr_clean.merge(hs_agg, on="nfl_id", how="left").merge(all_agg, on="nfl_id", how="left").merge(cc_agg, on="nfl_id", how="left")
    wr_clean["clean_comeback_bci"] = -wr_clean["comeback_apex_bend_power_z"]
    wr_clean["clean_comeback_minv"] = -wr_clean["comeback_min_break_speed_z"]
    wr_clean["clean_curl_turn_radius_z"] = wr_clean["curl_apex_turn_radius_z"]
    wr_clean["clean_bci_comeback_curl_rad"] = (
        -wr_clean["comeback_apex_bend_power_z"] + wr_clean["curl_apex_turn_radius_z"]
    ) / 2.0

    wr_clean.to_parquet(PROC_DIR / "wr_combine_clean_qc.parquet", index=False)

    print("[3/5] Rebuilding gold-standard WR NFL outcomes...")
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

    r_agg = wr_p.groupby("nfl_id", as_index=False).agg(n_routes=("play_id", "size"), slot_rate=("is_slot_snap", "mean"))
    s_agg = sep_df.groupby("nfl_id", as_index=False).agg(n_sep_plays=("play_id", "size"), sep_oe_v2=("sep_oe_v2", "mean"))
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
    wr_out = (
        r_agg.merge(s_agg, on="nfl_id", how="inner")
        .merge(s_stop, on="nfl_id", how="left")
        .merge(s_cs, on="nfl_id", how="left")
        .merge(s_go, on="nfl_id", how="left")
    )
    wr_out["sep_oe_v2_eb"] = wr_out["sep_oe_v2"] * (wr_out["n_sep_plays"] / (wr_out["n_sep_plays"] + 50.0))

    master = (
        players[["nfl_id", "display_name", "draft_overall_pick"]]
        .merge(combine_results, on="nfl_id", how="inner")
        .query("combine_position == 'WR'")
        .merge(wr_clean, on="nfl_id", how="inner")
        .merge(wr_out, on="nfl_id", how="inner")
    )
    master["log_draft_pick"] = np.log1p(master["draft_overall_pick"].fillna(270.0))
    master["is_2024"] = (master["draft_year"] == 2024).astype(float)
    master["is_2025"] = (master["draft_year"] == 2025).astype(float)

    df30 = master[master["n_sep_plays"] >= 30].copy()
    q05, q95 = df30["sep_oe_v2"].quantile([0.05, 0.95])
    df30["sep_oe_v2_winsor"] = df30["sep_oe_v2"].clip(q05, q95)

    print("[4/5] Evaluating clean-rep candidate metrics head-to-head...")
    base_ctrls = ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025", "ngs_athleticism_score", "log_draft_pick"]
    candidates = [
        "clean_comeback_bci",
        "clean_hardstop_bci",
        "clean_allcut_bci",
        "clean_comeback_curl_bci",
        "clean_comeback_curl_ac",
        "clean_comeback_minv",
        "clean_allcut_minv",
        "clean_curl_turn_radius_z",
        "clean_bci_comeback_curl_rad",
    ]

    eval_rows = []
    for cand in candidates:
        sub = df30.dropna(subset=["sep_oe_v2", cand] + base_ctrls).reset_index(drop=True)
        if len(sub) < 25:
            continue
        r_all, p_all = partial_pearson(sub[cand].to_numpy(), sub["sep_oe_v2"].to_numpy(), sub[base_ctrls].to_numpy())
        r_eb, p_eb = partial_pearson(sub[cand].to_numpy(), sub["sep_oe_v2_eb"].to_numpy(), sub[base_ctrls].to_numpy())
        r_win, p_win = partial_pearson(sub[cand].to_numpy(), sub["sep_oe_v2_winsor"].to_numpy(), sub[base_ctrls].to_numpy())

        yr_r = {}
        for yr in [2023, 2024, 2025]:
            ys = sub[sub["draft_year"] == yr]
            yr_r[yr] = float(pearsonr(ys[cand], ys["sep_oe_v2"])[0]) if len(ys) >= 8 and ys[cand].std() > 1e-12 else np.nan

        ft = ols_nested_ftest(sub[base_ctrls].to_numpy(), sub[[cand]].to_numpy(), sub["sep_oe_v2"].to_numpy())
        l0, l1, dl = cv_r2_compare(sub, base_ctrls, [cand], "sep_oe_v2", cv_type="LODO")
        k0, k1, dk = cv_r2_compare(sub, base_ctrls, [cand], "sep_oe_v2", cv_type="RKF")

        # Subgroups: >=100 sep plays, 3-cone opt-outs, route specificity
        sub100 = sub[sub["n_sep_plays"] >= 100]
        r_100, p_100 = partial_pearson(sub100[cand].to_numpy(), sub100["sep_oe_v2"].to_numpy(), sub100[base_ctrls].to_numpy()) if len(sub100) >= 20 else (np.nan, np.nan)
        opt = sub[sub["three_cone"].isna()]
        r_opt, p_opt = partial_pearson(opt[cand].to_numpy(), opt["sep_oe_v2"].to_numpy(), opt[base_ctrls].to_numpy()) if len(opt) >= 20 else (np.nan, np.nan)

        sub_stop = sub[sub["n_sep_stop"] >= 15].dropna(subset=["sep_oe_stop"])
        r_stop, p_stop = partial_pearson(sub_stop[cand].to_numpy(), sub_stop["sep_oe_stop"].to_numpy(), sub_stop[base_ctrls].to_numpy())
        sub_cs = sub[sub["n_sep_cs"] >= 15].dropna(subset=["sep_oe_cross_slant"])
        r_cs, p_cs = partial_pearson(sub_cs[cand].to_numpy(), sub_cs["sep_oe_cross_slant"].to_numpy(), sub_cs[base_ctrls].to_numpy())
        sub_go = sub[sub["n_sep_go"] >= 10].dropna(subset=["sep_oe_go"])
        r_go, p_go = partial_pearson(sub_go[cand].to_numpy(), sub_go["sep_oe_go"].to_numpy(), sub_go[base_ctrls].to_numpy())

        eval_rows.append(
            {
                "metric": cand,
                "n": int(len(sub)),
                "partial_r": round(r_all, 4),
                "partial_p": round(p_all, 5),
                "eb_r": round(r_eb, 4),
                "winsor_r": round(r_win, 4),
                "r_2023": round(yr_r[2023], 3),
                "r_2024": round(yr_r[2024], 3),
                "r_2025": round(yr_r[2025], 3),
                "F_inc": round(ft["F_inc"], 3),
                "p_inc": round(ft["p_inc"], 5),
                "lodo_r2_base": round(l0, 4),
                "lodo_r2_full": round(l1, 4),
                "delta_lodo_r2": round(dl, 4),
                "rkf_r2_full": round(k1, 4),
                "delta_rkf_r2": round(dk, 4),
                "r_ge100": round(r_100, 4),
                "p_ge100": round(p_100, 5),
                "optout_r": round(r_opt, 4),
                "optout_p": round(p_opt, 5),
                "r_stop": round(r_stop, 4),
                "p_stop": round(p_stop, 4),
                "r_cross_slant": round(r_cs, 4),
                "p_cross_slant": round(p_cs, 4),
                "r_go_negctrl": round(r_go, 4),
                "p_go_negctrl": round(p_go, 4),
            }
        )

    eval_df = pd.DataFrame(eval_rows).sort_values("partial_p").reset_index(drop=True)

    print("[5/5] Running 1,000x within-year permutation tests for top 3 clean candidates...")
    rng = np.random.default_rng(42)
    top3_cands = eval_df["metric"].head(3).tolist()
    perm_rows = []
    for cand in top3_cands:
        sub = df30.dropna(subset=["sep_oe_v2", cand] + base_ctrls).reset_index(drop=True)
        yr_idx = [np.flatnonzero(sub["draft_year"].to_numpy() == yr) for yr in [2023, 2024, 2025]]
        X_base = sub[base_ctrls].to_numpy(dtype=np.float64)
        for target in ["sep_oe_v2", "sep_oe_v2_eb"]:
            y_arr = sub[target].to_numpy(dtype=np.float64)
            orig = sub[cand].to_numpy(dtype=np.float64)
            obs_f = ols_nested_ftest(X_base, orig[:, None], y_arr)["F_inc"]
            _, obs_l, _ = cv_r2_compare(sub, base_ctrls, [cand], target, cv_type="LODO")

            f_ge, l_ge = 0, 0
            sub_p = sub.copy()
            for _ in range(1000):
                perm = orig.copy()
                for idxs in yr_idx:
                    perm[idxs] = orig[rng.permutation(idxs)]
                if ols_nested_ftest(X_base, perm[:, None], y_arr)["F_inc"] >= obs_f:
                    f_ge += 1
                sub_p[cand] = perm
                _, l_val, _ = cv_r2_compare(sub_p, base_ctrls, [cand], target, cv_type="LODO")
                if l_val >= obs_l:
                    l_ge += 1
            perm_rows.append(
                {
                    "metric": cand,
                    "target": target,
                    "n": int(len(sub)),
                    "obs_F_inc": round(obs_f, 3),
                    "perm_p_F_inc": round((f_ge + 1) / 1001, 4),
                    "obs_lodo_r2": round(obs_l, 4),
                    "perm_p_lodo_r2": round((l_ge + 1) / 1001, 4),
                }
            )

    payload = {
        "qc_audit": qc_audit_rows,
        "clean_metric_evaluation": eval_df.to_dict(orient="records"),
        "permutation_tests": perm_rows,
    }
    with open(REPORTS_DIR / "phase4a_bis_clean_rep_audit.json", "w", encoding="utf-8") as f:
        json.dump(to_native(payload), f, indent=2)

    lines = [
        "# Phase 4A-bis: Truncated-Rep QC Audit & Clean WR Break-Physics Verification",
        "",
        "## 1. Physical Completeness QC Audit (All 7 WR Breaking Drills)",
        "- **HARD_STOP rules**: `n_frames >= 40` (>= 4.0s), `total_turn_deg >= 75.0`, `v_entry >= 4.0 yd/s`",
        "- **SPEED_CUT rules**: `n_frames >= 28` (>= 2.8s), `total_turn_deg >= 25.0`, `v_entry >= 4.0 yd/s`",
        "",
        md_table(pd.DataFrame(qc_audit_rows), float_fmt=".0f"),
        "",
        "## 2. Clean-Rep Head-to-Head Evaluation (QC-Passed Reps Only, Within-Drill-Year Z-Scored)",
        md_table(eval_df, float_fmt=".4f"),
        "",
        "## 3. 1,000-Iteration Within-Year Permutation Tests (Top 3 Clean Candidates)",
        md_table(pd.DataFrame(perm_rows), float_fmt=".4f"),
        "",
    ]
    md_text = "\n".join(lines).replace("\u2014", "-").replace("\u2013", "-")
    with open(REPORTS_DIR / "phase4a_bis_clean_rep_audit.md", "w", encoding="utf-8") as f:
        f.write(md_text)

    print(f"\n=== PHASE 4A-BIS COMPLETE in {time.time() - t0:.1f}s ===")
    print("QC AUDIT SUMMARY:")
    print(pd.DataFrame(qc_audit_rows)[["drill_name", "total_reps", "failed_qc_reps", "passed_qc_reps", "wrs_retained"]].to_string(index=False))
    print("\nCLEAN METRIC EVALUATION:")
    print(eval_df[["metric", "n", "partial_r", "partial_p", "r_2023", "r_2024", "r_2025", "delta_lodo_r2", "delta_rkf_r2", "r_stop", "r_cross_slant", "r_go_negctrl"]].to_string(index=False))
    print("\nPERMUTATION TESTS:")
    print(pd.DataFrame(perm_rows).to_string(index=False))


if __name__ == "__main__":
    main()
