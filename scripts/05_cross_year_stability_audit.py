"""Phase 3B: Cross-year calibration, 3-year sign consistency, nested F-test, and parsimonious OOS CV across OL, WR, DB, DL."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import f as f_dist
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

WR_NFL_BREAK_ROUTES = {"IN", "OUT", "HITCH", "SLANT", "POST", "CORNER", "CROSS"}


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


def zscore_within_year(df: pd.DataFrame, feat_cols: list[str], year_col: str = "draft_year") -> pd.DataFrame:
    """Add within-draft_year z-scored columns (*_z) for all raw tracking features."""
    out = df.copy()
    for col in feat_cols:
        if col.endswith("_z") or col not in out.columns:
            continue
        grp = out.groupby(year_col)[col]
        mu = grp.transform("mean")
        sd = grp.transform("std").replace(0.0, np.nan)
        out[f"{col}_z"] = (out[col] - mu) / sd
    return out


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


def run_calibration_anova(df_all_combine: pd.DataFrame, group_name: str, cols: list[str]) -> list[dict[str, Any]]:
    """Run one-way ANOVA across draft_year (2023, 2024, 2025) on Combine tracking features."""
    rows = []
    for c in cols:
        if c not in df_all_combine.columns:
            continue
        g23 = df_all_combine.loc[df_all_combine["draft_year"] == 2023, c].dropna().to_numpy()
        g24 = df_all_combine.loc[df_all_combine["draft_year"] == 2024, c].dropna().to_numpy()
        g25 = df_all_combine.loc[df_all_combine["draft_year"] == 2025, c].dropna().to_numpy()
        ok = [g for g in (g23, g24, g25) if len(g) >= 3]
        if len(ok) >= 2:
            f_val, p_val = f_oneway(*ok)
        else:
            f_val, p_val = np.nan, np.nan
        rows.append(
            {
                "group": group_name,
                "feature": c,
                "n_total": int(df_all_combine[c].notna().sum()),
                "mean_2023": float(np.mean(g23)) if len(g23) else np.nan,
                "mean_2024": float(np.mean(g24)) if len(g24) else np.nan,
                "mean_2025": float(np.mean(g25)) if len(g25) else np.nan,
                "anova_F": float(f_val) if not np.isnan(f_val) else np.nan,
                "anova_p": float(p_val) if not np.isnan(p_val) else np.nan,
                "severe_drift_p01": bool(p_val < 0.01) if not np.isnan(p_val) else False,
            }
        )
    return rows


def scan_3yr_consistency(
    df: pd.DataFrame,
    group_name: str,
    z_track_cols: list[str],
    baseline_cols: list[str],
    outcome_cols: list[str],
    base_controls: list[str],
) -> pd.DataFrame:
    """Scan tracking *_z features and baselines for 3-year sign consistency and value added over Draft + NGS."""
    rows = []
    all_feats = [(c, True) for c in z_track_cols] + [(c, False) for c in baseline_cols]
    orth_controls = base_controls + ["ngs_athleticism_score", "log_draft_pick"]

    for oc in outcome_cols:
        for feat, is_track in all_feats:
            if feat not in df.columns or oc not in df.columns:
                continue
            need = list(dict.fromkeys([feat, oc, "draft_year"] + orth_controls))
            sub = df[need].dropna()
            if len(sub) < 20 or sub[feat].std() < 1e-12 or sub[oc].std() < 1e-12:
                continue
            x = sub[feat].to_numpy(dtype=np.float64)
            y = sub[oc].to_numpy(dtype=np.float64)
            sr, _ = spearmanr(x, y)
            pr, _ = pearsonr(x, y)
            rf, pf = partial_pearson(x, y, sub[base_controls].to_numpy(dtype=np.float64))
            ro, po = partial_pearson(x, y, sub[orth_controls].to_numpy(dtype=np.float64))

            yr_r = {}
            for yr in [2023, 2024, 2025]:
                ysub = sub[sub["draft_year"] == yr]
                if len(ysub) >= 8 and ysub[feat].std() > 1e-12 and ysub[oc].std() > 1e-12:
                    ry, _ = pearsonr(ysub[feat], ysub[oc])
                    yr_r[yr] = float(ry)
                else:
                    yr_r[yr] = np.nan

            if all(not np.isnan(yr_r[yr]) for yr in [2023, 2024, 2025]) and not np.isnan(rf) and abs(rf) > 1e-9:
                s_ref = np.sign(rf)
                same_sign = all(np.sign(yr_r[yr]) == s_ref for yr in [2023, 2024, 2025])
            else:
                same_sign = False

            # Opt-out 3-cone subgroup
            opt_sub = df.loc[df["three_cone"].isna(), list(dict.fromkeys([feat, oc] + base_controls))].dropna()
            if len(opt_sub) >= 15 and opt_sub[feat].std() > 1e-12:
                r_opt, p_opt = partial_pearson(
                    opt_sub[feat].to_numpy(dtype=np.float64),
                    opt_sub[oc].to_numpy(dtype=np.float64),
                    opt_sub[base_controls].to_numpy(dtype=np.float64),
                )
            else:
                r_opt, p_opt = np.nan, np.nan

            rows.append(
                {
                    "group": group_name,
                    "outcome": oc,
                    "feature": feat,
                    "is_tracking": is_track,
                    "n": int(len(sub)),
                    "spearman_r": float(sr),
                    "pearson_r": float(pr),
                    "partial_full_r": float(rf),
                    "partial_full_p": float(pf),
                    "partial_over_draft_ngs_r": float(ro),
                    "partial_over_draft_ngs_p": float(po),
                    "r_2023": yr_r[2023],
                    "r_2024": yr_r[2024],
                    "r_2025": yr_r[2025],
                    "same_sign_all_3_yrs": bool(same_sign),
                    "optout_3cone_n": int(len(opt_sub)),
                    "optout_3cone_r": float(r_opt) if not np.isnan(r_opt) else np.nan,
                    "optout_3cone_p": float(p_opt) if not np.isnan(p_opt) else np.nan,
                }
            )
    return pd.DataFrame(rows)


def nested_ols_ftest(
    df: pd.DataFrame,
    group_name: str,
    outcome: str,
    base_cols: list[str],
    track_cols: list[str],
    spec_label: str,
) -> dict[str, Any]:
    """Run exact OLS nested F-test adding track_cols to base_cols."""
    req = list(dict.fromkeys([outcome] + base_cols + track_cols))
    sub = df[req].dropna().reset_index(drop=True)
    n = len(sub)
    y = sub[outcome].to_numpy(dtype=np.float64)

    X_red = np.column_stack([np.ones(n), sub[base_cols].to_numpy(dtype=np.float64)])
    X_full = np.column_stack([X_red, sub[track_cols].to_numpy(dtype=np.float64)])

    b_red, _, _, _ = np.linalg.lstsq(X_red, y, rcond=None)
    b_full, _, _, _ = np.linalg.lstsq(X_full, y, rcond=None)
    rss_red = float(np.sum((y - X_red @ b_red) ** 2))
    rss_full = float(np.sum((y - X_full @ b_full) ** 2))
    tss = float(np.sum((y - np.mean(y)) ** 2))

    p_red = X_red.shape[1]
    p_full = X_full.shape[1]
    df1 = p_full - p_red
    df2 = n - p_full

    r2_red = 1.0 - rss_red / tss
    r2_full = 1.0 - rss_full / tss
    adj_red = 1.0 - (1.0 - r2_red) * (n - 1) / (n - p_red)
    adj_full = 1.0 - (1.0 - r2_full) * (n - 1) / df2
    f_inc = ((rss_red - rss_full) / df1) / (rss_full / df2) if df2 > 0 and rss_full > 0 else np.nan
    p_inc = float(f_dist.sf(f_inc, df1, df2)) if not np.isnan(f_inc) else np.nan

    return {
        "group": group_name,
        "spec": spec_label,
        "outcome": outcome,
        "n": int(n),
        "r2_reduced": round(r2_red, 4),
        "r2_full": round(r2_full, 4),
        "delta_r2": round(r2_full - r2_red, 4),
        "adj_r2_reduced": round(adj_red, 4),
        "adj_r2_full": round(adj_full, 4),
        "F_inc": round(float(f_inc), 3),
        "p_inc": round(p_inc, 5),
    }


def parsimonious_oos_cv(
    df: pd.DataFrame,
    group_name: str,
    outcome: str,
    anthro_pos_cols: list[str],
    track_cols: list[str],
    spec_label: str,
) -> list[dict[str, Any]]:
    """Run parsimonious 5x10 RepeatedKFold and LODO-CV comparing M1..M6."""
    req = list(dict.fromkeys([outcome, "draft_year", "forty", "ngs_athleticism_score", "log_draft_pick"] + anthro_pos_cols + track_cols))
    sub = df[req].dropna().reset_index(drop=True)
    if len(sub) < 25:
        return []

    y = sub[outcome].to_numpy(dtype=np.float64)
    groups = sub["draft_year"].to_numpy()
    rkf_splits = list(RepeatedKFold(n_splits=5, n_repeats=10, random_state=42).split(sub))
    lodo_splits = list(LeaveOneGroupOut().split(sub, y, groups))

    specs = {
        "M1_Base_Anthro_Pos": anthro_pos_cols,
        "M2_Stopwatch_NGS": anthro_pos_cols + ["forty", "ngs_athleticism_score"],
        "M3_Draft_NGS": anthro_pos_cols + ["ngs_athleticism_score", "log_draft_pick"],
        "M4_Track_Alone": anthro_pos_cols + track_cols,
        "M5_SW_Plus_Track": anthro_pos_cols + ["forty", "ngs_athleticism_score"] + track_cols,
        "M6_Draft_Plus_Track": anthro_pos_cols + ["ngs_athleticism_score", "log_draft_pick"] + track_cols,
    }
    alphas = np.logspace(0, 4, 25)
    rows = []

    for cv_name, splits in [("5x10_RepeatedKFold", rkf_splits), ("LODO_CV", lodo_splits)]:
        r2_map = {}
        for mname, cols in specs.items():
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
            r2_map[mname] = r2
            rows.append(
                {
                    "group": group_name,
                    "spec": spec_label,
                    "cv_scheme": cv_name,
                    "n_players": int(len(sub)),
                    "outcome": outcome,
                    "model": mname,
                    "oos_r2": round(r2, 4),
                    "oos_rmse": round(rmse, 5),
                    "oos_pearson_r": round(float(pr), 4),
                    "oos_pearson_p": round(float(pp), 4),
                    "delta_r2_vs_SW": round(r2 - r2_map.get("M2_Stopwatch_NGS", r2), 4) if mname == "M5_SW_Plus_Track" else np.nan,
                    "delta_r2_vs_Draft": round(r2 - r2_map.get("M3_Draft_NGS", r2), 4) if mname == "M6_Draft_Plus_Track" else np.nan,
                }
            )
    return rows


def main() -> None:
    t0 = time.time()
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/5] Loading lightweight tables and cached parquet features...")
    players = read_csv_fast(DATA_DIR / "players.csv")
    combine_results = read_csv_fast(DATA_DIR / "combine_results.csv")
    career = read_csv_fast(DATA_DIR / "player_career_successes.csv")
    games = read_csv_fast(DATA_DIR / "games.csv")
    player_play = read_csv_fast(DATA_DIR / "player_play.csv")

    ol_comb = pd.read_parquet(PROC_DIR / "ol_combine_features.parquet")
    wr_comb = pd.read_parquet(PROC_DIR / "wr_combine_phases.parquet")
    db_comb = pd.read_parquet(PROC_DIR / "db_combine_features.parquet")
    dl_comb = pd.read_parquet(PROC_DIR / "dl_combine_features.parquet")
    wr_game_v2 = pd.read_parquet(PROC_DIR / "wr_game_routes_v2.parquet")

    base_meta = players[["nfl_id", "display_name", "nfl_position", "draft_overall_pick"]].merge(
        combine_results, on="nfl_id", how="inner"
    ).merge(
        career[["nfl_id", "career_offensive_snaps", "career_defensive_snaps"]], on="nfl_id", how="left"
    )
    base_meta["log_draft_pick"] = np.log1p(base_meta["draft_overall_pick"].fillna(270.0))
    base_meta["is_2024"] = (base_meta["draft_year"] == 2024).astype(float)
    base_meta["is_2025"] = (base_meta["draft_year"] == 2025).astype(float)
    seasons_elapsed = np.maximum(1, 2026 - base_meta["draft_year"])
    base_meta["log_off_snaps_per_season"] = np.log1p(base_meta["career_offensive_snaps"].fillna(0.0) / seasons_elapsed)
    base_meta["log_def_snaps_per_season"] = np.log1p(base_meta["career_defensive_snaps"].fillna(0.0) / seasons_elapsed)

    # Merge Combine features & z-score within draft_year across ALL Combine participants
    ol_all = base_meta[base_meta["combine_position"] == "OL"].merge(ol_comb, on="nfl_id", how="inner")
    ol_raw_cols = [c for c in ol_comb.columns if c != "nfl_id"]
    ol_all = zscore_within_year(ol_all, ol_raw_cols)

    db_all = base_meta[(base_meta["combine_position"] == "DB") & (~base_meta["nfl_position"].isin(["ILB", "MLB"]))].merge(
        db_comb, on="nfl_id", how="inner"
    )
    db_raw_cols = [c for c in db_comb.columns if c != "nfl_id"]
    db_all = zscore_within_year(db_all, db_raw_cols)

    dl_all = base_meta[base_meta["combine_position"] == "DL"].merge(dl_comb, on="nfl_id", how="inner")
    dl_raw_cols = [c for c in dl_comb.columns if c != "nfl_id"]
    dl_all = zscore_within_year(dl_all, dl_raw_cols)

    wr_all = base_meta[base_meta["combine_position"] == "WR"].merge(wr_comb, on="nfl_id", how="inner")
    wr_raw_cols = [c for c in wr_comb.columns if not c.endswith("_z") and c != "nfl_id"]
    wr_all = zscore_within_year(wr_all, [c for c in wr_raw_cols if f"{c}_z" not in wr_all.columns])

    print("[2/5] Running cross-year Combine calibration ANOVA (OL, WR, DB, DL)...")
    anova_rows = []
    anova_rows.extend(run_calibration_anova(ol_all, "OL", ["wave_p95_accel", "wave_mean_speed", "drop_peak_speed", "drop_time_to_peak_speed", "drop_first_1s_dist", "mirror_p95_ac", "mirror_mean_speed", "pull_peak_speed"]))
    anova_rows.extend(run_calibration_anova(wr_all, "WR", ["apex_bend_power", "apex_ac", "peak_decel", "apex_turn_radius", "min_break_speed", "comeback_apex_bend_power_z", "curl_apex_turn_radius_z", "f40_peak_speed"]))
    anova_rows.extend(run_calibration_anova(db_all, "DB", ["db_gaunt_path_drift", "db_gaunt_speed_cv", "box_active_duration", "box_peak_jerk", "bp45_peak_decel", "bp45_reaccel", "bp90_peak_ac", "w_mean_speed"]))
    anova_rows.extend(run_calibration_anova(dl_all, "DL", ["hoop_peak_speed", "hoop_peak_bend_power", "hoop_speed_retention_arc", "hoop_active_duration", "pr_first_1s_dist", "pr_peak_ac", "bag_peak_ac", "bc_peak_ac"]))
    anova_df = pd.DataFrame(anova_rows)

    print("[3/5] Recomputing clean regular-season outcomes across all 4 groups...")
    pp = player_play.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left").merge(
        combine_results[["nfl_id", "combine_position"]], on="nfl_id", how="left"
    )
    reg = pp[(pp["season_type"] == "REG") & (pp["play_nullified_by_penalty"] != "Y")].copy()
    reg["down_str"] = reg["down"].fillna(-1).astype(int).astype(str)
    reg["season_str"] = reg["season"].astype(str)

    # OL outcomes
    ol_p = reg[(reg["combine_position"] == "OL") & (reg["peak_pressure_probability_allowed"].notna()) & (reg["unblocked_pressure"] != 1.0)].copy()
    ol_p["peak_prob"] = ol_p["peak_pressure_probability_allowed"].astype(float)
    ol_p["pres_num"] = ol_p["pressure_allowed"].eq(True).astype(float)
    ol_p["dropback_dur"] = pd.to_numeric(ol_p["dropback_duration"], errors="coerce")
    ol_p["dropback_dur_sq"] = ol_p["dropback_dur"].fillna(ol_p["dropback_dur"].median()) ** 2
    ol_cat = ["lined_up_position", "down_str", "offense_formation", "season_str"]
    ol_num = ["dropback_dur", "dropback_dur_sq", "pass_rushers_encountered", "yards_to_go"]
    ol_p["peak_prob_oe"] = residualize_context(ol_p, "peak_prob", ol_cat, ol_num, alpha=10.0)
    ol_p["pressure_allowed_oe"] = residualize_context(ol_p, "pres_num", ol_cat, ol_num, alpha=10.0)
    ol_out = ol_p.groupby("nfl_id", as_index=False).agg(
        n_snaps=("play_id", "size"),
        peak_prob_oe=("peak_prob_oe", "mean"),
        pressure_allowed_oe=("pressure_allowed_oe", "mean"),
    )
    ol_out["peak_prob_oe_eb"] = ol_out["peak_prob_oe"] * (ol_out["n_snaps"] / (ol_out["n_snaps"] + 50.0))
    ol_out["pressure_allowed_oe_eb"] = ol_out["pressure_allowed_oe"] * (ol_out["n_snaps"] / (ol_out["n_snaps"] + 50.0))

    # WR outcomes
    wr_p = reg[(reg["combine_position"] == "WR") & (reg["route_ran"].notna())].copy()
    wr_p = wr_p.merge(wr_game_v2[["game_id", "play_id", "nfl_id", "sideline_dist_snap", "is_slot_snap", "time_to_throw"]], on=["game_id", "play_id", "nfl_id"], how="left")
    wr_p["motion_str"] = np.where(wr_p["in_motion_at_ball_snap"].eq(True), "True", "False")
    wr_p["is_target"] = wr_p["target"].eq(True).astype(float)
    wr_p["target_str"] = np.where(wr_p["target"].eq(True), "True", "False")
    wr_p["slot_str"] = np.where(wr_p["is_slot_snap"].eq(True), "True", "False")
    wr_p["rec_yards_clean"] = np.where(wr_p["target"].eq(True), wr_p["rec_yards"].fillna(0.0), 0.0)
    wr_p["tprr_oe"] = residualize_context(
        wr_p, "is_target", ["route_ran", "team_coverage_man_zone", "motion_str", "offense_formation", "lined_up_position", "receiver_alignment", "slot_str", "down_str", "season_str"], ["cushion", "yards_to_go", "sideline_dist_snap"], alpha=10.0
    )
    wr_sep = wr_p[wr_p["separation_at_pass_forward"].notna()].copy()
    wr_sep["sep"] = wr_sep["separation_at_pass_forward"].astype(float)
    wr_sep["sep_oe_v2"] = residualize_context(
        wr_sep, "sep", ["route_ran", "team_coverage_man_zone", "team_coverage_type", "motion_str", "offense_formation", "lined_up_position", "receiver_alignment", "slot_str", "target_str", "down_str", "season_str"], ["cushion", "yards_to_go", "sideline_dist_snap", "time_to_throw", "pass_length"], alpha=10.0
    )
    wr_r = wr_p.groupby("nfl_id", as_index=False).agg(n_routes=("play_id", "size"), slot_rate=("is_slot_snap", "mean"), tprr_oe=("tprr_oe", "mean"), yprr=("rec_yards_clean", "mean"))
    wr_s = wr_sep.groupby("nfl_id", as_index=False).agg(n_snaps=("play_id", "size"), sep_oe_v2=("sep_oe_v2", "mean"))
    wr_out = wr_r.merge(wr_s, on="nfl_id", how="inner")
    wr_out["sep_oe_v2_eb"] = wr_out["sep_oe_v2"] * (wr_out["n_snaps"] / (wr_out["n_snaps"] + 50.0))

    # DB outcomes
    db_p = reg[(reg["combine_position"] == "DB") & (reg["coverage_assignment"].notna())].copy()
    db_p["is_tackle"] = ((db_p["tackle"] > 0) | (db_p["assist"] > 0)).astype(float)
    db_p["def_epa"] = -pd.to_numeric(db_p["expected_points_added"], errors="coerce").fillna(0.0)
    db_cat = ["coverage_assignment_at_snap", "lined_up_position", "team_coverage_man_zone", "team_coverage_type", "down_str", "offense_formation", "season_str"]
    db_p["tackle_oe"] = residualize_context(db_p, "is_tackle", db_cat, ["yards_to_go"], alpha=10.0)
    db_p["def_epa_oe"] = residualize_context(db_p, "def_epa", db_cat, ["yards_to_go"], alpha=10.0)
    db_out = db_p.groupby("nfl_id", as_index=False).agg(
        n_snaps=("play_id", "size"),
        tackle_oe=("tackle_oe", "mean"),
        def_epa_oe=("def_epa_oe", "mean"),
    )

    # DL outcomes
    dl_p = reg[(reg["combine_position"] == "DL") & (reg["player_get_off"].notna())].copy()
    dl_p["get_off"] = dl_p["player_get_off"].astype(float)
    dl_p["is_pressure"] = dl_p["time_to_pressure"].notna().astype(float)
    dl_p["blitzing_str"] = np.where(dl_p["blitzing"].eq(True), "True", "False")
    dl_cat = ["lined_up_position", "blitzing_str", "down_str", "offense_formation", "season_str"]
    dl_p["get_off_oe"] = residualize_context(dl_p, "get_off", dl_cat, ["yards_to_go"], alpha=10.0)
    dl_p["pressure_oe"] = residualize_context(dl_p, "is_pressure", dl_cat, ["yards_to_go"], alpha=10.0)
    dl_out = dl_p.groupby("nfl_id", as_index=False).agg(
        n_snaps=("play_id", "size"),
        get_off_oe=("get_off_oe", "mean"),
        pressure_oe=("pressure_oe", "mean"),
    )
    dl_out["pressure_oe_eb"] = dl_out["pressure_oe"] * (dl_out["n_snaps"] / (dl_out["n_snaps"] + 50.0))

    # Build master dataframes (>= 30 snaps)
    ol_m = ol_all.merge(ol_out, on="nfl_id", how="inner")
    ol_m = ol_m[ol_m["n_snaps"] >= 30].copy()
    ol_m["is_ot"] = (ol_m["nfl_position"] == "T").astype(float)

    wr_m = wr_all.merge(wr_out, on="nfl_id", how="inner")
    wr_m = wr_m[wr_m["n_snaps"] >= 30].copy()

    db_m = db_all.merge(db_out, on="nfl_id", how="inner")
    db_m = db_m[db_m["n_snaps"] >= 30].copy()
    db_m["is_cb"] = (db_m["nfl_position"] == "CB").astype(float)

    dl_m = dl_all.merge(dl_out, on="nfl_id", how="inner")
    dl_m = dl_m[dl_m["n_snaps"] >= 30].copy()
    dl_m["is_edge"] = dl_m["nfl_position"].isin(["DE", "OLB", "EDGE"]).astype(float)

    print("[4/5] Scanning 3-year sign consistency & orthogonal value added...")
    baselines = ["forty", "ten_yd_split", "three_cone", "short_shuttle", "vertical", "broad_jump", "ngs_athleticism_score", "ngs_final_score", "log_draft_pick"]

    ol_z_cols = [f"{c}_z" for c in ol_raw_cols if f"{c}_z" in ol_m.columns]
    wr_z_cols = [c for c in wr_comb.columns if c.endswith("_z")]
    db_z_cols = [f"{c}_z" for c in db_raw_cols if f"{c}_z" in db_m.columns]
    dl_z_cols = [f"{c}_z" for c in dl_raw_cols if f"{c}_z" in dl_m.columns]

    scans = [
        scan_3yr_consistency(ol_m, "OL", ol_z_cols, baselines, ["peak_prob_oe", "pressure_allowed_oe", "peak_prob_oe_eb", "log_off_snaps_per_season"], ["combine_weight", "combine_height", "is_ot", "is_2024", "is_2025"]),
        scan_3yr_consistency(wr_m, "WR", wr_z_cols, baselines, ["sep_oe_v2", "sep_oe_v2_eb", "tprr_oe", "yprr"], ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025"]),
        scan_3yr_consistency(db_m, "DB", db_z_cols, baselines, ["tackle_oe", "def_epa_oe", "log_def_snaps_per_season"], ["combine_weight", "combine_height", "is_cb", "is_2024", "is_2025"]),
        scan_3yr_consistency(dl_m, "DL", dl_z_cols, baselines, ["get_off_oe", "pressure_oe_eb", "log_def_snaps_per_season"], ["combine_weight", "combine_height", "is_edge", "is_2024", "is_2025"]),
    ]
    all_scans = pd.concat(scans, ignore_index=True)

    gold_signals = all_scans[
        all_scans["is_tracking"]
        & all_scans["same_sign_all_3_yrs"]
        & ((all_scans["partial_full_p"] < 0.10) | (all_scans["partial_over_draft_ngs_p"] < 0.10))
    ].copy()
    if not gold_signals.empty:
        gold_signals = gold_signals.sort_values("partial_over_draft_ngs_p").reset_index(drop=True)

    print("[5/5] Running exact Nested F-Tests & Parsimonious OOS CV (5x10 + LODO)...")
    # Nested F-tests and Parsimonious OOS CV specs per group
    specs = [
        ("OL", ol_m, "peak_prob_oe", ["combine_weight", "combine_height", "is_ot", "is_2024", "is_2025"], ["combine_weight", "is_ot"], ["wave_p95_accel_z", "drop_peak_speed_z"], "wave_p95_accel_z + drop_peak_speed_z"),
        ("OL", ol_m, "peak_prob_oe", ["combine_weight", "combine_height", "is_ot", "is_2024", "is_2025"], ["combine_weight", "is_ot"], ["wave_p95_accel_z"], "wave_p95_accel_z alone"),
        ("OL", ol_m, "pressure_allowed_oe", ["combine_weight", "combine_height", "is_ot", "is_2024", "is_2025"], ["combine_weight", "is_ot"], ["wave_p95_accel_z", "drop_peak_speed_z"], "wave_p95_accel_z + drop_peak_speed_z"),
        ("WR", wr_m, "sep_oe_v2", ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025"], ["combine_weight", "combine_height", "slot_rate"], ["comeback_apex_bend_power_z", "curl_apex_turn_radius_z"], "comeback_bend_z + curl_radius_z"),
        ("WR", wr_m, "sep_oe_v2_eb", ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025"], ["combine_weight", "combine_height", "slot_rate"], ["comeback_apex_bend_power_z", "curl_apex_turn_radius_z"], "comeback_bend_z + curl_radius_z"),
        ("WR", wr_m, "tprr_oe", ["combine_weight", "combine_height", "slot_rate", "is_2024", "is_2025"], ["combine_weight", "combine_height", "slot_rate"], ["comeback_apex_ac_z"], "comeback_apex_ac_z alone"),
        ("DB", db_m, "log_def_snaps_per_season", ["combine_weight", "combine_height", "is_cb", "is_2024", "is_2025"], ["combine_weight", "is_cb"], ["db_gaunt_path_drift_z", "box_active_duration_z"], "db_gaunt_drift_z + box_dur_z"),
        ("DB", db_m, "def_epa_oe", ["combine_weight", "combine_height", "is_cb", "is_2024", "is_2025"], ["combine_weight", "is_cb"], ["db_gaunt_path_drift_z"], "db_gaunt_drift_z alone"),
        ("DL", dl_m, "pressure_oe_eb", ["combine_weight", "combine_height", "is_edge", "is_2024", "is_2025"], ["combine_weight", "is_edge"], ["hoop_peak_speed_z", "hoop_active_duration_z"], "hoop_peak_speed_z + hoop_dur_z"),
        ("DL", dl_m, "get_off_oe", ["combine_weight", "combine_height", "is_edge", "is_2024", "is_2025"], ["combine_weight", "is_edge"], ["hoop_peak_speed_z", "hoop_active_duration_z"], "hoop_peak_speed_z + hoop_dur_z"),
    ]

    ftest_rows = []
    cv_rows = []
    for grp, df_g, oc, f_ctrl, cv_anthro, tcols, slabel in specs:
        ftest_rows.append(
            nested_ols_ftest(df_g, grp, oc, f_ctrl + ["ngs_athleticism_score", "log_draft_pick"], tcols, f"{slabel} (all w/o forty)")
        )
        ftest_rows.append(
            nested_ols_ftest(df_g, grp, oc, f_ctrl + ["forty", "ngs_athleticism_score", "log_draft_pick"], tcols, f"{slabel} (+forty)")
        )
        cv_rows.extend(parsimonious_oos_cv(df_g, grp, oc, cv_anthro, tcols, slabel))

    # Real-player sanity checks for OL and DB
    ol_m["ol_composite_z"] = (
        -ol_m["wave_p95_accel_z"].fillna(0.0) - ol_m["drop_peak_speed_z"].fillna(0.0)
    ) / 2.0  # lower is better pass-pro expectation, so reverse sign -> higher = better athlete
    ol_m["ol_burst_score_z"] = (ol_m["wave_p95_accel_z"].fillna(0.0) + ol_m["drop_peak_speed_z"].fillna(0.0)) / 2.0
    ol_cols = ["display_name", "nfl_position", "draft_year", "draft_overall_pick", "combine_weight", "forty", "three_cone", "n_snaps", "wave_p95_accel_z", "drop_peak_speed_z", "ol_burst_score_z", "peak_prob_oe", "pressure_allowed_oe"]
    ol_sorted = ol_m.sort_values("ol_burst_score_z", ascending=False)
    ol_top10 = ol_sorted[ol_cols].head(10).to_dict(orient="records")
    ol_bot10 = ol_sorted[ol_cols].tail(10).sort_values("ol_burst_score_z", ascending=True).to_dict(orient="records")

    db_cols = ["display_name", "nfl_position", "draft_year", "draft_overall_pick", "combine_weight", "forty", "three_cone", "n_snaps", "db_gaunt_path_drift_z", "box_active_duration_z", "def_epa_oe", "tackle_oe", "log_def_snaps_per_season"]
    db_sorted = db_m.sort_values("db_gaunt_path_drift_z", ascending=True)
    db_top10 = db_sorted[db_cols].head(10).to_dict(orient="records")
    db_bot10 = db_sorted[db_cols].tail(10).sort_values("db_gaunt_path_drift_z", ascending=False).to_dict(orient="records")

    payload = {
        "calibration_anova": anova_df.to_dict(orient="records"),
        "gold_3yr_consistent_signals": gold_signals.to_dict(orient="records"),
        "top_tracking_by_group": (
            all_scans[all_scans["is_tracking"]]
            .assign(abs_r=all_scans.loc[all_scans["is_tracking"], "partial_full_r"].abs())
            .sort_values(["group", "abs_r"], ascending=[True, False])
            .groupby("group", as_index=False)
            .head(8)
            .drop(columns=["abs_r"])
            .to_dict(orient="records")
        ),
        "nested_ftest": ftest_rows,
        "parsimonious_oos_cv": cv_rows,
        "ol_top10": ol_top10,
        "ol_bot10": ol_bot10,
        "db_top10_low_drift": db_top10,
        "db_bot10_high_drift": db_bot10,
    }

    json_path = REPORTS_DIR / "phase3b_cross_year_stability.json"
    md_path = REPORTS_DIR / "phase3b_cross_year_stability.md"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(to_native(payload), f, indent=2)

    lines = [
        "# Phase 3B: Cross-Year Calibration & Stability Comparison (OL vs. WR vs. DB vs. DL)",
        "",
        "## 1. Cross-Year Combine Calibration ANOVA (2023 vs. 2024 vs. 2025)",
        md_table(anova_df, float_fmt=".3f"),
        "",
        "## 2. Gold-Standard 3-Year Sign-Consistent Combine Tracking Signals (`partial_p < 0.10` & Same Sign in 2023, 2024, 2025)",
        md_table(gold_signals, float_fmt=".3f"),
        "",
        "## 3. Top 8 Z-Scored Combine Tracking Signals per Position Group",
        md_table(pd.DataFrame(payload["top_tracking_by_group"]), float_fmt=".3f"),
        "",
        "## 4. Exact Nested OLS F-Tests (Incremental Value Over Draft Capital + NGS + Weight/Height/Year [+ Forty])",
        md_table(pd.DataFrame(ftest_rows), float_fmt=".4f"),
        "",
        "## 5. Parsimonious Out-of-Sample Cross-Validation (`5x10_RepeatedKFold` & `LODO_CV`)",
        md_table(pd.DataFrame(cv_rows), float_fmt=".4f"),
        "",
        "## 6. Real-Player Sanity Audit: OL (`ol_burst_score_z` = avg of `wave_p95_accel_z`, `drop_peak_speed_z`)",
        "**Top 10 OL:**",
        md_table(pd.DataFrame(ol_top10), float_fmt=".3f"),
        "",
        "**Bottom 10 OL:**",
        md_table(pd.DataFrame(ol_bot10), float_fmt=".3f"),
        "",
        "## 7. Real-Player Sanity Audit: DB (`db_gaunt_path_drift_z`, lower = tighter straight-line path)",
        "**Top 10 DB (Tightest Gauntlet Path):**",
        md_table(pd.DataFrame(db_top10), float_fmt=".3f"),
        "",
        "**Bottom 10 DB (Highest Gauntlet Path Drift):**",
        md_table(pd.DataFrame(db_bot10), float_fmt=".3f"),
        "",
    ]
    md_text = "\n".join(lines).replace("\u2014", "-").replace("\u2013", "-")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_text)

    print(f"\n=== PHASE 3B COMPLETE in {time.time() - t0:.1f}s ===")
    print("GOLD 3-YEAR CONSISTENT SIGNALS:")
    if not gold_signals.empty:
        print(gold_signals[["group", "outcome", "feature", "n", "partial_full_r", "partial_full_p", "partial_over_draft_ngs_r", "partial_over_draft_ngs_p", "r_2023", "r_2024", "r_2025", "optout_3cone_r"]].to_string(index=False))
    else:
        print("None!")
    print("\nNESTED F-TEST SUMMARY:")
    print(pd.DataFrame(ftest_rows).to_string(index=False))


if __name__ == "__main__":
    main()
