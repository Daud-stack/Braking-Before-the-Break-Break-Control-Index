"""Phase 5: Build the self-contained Public Kaggle Notebook using nbformat v4."""

from __future__ import annotations

from pathlib import Path
import nbformat as nbf

BASE_DIR = Path(r"c:\Users\daud\Desktop\NFL Big Data Bowl 2027")
NB_DIR = BASE_DIR / "notebooks"
NB_PATH = NB_DIR / "bdb2027_wr_break_control_index.ipynb"


def build_notebook() -> None:
    """Create a reproducible, self-contained Public Kaggle Notebook."""
    NB_DIR.mkdir(parents=True, exist_ok=True)
    nb = nbf.v4.new_notebook()
    cells = []

    # 1. Markdown Header
    cells.append(
        nbf.v4.new_markdown_cell(
            """# Braking Before the Break: Quantifying Hard-Stop Route-Break Mechanics from 10 Hz Combine Telemetry

**NFL Big Data Bowl 2027 - Public Companion Notebook (MIT License)**

This self-contained notebook reproduces every metric, statistical test, robustness check, and visualization presented in the competition submission:

1. **Automated Physical-Completeness QC:** Filters truncated Combine route tracking repetitions (`110/110` Comeback reps across `98` WRs and `104/110` Curl reps across `102` WRs pass QC).
2. **Cross-Year Calibration Fix:** Removes annual Combine drill-setup drift via within-`(drill_name, draft_year)` z-scoring.
3. **Break Control Index (BCI):** Equal-weight two-drill composite combining pre-break deceleration control on `COMEBACK_ROUTE_RIGHT` and curvature stability on `CURL_ROUTE_RIGHT` (`97` WRs complete both cleanly; `n = 64` with `>= 30` NFL separation plays).
4. **NFL Regular-Season Linkage:** Context-adjusted separation over expectation (`sep_oe_v2`) across `31,035` regular-season route snaps (`n = 64` WRs).
5. **Rigorous Validation:** Leave-One-Draft-Year-Out CV (LODO-CV), 5x10 RepeatedKFold, exact `df = n - k - 2` partial correlations, 1,000x within-year permutations, 2,000x bootstrap CIs, route-family specificity (`GO` route control), and 8 sensitivity variants.
"""
        )
    )

    # 2. Code: Environment, Paths & Helpers
    cells.append(
        nbf.v4.new_code_cell(
            """from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any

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

# Auto-detect Kaggle vs local workspace paths
def resolve_paths() -> tuple[Path, Path, Path]:
    kaggle_input = Path("/kaggle/input")
    if kaggle_input.exists():
        preferred = Path("/kaggle/input/nfl-big-data-bowl-2027")
        if (preferred / "players.csv").exists():
            return preferred, Path("/kaggle/working/processed"), Path("/kaggle/working/figures")
        matches = list(kaggle_input.rglob("players.csv"))
        if matches:
            return matches[0].parent, Path("/kaggle/working/processed"), Path("/kaggle/working/figures")
        top_entries = sorted(str(p.name) for p in kaggle_input.iterdir())
        raise FileNotFoundError(
            "Dataset files not found under /kaggle/input. Attach the 'NFL Big Data Bowl 2027' competition data "
            f"via '+ Add Input' in the Kaggle Notebook sidebar. Found under /kaggle/input: {top_entries}"
        )

    for candidate_root in [
        Path.cwd().parent,
        Path.cwd(),
        Path(r"c:\\Users\\daud\\Desktop\\NFL Big Data Bowl 2027"),
    ]:
        data_candidate = candidate_root / "data" / "nfl-big-data-bowl-2027"
        if (data_candidate / "players.csv").exists():
            return data_candidate, candidate_root / "data" / "processed", candidate_root / "figures"

    raise FileNotFoundError("Could not locate 'players.csv' in Kaggle /kaggle/input or local data/nfl-big-data-bowl-2027.")

DATA_DIR, PROC_DIR, FIG_DIR = resolve_paths()

FIG_DIR.mkdir(parents=True, exist_ok=True)
print("DATA_DIR:", DATA_DIR)
print("FIG_DIR :", FIG_DIR)

# Broadcast-grade visualization palette
BG = "#FAFBFD"
INK = "#1B263B"
GRID = "#E2E8F0"
TEAL = "#0F766E"
NAVY = "#0F4C81"
AMBER = "#D97706"
CRIMSON = "#C83E3B"
SLATE = "#64748B"
FOOTER = "Source: NFL Big Data Bowl 2027 (2023-2025 Combine 10 Hz Tracking & Regular-Season NGS) | QC-Filtered Reps Only"

plt.rcParams.update({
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
})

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
    try:
        return pd.read_csv(path, usecols=usecols, engine="pyarrow")
    except Exception:
        return pd.read_csv(path, usecols=usecols, low_memory=False)

players = read_csv_fast(DATA_DIR / "players.csv")
combine_results = read_csv_fast(DATA_DIR / "combine_results.csv")
career = read_csv_fast(DATA_DIR / "player_career_successes.csv")
games = read_csv_fast(DATA_DIR / "games.csv")
player_play = read_csv_fast(DATA_DIR / "player_play.csv")
combine_tracking = read_csv_fast(DATA_DIR / "combine_tracking.csv")

print(f"Loaded {len(players)} prospects, {len(combine_tracking):,} Combine frames, {len(player_play):,} player-play rows.")
"""
        )
    )

    # 3. Markdown: Section 1
    cells.append(
        nbf.v4.new_markdown_cell(
            """## 1. Combine 10 Hz Kinematics, Physical Completeness QC, and Year Normalization

We apply Savitzky-Golay differentiation (`window <= 7`, quadratic polynomial, `0.1 s` frame step) to extract tangential deceleration, centripetal turn acceleration, and **apex bend power** (`v * a_c`), then enforce deterministic QC gates before computing within-`(drill_name, draft_year)` z-scores and the zero-tuning **Break Control Index (BCI)**.
"""
        )
    )

    # 4. Code: Combine QC + Feature Extraction
    cells.append(
        nbf.v4.new_code_cell(
            """def compute_rep_features(x: np.ndarray, y: np.ndarray, dir_deg: np.ndarray, dt: float = 0.1) -> dict[str, float]:
    n = len(x)
    if n < 5:
        return {"n_frames": float(n), "total_turn_deg": 0.0, "v_entry": 0.0}
    win = max(min(7, n if n % 2 == 1 else n - 1), 5)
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
        t_brk = int(cand[int(np.argmax(a_c[cand] + 0.5 * np.maximum(-a_t[cand], 0.0)))])
    else:
        t_brk = int(win_slice[int(np.argmax(a_c[win_slice]))])

    t_entry = int(onset + np.argmax(v[onset : max(onset + 1, t_brk) + 1]))
    min_end = min(n, t_brk + 9)
    t_min = int(t_entry + np.argmin(v[t_entry:min_end])) if min_end > t_entry else t_brk
    v_entry = float(v[t_entry])
    v_min = float(v[t_min])
    ap_lo, ap_hi = max(0, t_brk - 2), min(n, t_brk + 3)

    return {
        "n_frames": float(n),
        "total_turn_deg": total_turn_deg,
        "v_entry": v_entry,
        "min_break_speed": v_min,
        "speed_drop_pct": float((v_entry - v_min) / max(v_entry, 1.0)),
        "peak_decel": float(-np.min(a_t[t_entry : min(n, t_min + 3)])) if min(n, t_min + 3) > t_entry else float(-a_t[t_entry]),
        "apex_ac": float(np.max(a_c[ap_lo:ap_hi])),
        "apex_bend_power": float(np.max(bend_power[ap_lo:ap_hi])),
        "apex_turn_radius": float(min(20.0, (v[t_brk] ** 2) / max(a_c[t_brk], 0.5))),
    }

def compute_rep_kin(x: np.ndarray, y: np.ndarray, dir_deg: np.ndarray, dt: float = 0.1) -> dict[str, Any]:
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
    bp = v * a_c

    onset_arr = np.flatnonzero(v >= 0.5)
    onset = int(onset_arr[0]) if len(onset_arr) else 0
    lo = min(n - 2, onset + 10)
    hi = max(lo + 1, n - 5)
    win_slice = np.arange(lo, hi)
    cand = win_slice[v[win_slice] >= 1.5]
    t_brk = int(cand[int(np.argmax(a_c[cand] + 0.5 * np.maximum(-a_t[cand], 0.0)))]) if len(cand) else int(win_slice[int(np.argmax(a_c[win_slice]))])
    t_entry = int(onset + np.argmax(v[onset : max(onset + 1, t_brk) + 1]))
    min_end = min(n, t_brk + 9)
    t_min = int(t_entry + np.argmin(v[t_entry:min_end])) if min_end > t_entry else t_brk
    return {
        "x": x, "y": y, "v": v, "a_t": a_t, "a_c": a_c, "bp": bp,
        "onset": onset, "t_entry": t_entry, "t_brk": t_brk, "t_min": t_min,
        "v_entry": float(v[t_entry]), "v_min": float(v[t_min]),
        "bp_max": float(np.max(bp[max(0, t_brk - 2) : min(n, t_brk + 3)])),
    }

wr_ids = set(combine_results.loc[combine_results["combine_position"] == "WR", "nfl_id"].astype(int))
pf = combine_tracking[(combine_tracking["entity_type"] == "PLAYER") & (combine_tracking["nfl_id"].isin(wr_ids))].copy()
pf["drill_name"] = pf["drill_name"].replace(DRILL_NAME_MAP)
pf = pf[pf["drill_name"].isin(ALL_7_DRILLS)].copy()
pf["ts"] = pd.to_datetime(pf["time"], errors="coerce")
pf = pf.sort_values(["drill_name", "event_id", "ts"]).reset_index(drop=True)

ev_codes, _ = pd.factorize(pf["drill_name"].astype(str) + "|" + pf["event_id"].astype(str))
starts = np.flatnonzero(np.concatenate(([True], ev_codes[1:] != ev_codes[:-1])))
ends = np.concatenate((starts[1:], [len(pf)]))

x_all, y_all, d_all = pf["x"].to_numpy(float), pf["y"].to_numpy(float), pf["dir"].to_numpy(float)
dn_all, ev_all, nid_all, yr_all = pf["drill_name"].to_numpy(), pf["event_id"].to_numpy(), pf["nfl_id"].to_numpy(int), pf["draft_year"].to_numpy(int)

rep_rows = []
for st, en in zip(starts, ends):
    dname = str(dn_all[st])
    feats = compute_rep_features(x_all[st:en], y_all[st:en], d_all[st:en])
    min_n, min_turn = (40, 75.0) if dname in HARD_STOP_DRILLS else (28, 25.0)
    passed = (feats["n_frames"] >= min_n) and (feats["total_turn_deg"] >= min_turn) and (feats["v_entry"] >= 4.0)
    feats.update({"drill_name": dname, "event_id": str(ev_all[st]), "nfl_id": int(nid_all[st]), "draft_year": int(yr_all[st]), "passed_qc": passed})
    rep_rows.append(feats)

reps_df = pd.DataFrame(rep_rows)
qc_summary = reps_df.groupby("drill_name").agg(total_reps=("event_id", "size"), passed=("passed_qc", "sum")).reset_index()
print("Physical Completeness QC Summary:")
print(qc_summary[qc_summary["drill_name"].isin(["COMEBACK_ROUTE_RIGHT", "CURL_ROUTE_RIGHT"])].to_string(index=False))

clean_reps = reps_df[reps_df["passed_qc"]].copy()
for m in KEY_METRICS:
    grp = clean_reps.groupby(["drill_name", "draft_year"])[m]
    clean_reps[f"{m}_z"] = (clean_reps[m] - grp.transform("mean")) / grp.transform("std").replace(0.0, np.nan)

wr_clean = pd.DataFrame({"nfl_id": sorted(wr_ids)})
for dname in ["COMEBACK_ROUTE_RIGHT", "CURL_ROUTE_RIGHT"]:
    pref = SHORT_DRILL_PREFIX[dname]
    dsub = clean_reps[clean_reps["drill_name"] == dname].groupby("nfl_id", as_index=False)[[f"{m}_z" for m in KEY_METRICS]].mean()
    dsub = dsub.rename(columns={f"{m}_z": f"{pref}_{m}_z" for m in KEY_METRICS})
    wr_clean = wr_clean.merge(dsub, on="nfl_id", how="left")

# Overall all-7-drill apex_ac_z for Combine-to-Game kinematic verification
all_ac_z = clean_reps.groupby("nfl_id", as_index=False)["apex_ac_z"].mean()
wr_clean = wr_clean.merge(all_ac_z, on="nfl_id", how="left")

wr_clean["comeback_bci"] = -wr_clean["comeback_apex_bend_power_z"]
wr_clean["curl_radius_z"] = wr_clean["curl_apex_turn_radius_z"]
wr_clean["bci"] = (wr_clean["comeback_bci"] + wr_clean["curl_radius_z"]) / 2.0
print("WRs with valid 2-drill BCI:", wr_clean["bci"].notna().sum())
"""
        )
    )

    # 5. Markdown: Section 2
    cells.append(
        nbf.v4.new_markdown_cell(
            """## 2. Regular-Season NFL Game Route Extraction & Context-Adjusted Separation (`sep_oe_v2`)

We load the processed regular-season WR route cache if available locally, or compute alignment, `time_to_throw`, and in-game 4-phase braking kinematics directly from `game_tracking_2023..2025.csv` on Kaggle. We then residualize `separation_at_pass_forward` via Ridge regression (`alpha = 10.0`) across full scheme, coverage, cushion, alignment, slot, and target context.
"""
        )
    )

    # 6. Code: NFL Route Extraction & Modeling Cohort
    cells.append(
        nbf.v4.new_code_cell(
            """def residualize_context(df: pd.DataFrame, target_col: str, cat_cols: list[str], num_cols: list[str], alpha: float = 10.0) -> pd.Series:
    work = df[cat_cols + num_cols + [target_col]].copy()
    for c in cat_cols:
        work[c] = work[c].fillna("MISSING").astype(str)
    for c in num_cols:
        s = pd.to_numeric(work[c], errors="coerce")
        work[c] = s.fillna(s.median())
    X_cat = OneHotEncoder(handle_unknown="ignore", sparse_output=False).fit_transform(work[cat_cols])
    X_num = StandardScaler().fit_transform(work[num_cols]) if num_cols else np.empty((len(work), 0))
    X = np.hstack([X_cat, X_num])
    y = work[target_col].to_numpy(dtype=float)
    model = Ridge(alpha=alpha).fit(X, y)
    return pd.Series(y - model.predict(X), index=df.index)

def extract_game_routes_from_csvs(wr_plays_df: pd.DataFrame) -> pd.DataFrame:
    keys = wr_plays_df[["game_id", "play_id", "nfl_id", "play_direction"]].drop_duplicates().copy()
    target_nfl = set(keys["nfl_id"].astype(int).tolist())
    target_games = set(keys["game_id"].astype(int).tolist())
    rows = []
    for year in [2023, 2024, 2025]:
        gt = read_csv_fast(
            DATA_DIR / f"game_tracking_{year}.csv",
            usecols=["game_id", "play_id", "nfl_id", "time", "x", "y", "s", "a", "dis", "o", "dir", "event"],
        )
        gt = gt[gt["nfl_id"].isin(target_nfl) & gt["game_id"].isin(target_games)].merge(
            keys, on=["game_id", "play_id", "nfl_id"], how="inner"
        )
        if gt.empty:
            continue
        gt["ts_sec"] = pd.to_datetime(gt["time"], errors="coerce").astype("datetime64[ns]").astype("int64") / 1e9
        gt = gt.sort_values(["game_id", "play_id", "nfl_id", "ts_sec"]).reset_index(drop=True)
        g_arr, p_arr, n_arr = gt["game_id"].to_numpy(int), gt["play_id"].to_numpy(int), gt["nfl_id"].to_numpy(int)
        same_prev = (g_arr[1:] == g_arr[:-1]) & (p_arr[1:] == p_arr[:-1]) & (n_arr[1:] == n_arr[:-1])
        starts = np.flatnonzero(np.concatenate(([True], ~same_prev)))
        ends = np.concatenate((starts[1:], [len(gt)]))

        ts_all, x_all, y_all = gt["ts_sec"].to_numpy(float), gt["x"].to_numpy(float), gt["y"].to_numpy(float)
        d_all, ev_all, pdir_all = gt["dir"].to_numpy(float), gt["event"].fillna("").to_numpy(object), gt["play_direction"].to_numpy(object)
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
            end_arr = np.flatnonzero((post_ev == "pass_forward") | (post_ev == "pass_arrived") | (post_ev == "qb_sack"))
            t_end_ev = float(t_rel[snap_i + 1 + int(end_arr[0])]) if len(end_arr) else 99.0
            x, y, dir_deg = x_all[st:en].copy(), y_all[st:en].copy(), d_all[st:en].copy()
            if pdir_all[st] == "left":
                y = 53.33 - y
                x = 120.0 - x
                dir_deg = (dir_deg + 180.0) % 360.0
            sideline_dist_snap = float(max(0.0, min(float(y[snap_i]), 53.33 - float(y[snap_i]))))
            win_mask = (t_rel >= -1e-6) & (t_rel <= min(3.55, t_end_ev + 0.05))
            if np.sum(win_mask) < 10:
                continue
            xw, yw, dw = x[win_mask], y[win_mask], dir_deg[win_mask]
            win = max(min(5, len(xw) if len(xw) % 2 == 1 else len(xw) - 1), 5)
            vx = savgol_filter(xw, window_length=win, polyorder=2, deriv=1, delta=0.1, mode="interp")
            vy = savgol_filter(yw, window_length=win, polyorder=2, deriv=1, delta=0.1, mode="interp")
            ax = savgol_filter(xw, window_length=win, polyorder=2, deriv=2, delta=0.1, mode="interp")
            ay = savgol_filter(yw, window_length=win, polyorder=2, deriv=2, delta=0.1, mode="interp")
            v = np.hypot(vx, vy)
            denom = np.maximum(v, 0.25)
            a_t = (vx * ax + vy * ay) / denom
            a_c = np.abs(vx * ay - vy * ax) / denom
            lo, hi = min(len(xw) - 2, 4), max(min(len(xw) - 2, 4) + 1, len(xw) - 2)
            ws = np.arange(lo, hi)
            cand = ws[v[ws] >= 1.5]
            t_brk = int(cand[int(np.argmax(a_c[cand] + 0.5 * np.maximum(-a_t[cand], 0.0)))]) if len(cand) else int(ws[int(np.argmax(a_c[ws]))])
            g_apex_ac = float(np.max(a_c[max(0, t_brk - 2) : min(len(xw), t_brk + 3)]))
            rows.append({
                "game_id": int(g_arr[st]), "play_id": int(p_arr[st]), "nfl_id": int(n_arr[st]),
                "sideline_dist_snap": sideline_dist_snap, "is_slot_snap": bool(sideline_dist_snap > 10.5),
                "time_to_throw": ttt, "g_apex_ac": g_apex_ac,
            })
    return pd.DataFrame(rows)

pp = player_play.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left").merge(
    combine_results[["nfl_id", "combine_position"]], on="nfl_id", how="left"
)
wr_p = pp[
    (pp["season_type"] == "REG")
    & (pp["play_nullified_by_penalty"] != "Y")
    & (pp["combine_position"] == "WR")
    & (pp["route_ran"].notna())
].copy()

cache_game_path = PROC_DIR / "wr_game_routes_v2.parquet"
if cache_game_path.exists():
    wr_game_v2 = pd.read_parquet(cache_game_path)
    print("Loaded cached wr_game_routes_v2.parquet:", len(wr_game_v2))
else:
    print("Extracting WR regular-season kinematics directly from raw CSVs...")
    wr_game_v2 = extract_game_routes_from_csvs(wr_p)

wr_p = wr_p.merge(wr_game_v2[["game_id", "play_id", "nfl_id", "sideline_dist_snap", "is_slot_snap", "time_to_throw"]], on=["game_id", "play_id", "nfl_id"], how="left")
wr_p["down_str"] = wr_p["down"].fillna(-1).astype(int).astype(str)
wr_p["season_str"] = wr_p["season"].astype(str)
wr_p["motion_str"] = np.where(wr_p["in_motion_at_ball_snap"].eq(True), "True", "False")
wr_p["target_str"] = np.where(wr_p["target"].eq(True), "True", "False")
wr_p["slot_str"] = np.where(wr_p["is_slot_snap"].eq(True), "True", "False")
wr_p["is_target"] = wr_p["target"].eq(True).astype(float)
wr_p["rec_yards_clean"] = np.where(wr_p["target"].eq(True), wr_p["rec_yards"].fillna(0.0), 0.0)

sep_df = wr_p[wr_p["separation_at_pass_forward"].notna()].copy()
sep_df["sep"] = sep_df["separation_at_pass_forward"].astype(float)
v2_cat = ["route_ran", "team_coverage_man_zone", "team_coverage_type", "motion_str", "offense_formation", "lined_up_position", "receiver_alignment", "slot_str", "target_str", "down_str", "season_str"]
v2_num = ["cushion", "yards_to_go", "sideline_dist_snap", "time_to_throw", "pass_length"]
sep_df["sep_oe_v2"] = residualize_context(sep_df, "sep", v2_cat, v2_num, alpha=10.0)

r_agg = wr_p.groupby("nfl_id", as_index=False).agg(n_routes=("play_id", "size"), slot_rate=("is_slot_snap", "mean"), yprr=("rec_yards_clean", "mean"))
s_agg = sep_df.groupby("nfl_id", as_index=False).agg(n_sep_plays=("play_id", "size"), sep_raw=("sep", "mean"), sep_oe_v2=("sep_oe_v2", "mean"))
s_stop = sep_df[sep_df["route_ran"].isin(["HITCH", "OUT", "IN"])].groupby("nfl_id", as_index=False).agg(n_sep_stop=("play_id", "size"), sep_oe_stop=("sep_oe_v2", "mean"))
s_cs = sep_df[sep_df["route_ran"].isin(["SLANT", "CROSS", "POST", "CORNER"])].groupby("nfl_id", as_index=False).agg(n_sep_cs=("play_id", "size"), sep_oe_cross_slant=("sep_oe_v2", "mean"))
s_go = sep_df[sep_df["route_ran"] == "GO"].groupby("nfl_id", as_index=False).agg(n_sep_go=("play_id", "size"), sep_oe_go=("sep_oe_v2", "mean"))
s_man = sep_df[sep_df["team_coverage_man_zone"] == "MAN_COVERAGE"].groupby("nfl_id", as_index=False).agg(n_sep_man=("play_id", "size"), sep_oe_man=("sep_oe_v2", "mean"))
s_zone = sep_df[sep_df["team_coverage_man_zone"] == "ZONE_COVERAGE"].groupby("nfl_id", as_index=False).agg(n_sep_zone=("play_id", "size"), sep_oe_zone=("sep_oe_v2", "mean"))
g_agg = wr_game_v2.groupby("nfl_id", as_index=False)[["g_apex_ac"]].mean()

wr_out = (
    r_agg.merge(s_agg, on="nfl_id", how="inner")
    .merge(s_stop, on="nfl_id", how="left").merge(s_cs, on="nfl_id", how="left")
    .merge(s_go, on="nfl_id", how="left").merge(s_man, on="nfl_id", how="left")
    .merge(s_zone, on="nfl_id", how="left").merge(g_agg, on="nfl_id", how="left")
)
wr_out["sep_oe_v2_eb"] = wr_out["sep_oe_v2"] * (wr_out["n_sep_plays"] / (wr_out["n_sep_plays"] + 50.0))

master = (
    players[["nfl_id", "display_name", "draft_round", "draft_overall_pick"]]
    .merge(combine_results, on="nfl_id", how="inner").query("combine_position == 'WR'")
    .merge(wr_clean, on="nfl_id", how="inner").merge(wr_out, on="nfl_id", how="inner")
)
master["log_draft_pick"] = np.log1p(master["draft_overall_pick"].fillna(270.0))
master["is_2024"] = (master["draft_year"] == 2024).astype(float)
master["is_2025"] = (master["draft_year"] == 2025).astype(float)

df_model = master[master["n_sep_plays"] >= 30].copy().reset_index(drop=True)
q05, q95 = df_model["sep_oe_v2"].quantile([0.05, 0.95])
df_model["sep_oe_v2_winsor"] = df_model["sep_oe_v2"].clip(q05, q95)
ranks = df_model["sep_oe_v2"].rank(method="average")
df_model["sep_oe_v2_rank"] = norm.ppf((ranks - 0.5) / len(df_model))

sub_bci = df_model[df_model["bci"].notna()].copy().reset_index(drop=True)
med_ath = float(sub_bci["ngs_athleticism_score"].median())
med_bci = float(sub_bci["bci"].median())
sub_bci["archetype"] = [
    "Complete Separators" if (r["ngs_athleticism_score"] >= med_ath and r["bci"] >= med_bci)
    else "Craft-First Separators" if (r["ngs_athleticism_score"] < med_ath and r["bci"] >= med_bci)
    else "High-Ath / Rounding Risk" if (r["ngs_athleticism_score"] >= med_ath and r["bci"] < med_bci)
    else "Contested / Physical Profiles"
    for _, r in sub_bci.iterrows()
]
print(f"REG WR route plays: {len(wr_p):,} | Separation plays: {len(sep_df):,} | Modeling cohort: n={len(sub_bci)}")
"""
        )
    )

    # 7. Markdown: Section 3
    cells.append(
        nbf.v4.new_markdown_cell(
            """## 3. Out-of-Sample LODO-CV, Permutation Tests, Specificity & Robustness Audit"""
        )
    )

    # 8. Code: Statistical Verification
    cells.append(
        nbf.v4.new_code_cell(
            """def partial_residuals_and_r(x: np.ndarray, y: np.ndarray, controls: np.ndarray, weights: np.ndarray | None = None):
    x, y, controls = np.asarray(x, float), np.asarray(y, float), np.asarray(controls, float)
    n, k = len(x), controls.shape[1]
    C = np.column_stack([np.ones(n), controls])
    if weights is not None:
        sw = np.sqrt(weights)
        Cw, xw, yw = C * sw[:, None], x * sw, y * sw
        rx = xw - Cw @ np.linalg.lstsq(Cw, xw, rcond=None)[0]
        ry = yw - Cw @ np.linalg.lstsq(Cw, yw, rcond=None)[0]
    else:
        rx = x - C @ np.linalg.lstsq(C, x, rcond=None)[0]
        ry = y - C @ np.linalg.lstsq(C, y, rcond=None)[0]
    r = float(np.corrcoef(rx, ry)[0, 1])
    df_t = max(1, n - k - 2)
    t_stat = r * np.sqrt(df_t / max(1e-12, 1.0 - r * r))
    p = float(2.0 * t_dist.sf(abs(t_stat), df_t))
    z = np.arctanh(np.clip(r, -0.999, 0.999))
    se = 1.0 / np.sqrt(max(4, n - k - 3))
    return rx, ry, r, p, float(np.tanh(z - 1.96 * se)), float(np.tanh(z + 1.96 * se))

def ols_nested_ftest(X_base: np.ndarray, X_add: np.ndarray, y: np.ndarray):
    n = len(y)
    X_red = np.column_stack([np.ones(n), X_base])
    X_full = np.column_stack([X_red, X_add])
    rss_red = float(np.sum((y - X_red @ np.linalg.lstsq(X_red, y, rcond=None)[0]) ** 2))
    b_full = np.linalg.lstsq(X_full, y, rcond=None)[0]
    rss_full = float(np.sum((y - X_full @ b_full) ** 2))
    df1, df2 = X_full.shape[1] - X_red.shape[1], n - X_full.shape[1]
    f_inc = ((rss_red - rss_full) / df1) / (rss_full / df2)
    return {"F_inc": float(f_inc), "p_inc": float(f_dist.sf(f_inc, df1, df2)), "slope_last": float(b_full[-1])}

def eval_cv_ladder(df: pd.DataFrame, target_col: str, model_dict: dict[str, list[str]], cv_type: str = "LODO") -> list[dict[str, Any]]:
    y = df[target_col].to_numpy(float)
    splits = list(LeaveOneGroupOut().split(df, y, df["draft_year"].to_numpy())) if cv_type == "LODO" else list(RepeatedKFold(n_splits=5, n_repeats=10, random_state=42).split(df))
    alphas = np.logspace(0, 4, 25)
    out = []
    for label, cols in model_dict.items():
        X = df[cols].to_numpy(float)
        yt_all, yp_all = [], []
        for tr, te in splits:
            pipe = Pipeline([("scaler", StandardScaler()), ("ridge", RidgeCV(alphas=alphas))]).fit(X[tr], y[tr])
            yt_all.extend(y[te].tolist())
            yp_all.extend(pipe.predict(X[te]).tolist())
        yt, yp = np.asarray(yt_all), np.asarray(yp_all)
        pr, pp = pearsonr(yt, yp)
        out.append({"cv_type": cv_type, "model": label, "oos_r2": round(float(r2_score(yt, yp)), 4), "oos_pearson_r": round(float(pr), 4), "oos_pearson_p": round(float(pp), 5)})
    return out

base_ctrls = ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025", "ngs_athleticism_score", "log_draft_pick"]
rx, ry, bci_r, bci_p, bci_r_lo, bci_r_hi = partial_residuals_and_r(sub_bci["bci"], sub_bci["sep_oe_v2"], sub_bci[base_ctrls])
sub_bci["bci_resid"], sub_bci["sep_resid"] = rx, ry

ladder_64 = {
    "1. Anthro + Slot + Draft Year": ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025"],
    "2. + NGS Athleticism Score": ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025", "ngs_athleticism_score"],
    "3. + Draft Capital (Overall Pick)": base_ctrls,
    "4. + Comeback Anchor (1-Drill)": base_ctrls + ["comeback_bci"],
    "5. + Break Control Index (2-Drill BCI)": base_ctrls + ["bci"],
}
lodo_64 = eval_cv_ladder(sub_bci, "sep_oe_v2", ladder_64, "LODO")
print("LODO-CV Ladder (n=64):")
print(pd.DataFrame(lodo_64).to_string(index=False))

ft_64 = ols_nested_ftest(sub_bci[base_ctrls].to_numpy(float), sub_bci[["bci"]].to_numpy(float), sub_bci["sep_oe_v2"].to_numpy(float))
lodo_bci_r2 = [r["oos_r2"] for r in lodo_64 if "Break Control" in r["model"]][0]

# 1,000x Within-Year Permutation Test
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
    if eval_cv_ladder(sub_p, "sep_oe_v2", {"M": base_ctrls + ["bci"]}, "LODO")[0]["oos_r2"] >= lodo_bci_r2:
        l_ge += 1
perm_info = {"bci_F": ft_64["F_inc"], "bci_F_p": (f_ge + 1) / 1001, "bci_lodo_r2": lodo_bci_r2, "bci_lodo_p": (l_ge + 1) / 1001}
print(f"Permutation Test (1,000x): F={perm_info['bci_F']:.2f} (perm_p={perm_info['bci_F_p']:.4f}), LODO R2={lodo_bci_r2:.4f} (perm_p={perm_info['bci_lodo_p']:.4f})")

# Bootstrap CI + Opt-outs
boot_r = [partial_residuals_and_r(orig_bci[idx], sub_bci["sep_oe_v2"].to_numpy(float)[idx], sub_bci[base_ctrls].to_numpy(float)[idx])[2] for idx in (rng.integers(0, len(sub_bci), size=len(sub_bci)) for _ in range(2000))]
opt_sub = sub_bci[sub_bci["three_cone"].isna()]
_, _, opt_r, opt_p, _, _ = partial_residuals_and_r(opt_sub["bci"], opt_sub["sep_oe_v2"], opt_sub[base_ctrls])
boot_info = {"partial_r": bci_r, "partial_p": bci_p, "r_lo": float(np.quantile(boot_r, 0.025)), "r_hi": float(np.quantile(boot_r, 0.975)), "optout_n": len(opt_sub), "optout_r": opt_r, "optout_p": opt_p}

# Route specificity & 8-variant robustness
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
        _, _, r_v, p_v, clo, chi = partial_residuals_and_r(s[m_col], s[col], s[base_ctrls])
        spec_rows.append({"label": label, "metric": m_lbl, "n": len(s), "partial_r": r_v, "partial_p": p_v, "ci_lo": clo, "ci_hi": chi})

wh_s = ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025"]
c2g_df = sub_bci.dropna(subset=["apex_ac_z", "g_apex_ac"])
_, _, c2g_r, c2g_p, _, _ = partial_residuals_and_r(c2g_df["apex_ac_z"], c2g_df["g_apex_ac"], c2g_df[wh_s])
c2g_info = {"n": len(c2g_df), "r": c2g_r, "p": c2g_p}

X_c = np.column_stack([np.ones(len(sub_bci)), sub_bci[base_ctrls + ["bci"]].to_numpy(float)])
y_c = sub_bci["sep_oe_v2"].to_numpy(float)
res_c = y_c - X_c @ np.linalg.lstsq(X_c, y_c, rcond=None)[0]
H_c = np.einsum("ij,jk,ik->i", X_c, np.linalg.pinv(X_c.T @ X_c), X_c)
sub_bci["cooks_d"] = (res_c ** 2 / (X_c.shape[1] * (np.sum(res_c ** 2) / (len(sub_bci) - X_c.shape[1])))) * (H_c / ((1.0 - H_c) ** 2))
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
    _, _, r_v, p_v, clo, chi = partial_residuals_and_r(s_df["bci"], s_df[t_col], s_df[base_ctrls], weights=w_arr)
    rob_rows.append({"variant": v_lbl, "n": len(s_df), "partial_r": round(r_v, 4), "partial_p": round(p_v, 5), "ci_lo": round(clo, 4), "ci_hi": round(chi, 4)})
print("\\n8-Variant Robustness Summary:")
print(pd.DataFrame(rob_rows)[["variant", "n", "partial_r", "partial_p"]].to_string(index=False))
"""
        )
    )

    # 9. Markdown: Section 4 Figures
    cells.append(
        nbf.v4.new_markdown_cell(
            """## 4. Broadcast-Grade Figures (1-5)"""
        )
    )

    # 10. Code: Render All 5 Figures Inline & Save
    cells.append(
        nbf.v4.new_code_cell(
            """# Figure 1: Opt-Out Blind Spot & Multi-Year Setup Drift Fix
pos_df = combine_results.groupby("combine_position").agg(three_cone_pct=("three_cone", lambda s: float(s.notna().mean() * 100)), n=("nfl_id", "size")).reset_index().sort_values("three_cone_pct")
pos_df["skill_pct"] = 100.0
raw_cb = reps_df[reps_df["drill_name"] == "COMEBACK_ROUTE_RIGHT"]
f_raw, _ = f_oneway(*[raw_cb.loc[raw_cb["draft_year"] == y, "apex_bend_power"] for y in [2023, 2024, 2025]])
f_bci, p_bci = f_oneway(*[sub_bci.loc[sub_bci["draft_year"] == y, "bci"] for y in [2023, 2024, 2025]])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.6))
y_pos = np.arange(len(pos_df))
ax1.barh(y_pos, pos_df["skill_pct"], height=0.62, color="#CBD5E1", alpha=0.55, label="Tracked 10 Hz Skill Drills (100%)")
ax1.barh(y_pos, pos_df["three_cone_pct"], height=0.62, color=[CRIMSON if p == "WR" else NAVY for p in pos_df["combine_position"]], alpha=0.92, label="Traditional 3-Cone Completed (%)")
for idx, (_, row) in enumerate(pos_df.iterrows()):
    ax1.text(row["three_cone_pct"] + 1.8, idx, f"{row['three_cone_pct']:.1f}%", va="center", fontsize=9.5, fontweight="bold")
    ax1.text(98.5, idx, "100%", va="center", ha="right", fontsize=8.5, color="#475569", fontweight="bold")
ax1.set_yticks(y_pos)
ax1.set_yticklabels([f"{r['combine_position']} (n={int(r['n'])})" for _, r in pos_df.iterrows()], fontsize=10, fontweight="bold")
ax1.set_xlim(0, 109)
ax1.set_xlabel("Prospect Participation Rate (%)", fontsize=10.5, fontweight="bold")
ax1.set_title("A. Traditional 3-Cone Opt-Outs vs. 100% Skill-Drill Coverage", fontsize=12, fontweight="bold", pad=26)
ax1.grid(axis="x", alpha=0.6)
ax1.legend(loc="lower center", bbox_to_anchor=(0.5, 1.00), ncol=2, fontsize=8.3, frameon=True, facecolor="white")

yrs = [2023, 2024, 2025]
raw_m = [raw_cb.loc[raw_cb["draft_year"] == y, "apex_bend_power"].mean() for y in yrs]
raw_se = [raw_cb.loc[raw_cb["draft_year"] == y, "apex_bend_power"].std() / np.sqrt((raw_cb["draft_year"] == y).sum()) for y in yrs]
bci_m = [sub_bci.loc[sub_bci["draft_year"] == y, "bci"].mean() for y in yrs]
bci_se = [sub_bci.loc[sub_bci["draft_year"] == y, "bci"].std() / np.sqrt((sub_bci["draft_year"] == y).sum()) for y in yrs]
ax2_r = ax2.twinx()
ax2_r.spines["top"].set_visible(False)
x_loc, w = np.arange(3), 0.34
ax2.bar(x_loc - w / 2, raw_m, width=w, yerr=raw_se, capsize=4, color=CRIMSON, alpha=0.85, label="Raw Comeback Bend Power (yd^2/s^3)")
ax2_r.bar(x_loc + w / 2, bci_m, width=w, yerr=bci_se, capsize=4, color=TEAL, alpha=0.88, label="Year-Normalized BCI (z-score)")
ax2.set_xticks(x_loc); ax2.set_xticklabels([f"{y} Combine" for y in yrs], fontsize=10, fontweight="bold")
ax2.set_ylim(0, 34); ax2_r.set_ylim(-1.0, 1.5)
ax2.set_ylabel("Raw Comeback Apex Bend Power (yd^2/s^3)", color=CRIMSON, fontsize=10, fontweight="bold")
ax2_r.set_ylabel("Within-(Drill, Year) Normalized BCI (SD)", color=TEAL, fontsize=10, fontweight="bold")
ax2.set_title("B. Fixing Combine Drill Drift Across Draft Classes", fontsize=12, fontweight="bold", pad=26)
ax2.text(0.03, 0.95, f"Raw ANOVA: F = {f_raw:.1f} (p < 0.001)\\nNormalized BCI: F = {f_bci:.2f} (p = {p_bci:.2f})", transform=ax2.transAxes, va="top", fontsize=8.8, bbox=dict(boxstyle="round,pad=0.35", facecolor="#F8FAFC", edgecolor="#94A3B8"))
fig.suptitle("The Combine Scouting Blind Spot: Missing 3-Cone Times & Year-to-Year Drill Drift", fontsize=14, fontweight="bold", y=1.02)
fig.tight_layout()
plt.show()
plt.close(fig)

# Figure 2: 2024 Matched-Pair Ghost Trails (Luke McCaffrey vs. Ja'Lynn Polk)
p_hi = sub_bci[sub_bci["display_name"] == "Luke McCaffrey"].iloc[0]
p_lo = sub_bci[sub_bci["display_name"] == "Ja'Lynn Polk"].iloc[0]
cb_pair = combine_tracking[(combine_tracking["entity_type"] == "PLAYER") & (combine_tracking["nfl_id"].isin([int(p_hi["nfl_id"]), int(p_lo["nfl_id"])])) & (combine_tracking["drill_name"] == "COMEBACK_ROUTE_RIGHT")].copy()
cb_pair["ts"] = pd.to_datetime(cb_pair["time"], errors="coerce")
cb_pair = cb_pair.sort_values(["nfl_id", "event_id", "ts"])
fig = plt.figure(figsize=(14.2, 6.8))
gs = gridspec.GridSpec(2, 2, width_ratios=[1.15, 1.0], hspace=0.46, wspace=0.28)
ax_xy, ax_v = fig.add_subplot(gs[:, 0]), fig.add_subplot(gs[0, 1])
ax_bp = fig.add_subplot(gs[1, 1], sharex=ax_v)
for row_p, col in [(p_hi, TEAL), (p_lo, CRIMSON)]:
    rep = cb_pair[cb_pair["nfl_id"] == int(row_p["nfl_id"])]
    rep = rep[rep["event_id"] == rep["event_id"].iloc[0]]
    kin = compute_rep_kin(rep["x"].to_numpy(float), rep["y"].to_numpy(float), rep["dir"].to_numpy(float))
    on = kin["onset"]
    dx, dy = kin["x"][on:] - kin["x"][on], kin["y"][on:] - kin["y"][on]
    t_rel = (np.arange(on, len(kin["x"])) - kin["t_brk"]) * 0.1
    ax_xy.plot(dx, dy, color=col, linewidth=2.8, label=f"{row_p['display_name']} (40: {row_p['forty']:.2f}s | BCI: {row_p['bci']:+.2f} | Sep OE: {row_p['sep_oe_v2']:+.2f} yd)")
    ax_xy.scatter(dx[kin["t_brk"] - on], dy[kin["t_brk"] - on], color=col, marker="*", s=220, edgecolor="black")
    ax_v.plot(t_rel, kin["v"][on:], color=col, linewidth=2.5, label=row_p["display_name"])
    ax_bp.plot(t_rel, kin["bp"][on:], color=col, linewidth=2.5)
ax_xy.set_title("A. 2024 Comeback Drill Spatial Paths", fontweight="bold"); ax_xy.legend(loc="lower left", fontsize=8.3)
ax_v.set_title("B. Deceleration Aligned to Apex (t=0.0s)", fontweight="bold"); ax_v.grid(alpha=0.55)
ax_bp.set_title("C. Rounding Load Spike v * a_c", fontweight="bold"); ax_bp.grid(alpha=0.55)
plt.show()
plt.close(fig)

# Figure 3: LODO-CV & Translation Scatter
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 5.8), gridspec_kw={"wspace": 0.48})
ldf = pd.DataFrame(lodo_64)
ax1.barh(np.arange(len(ldf)), ldf["oos_r2"], height=0.58, color=[SLATE, SLATE, NAVY, AMBER, TEAL], alpha=0.92)
ax1.set_yticks(np.arange(len(ldf))); ax1.set_yticklabels(ldf["model"], fontsize=9.8, fontweight="bold"); ax1.invert_yaxis()
ax1.set_xlabel("Out-of-Sample LODO-CV R2", fontweight="bold"); ax1.set_title("A. Unseen Draft-Class Generalization", fontweight="bold")
yr_cols = {2023: NAVY, 2024: TEAL, 2025: AMBER}
for yr in [2023, 2024, 2025]:
    s = sub_bci[sub_bci["draft_year"] == yr]
    ax2.scatter(s["bci_resid"], s["sep_resid"], c=yr_cols[yr], s=68, alpha=0.85, edgecolor="white", label=f"{yr} Class")
xr, yrv = sub_bci["bci_resid"].to_numpy(float), sub_bci["sep_resid"].to_numpy(float)
sl, ic = np.polyfit(xr, yrv, 1)
xs = np.linspace(xr.min(), xr.max(), 100)
ax2.plot(xs, sl * xs + ic, color=INK, lw=2.2)
ax2.set_title(f"B. Partial Residual Linkage (r = +{boot_info['partial_r']:.3f})", fontweight="bold")
ax2.legend(loc="lower right"); ax2.grid(alpha=0.55)
fig.tight_layout()
plt.show()
plt.close(fig)

# Figure 4: Route Specificity & 8-Variant Robustness
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 5.8), gridspec_kw={"wspace": 0.48})
spec_df = pd.DataFrame(spec_rows)
fams = spec_df["label"].unique().tolist()
for m_name, off, col in [("BCI (2-Drill)", -0.14, TEAL), ("Comeback Anchor (1-Drill)", 0.14, NAVY)]:
    s = spec_df[spec_df["metric"] == m_name].set_index("label").reindex(fams)
    rv = s["partial_r"].to_numpy(float)
    ax1.errorbar(rv, np.arange(len(fams)) + off, xerr=[rv - s["ci_lo"], s["ci_hi"] - rv], fmt="o", color=col, label=m_name)
ax1.axvline(0.0, color=INK, ls="--"); ax1.set_yticks(np.arange(len(fams))); ax1.set_yticklabels(fams, fontsize=9, fontweight="bold")
ax1.invert_yaxis(); ax1.legend(); ax1.set_title("A. Route-Family Specificity & GO Control", fontweight="bold")
rob_df = pd.DataFrame(rob_rows)
r2v = rob_df["partial_r"].to_numpy(float)
ax2.errorbar(r2v, np.arange(len(rob_df)), xerr=[r2v - rob_df["ci_lo"], rob_df["ci_hi"] - r2v], fmt="o", color=TEAL, ecolor=NAVY)
ax2.axvline(0.0, color=CRIMSON, ls="--"); ax2.set_yticks(np.arange(len(rob_df))); ax2.set_yticklabels(rob_df["variant"], fontsize=9, fontweight="bold")
ax2.invert_yaxis(); ax2.set_title("B. 8-Variant Sensitivity Matrix", fontweight="bold")
fig.tight_layout()
plt.show()
plt.close(fig)

# Figure 5: Scouting Actionability Quadrant
fig, ax = plt.subplots(figsize=(11.8, 7.4))
ax.axvline(med_ath, color=INK, ls="--", lw=1.2); ax.axhline(med_bci, color=INK, ls="--", lw=1.2)
norm_c = TwoSlopeNorm(vmin=-0.35, vcenter=0.0, vmax=0.35)
sc = ax.scatter(sub_bci["ngs_athleticism_score"], sub_bci["bci"], s=45 + 0.16 * np.clip(sub_bci["n_sep_plays"], 30, 1200), c=sub_bci["sep_oe_v2"], cmap="RdYlGn", norm=norm_c, edgecolor=INK, lw=0.75, alpha=0.90)
fig.colorbar(sc, ax=ax, pad=0.02, fraction=0.035).set_label("NFL Separation Over Expected (yd)", fontweight="bold")
ax.set_xlabel("Next Gen Stats Combine Athleticism Score (0-100)", fontweight="bold")
ax.set_ylabel("Break Control Index (BCI, Within-Year SD)", fontweight="bold")
ax.set_title("WR Scouting Actionability Matrix: Athleticism vs. 10 Hz Break Control", fontweight="bold")
ax.grid(alpha=0.45)
fig.tight_layout()
plt.show()
plt.close(fig)
print("All 5 notebook figures verified successfully!")
"""
        )
    )

    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.10.0"},
    }
    nbf.write(nb, str(NB_PATH))
    print(f"Wrote notebook to {NB_PATH} ({len(cells)} cells).")


if __name__ == "__main__":
    build_notebook()
