"""Phase 1 comprehensive data audit for NFL Big Data Bowl 2027."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

BASE_DIR = Path(r"c:\Users\daud\Desktop\NFL Big Data Bowl 2027")
DATA_DIR = BASE_DIR / "data" / "nfl-big-data-bowl-2027"
REPORTS_DIR = BASE_DIR / "reports"

EXPECTED_FILES = [
    "players.csv",
    "combine_results.csv",
    "combine_tracking.csv",
    "player_career_successes.csv",
    "player_play.csv",
    "games.csv",
    "game_tracking_2023.csv",
    "game_tracking_2024.csv",
    "game_tracking_2025.csv",
]

EXPECTED_COLUMNS = {
    "players.csv": [
        "nfl_id",
        "display_name",
        "draft_year",
        "nfl_position",
        "birth_date",
        "college_name",
        "college_conference",
        "draft_round",
        "draft_pick_within_round",
        "draft_overall_pick",
    ],
    "combine_results.csv": [
        "draft_year",
        "nfl_id",
        "combine_position",
        "combine_height",
        "combine_weight",
        "hand_size",
        "arm_length",
        "wing_span",
        "ten_yd_split",
        "forty",
        "vertical",
        "broad_jump",
        "three_cone",
        "short_shuttle",
        "bench_reps",
        "ngs_athleticism_score",
        "ngs_college_production_score",
        "ngs_final_score",
    ],
    "combine_tracking.csv": [
        "draft_year",
        "event_id",
        "nfl_id",
        "entity_type",
        "time",
        "drill_type",
        "drill_name",
        "attempt",
        "x",
        "y",
        "s",
        "a",
        "dis",
        "dir",
    ],
    "player_career_successes.csv": [
        "nfl_id",
        "career_offensive_snaps",
        "career_defensive_snaps",
        "career_special_teams_snaps",
        "career_games_active",
        "career_games_started",
        "ap_all_pro_1st_team",
        "ap_all_pro_2nd_team",
        "pro_bowl_original_ballot",
    ],
    "games.csv": [
        "game_id",
        "game_key",
        "season",
        "season_type",
        "week",
        "home_team_abbr",
        "visitor_team_abbr",
    ],
    "game_tracking_2023.csv": [
        "game_id",
        "play_id",
        "nfl_id",
        "time",
        "x",
        "y",
        "s",
        "a",
        "dis",
        "o",
        "dir",
        "event",
    ],
}


def read_csv_fast(path: Path, usecols: list[str] | None = None, nrows: int | None = None) -> pd.DataFrame:
    """Read CSV with pyarrow engine when full read is requested, else C engine."""
    if nrows is None:
        try:
            return pd.read_csv(path, usecols=usecols, engine="pyarrow")
        except Exception:
            return pd.read_csv(path, usecols=usecols, low_memory=False)
    return pd.read_csv(path, usecols=usecols, nrows=nrows, low_memory=False)


def to_native(obj: Any) -> Any:
    """Recursively convert numpy/pandas scalars to JSON-serializable Python types."""
    if isinstance(obj, dict):
        return {str(k): to_native(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_native(v) for v in obj]
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        if np.isnan(obj):
            return None
        return float(obj)
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    if pd.isna(obj) if not isinstance(obj, (str, bytes)) else False:
        return None
    return obj


def md_table(df: pd.DataFrame, max_rows: int | None = None) -> str:
    """Render a DataFrame as a clean GitHub-flavored Markdown table."""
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
                vals.append(f"{v:.2f}")
            else:
                vals.append(str(v).replace("|", "/"))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def audit_tables_and_schemas(
    players: pd.DataFrame,
    combine_results: pd.DataFrame,
    career: pd.DataFrame,
    games: pd.DataFrame,
    player_play: pd.DataFrame,
    combine_tracking: pd.DataFrame,
    gt_2023_sample: pd.DataFrame,
) -> dict[str, Any]:
    """Verify table shapes, column schemas, and primary key uniqueness."""
    tables = {
        "players.csv": (players, ["nfl_id"]),
        "combine_results.csv": (combine_results, ["nfl_id"]),
        "player_career_successes.csv": (career, ["nfl_id"]),
        "games.csv": (games, ["game_id"]),
        "player_play.csv": (player_play, ["game_id", "play_id", "nfl_id"]),
        "combine_tracking.csv": (combine_tracking, None),
    }

    summary = {}
    for name, (df, pk_cols) in tables.items():
        cols = list(df.columns)
        expected = EXPECTED_COLUMNS.get(name)
        missing_cols = [c for c in expected if c not in cols] if expected else []
        extra_cols = [c for c in cols if c not in expected] if expected else []
        pk_unique = None
        pk_dups = None
        if pk_cols is not None:
            pk_dups = int(df.duplicated(subset=pk_cols).sum())
            pk_unique = pk_dups == 0
        summary[name] = {
            "rows": int(len(df)),
            "cols": int(len(cols)),
            "columns": cols,
            "missing_expected_cols": missing_cols,
            "unexpected_cols": extra_cols,
            "pk_cols": pk_cols,
            "pk_unique": pk_unique,
            "pk_duplicate_rows": pk_dups,
        }

    gt_cols = list(gt_2023_sample.columns)
    expected_gt = EXPECTED_COLUMNS["game_tracking_2023.csv"]
    summary["game_tracking_2023_schema"] = {
        "columns": gt_cols,
        "missing_expected_cols": [c for c in expected_gt if c not in gt_cols],
        "unexpected_cols": [c for c in gt_cols if c not in expected_gt],
        "has_o_column": "o" in gt_cols,
    }
    summary["combine_tracking_has_o_column"] = "o" in combine_tracking.columns
    summary["player_play_typo_check"] = {
        "has_visitor_team_win_probility_added": "visitor_team_win_probility_added" in player_play.columns,
        "has_visitor_team_win_probability_added": "visitor_team_win_probability_added" in player_play.columns,
    }
    return summary


def audit_prospect_cohort(players: pd.DataFrame, combine_results: pd.DataFrame) -> dict[str, Any]:
    """Audit draft cohorts, position counts, and traditional combine measurement coverage."""
    merged = players.merge(combine_results, on=["nfl_id", "draft_year"], how="outer", indicator=True)
    merge_status = merged["_merge"].value_counts().to_dict()

    cohort_by_year = (
        players.assign(is_udfa=players["draft_round"].isna())
        .groupby("draft_year", dropna=False)
        .agg(
            total_players=("nfl_id", "nunique"),
            drafted=("is_udfa", lambda s: int((~s).sum())),
            udfa=("is_udfa", lambda s: int(s.sum())),
        )
        .reset_index()
    )

    pos_counts_combine = (
        combine_results["combine_position"].value_counts(dropna=False).rename_axis("combine_position").reset_index(name="n_players")
    )
    pos_counts_nfl = (
        players["nfl_position"].value_counts(dropna=False).rename_axis("nfl_position").reset_index(name="n_players")
    )

    metrics = [
        "forty",
        "ten_yd_split",
        "vertical",
        "broad_jump",
        "three_cone",
        "short_shuttle",
        "bench_reps",
        "ngs_athleticism_score",
        "ngs_college_production_score",
        "ngs_final_score",
    ]
    rows = []
    for pos, grp in combine_results.groupby("combine_position", dropna=False):
        rec: dict[str, Any] = {"combine_position": pos, "total": len(grp)}
        for m in metrics:
            cnt = int(grp[m].notna().sum())
            pct = 100.0 * cnt / len(grp) if len(grp) else 0.0
            rec[f"{m}_n"] = cnt
            rec[f"{m}_pct"] = round(pct, 1)
        rows.append(rec)
    cov_df = pd.DataFrame(rows).sort_values("total", ascending=False).reset_index(drop=True)

    overall_cov = {"combine_position": "ALL", "total": len(combine_results)}
    for m in metrics:
        cnt = int(combine_results[m].notna().sum())
        overall_cov[f"{m}_n"] = cnt
        overall_cov[f"{m}_pct"] = round(100.0 * cnt / len(combine_results), 1)
    cov_df = pd.concat([cov_df, pd.DataFrame([overall_cov])], ignore_index=True)

    return {
        "players_combine_merge_status": merge_status,
        "cohort_by_year": cohort_by_year.to_dict(orient="records"),
        "combine_position_counts": pos_counts_combine.to_dict(orient="records"),
        "nfl_position_counts": pos_counts_nfl.to_dict(orient="records"),
        "combine_metric_coverage_by_pos": cov_df.to_dict(orient="records"),
    }


def audit_combine_tracking(combine_tracking: pd.DataFrame, combine_results: pd.DataFrame) -> dict[str, Any]:
    """Audit combine_tracking.csv drills, ball tracking, opt-out capture, and signal quality."""
    entity_counts = combine_tracking["entity_type"].value_counts(dropna=False).to_dict()
    total_frames = int(len(combine_tracking))
    player_frames = combine_tracking[combine_tracking["entity_type"] == "PLAYER"].copy()
    ball_frames = combine_tracking[combine_tracking["entity_type"] == "BALL"].copy()

    unique_player_ids = int(player_frames["nfl_id"].nunique(dropna=True))
    unique_events = int(combine_tracking["event_id"].nunique(dropna=True))
    events_with_ball_set = set(ball_frames["event_id"].dropna().unique())

    pos_map = combine_results.set_index("nfl_id")["combine_position"].to_dict()
    player_frames["combine_position"] = player_frames["nfl_id"].map(pos_map).fillna("UNKNOWN")

    # Compute duration per event from PLAYER timestamps
    player_frames["ts"] = pd.to_datetime(player_frames["time"], errors="coerce")
    ev_bounds = (
        player_frames.groupby(["drill_type", "drill_name", "event_id"], dropna=False)
        .agg(
            t_min=("ts", "min"),
            t_max=("ts", "max"),
            n_frames=("ts", "size"),
            nfl_id=("nfl_id", "first"),
            combine_position=("combine_position", "first"),
        )
        .reset_index()
    )
    ev_bounds["duration_sec"] = (ev_bounds["t_max"] - ev_bounds["t_min"]).dt.total_seconds()
    ev_bounds["has_ball"] = ev_bounds["event_id"].isin(events_with_ball_set)

    drill_rows = []
    for (dtype, dname), grp in ev_bounds.groupby(["drill_type", "drill_name"], dropna=False):
        top_pos = grp["combine_position"].value_counts().head(3)
        top_pos_str = ", ".join(f"{p}({c})" for p, c in top_pos.items())
        drill_rows.append(
            {
                "drill_type": dtype,
                "drill_name": dname,
                "n_players": int(grp["nfl_id"].nunique(dropna=True)),
                "n_events": int(grp["event_id"].nunique()),
                "events_with_ball": int(grp["has_ball"].sum()),
                "median_duration_sec": round(float(grp["duration_sec"].median()), 2),
                "min_duration_sec": round(float(grp["duration_sec"].min()), 2),
                "max_duration_sec": round(float(grp["duration_sec"].max()), 2),
                "top_positions": top_pos_str,
            }
        )
    drill_df = pd.DataFrame(drill_rows).sort_values(["drill_type", "n_players"], ascending=[True, False]).reset_index(drop=True)

    # Position-Level Opt-Out vs Tracking Matrix
    player_drills = (
        player_frames.groupby("nfl_id")["drill_type"]
        .apply(lambda s: set(s.dropna().astype(str)))
        .to_dict()
    )
    opt_rows = []
    for pos, grp in combine_results.groupby("combine_position", dropna=False):
        ids = grp["nfl_id"].tolist()
        n_total = len(ids)
        has_forty_res = grp["forty"].notna()
        has_3c_res = grp["three_cone"].notna()
        has_sh_res = grp["short_shuttle"].notna()

        trk_40 = sum(1 for pid in ids if "FORTY_YARD_DASH" in player_drills.get(pid, set()))
        trk_3c = sum(1 for pid in ids if "THREE_CONE_DRILL" in player_drills.get(pid, set()))
        trk_sh = sum(1 for pid in ids if "SHORT_SHUTTLE" in player_drills.get(pid, set()))
        has_skill_map = {
            pid: any(d.startswith("SKILL_DRILLS") for d in player_drills.get(pid, set())) for pid in ids
        }
        trk_skill = sum(1 for pid in ids if has_skill_map[pid])

        miss_3c_with_skill = sum(
            1 for pid, ok3c in zip(ids, has_3c_res) if (not ok3c) and has_skill_map[pid]
        )
        miss_both_with_skill = sum(
            1
            for pid, ok3c, oksh in zip(ids, has_3c_res, has_sh_res)
            if (not ok3c) and (not oksh) and has_skill_map[pid]
        )
        opt_rows.append(
            {
                "combine_position": pos,
                "total_players": n_total,
                "res_forty": int(has_forty_res.sum()),
                "res_three_cone": int(has_3c_res.sum()),
                "res_short_shuttle": int(has_sh_res.sum()),
                "trk_forty": trk_40,
                "trk_three_cone": trk_3c,
                "trk_short_shuttle": trk_sh,
                "trk_any_skill_drill": trk_skill,
                "miss_3cone_but_has_skill": miss_3c_with_skill,
                "miss_3cone_and_shuttle_but_has_skill": miss_both_with_skill,
            }
        )
    opt_df = pd.DataFrame(opt_rows).sort_values("total_players", ascending=False).reset_index(drop=True)

    # Signal quality check
    check_cols = ["x", "y", "s", "a", "dis", "dir", "time"]
    null_counts = {c: int(combine_tracking[c].isna().sum()) for c in check_cols}
    player_null_counts = {c: int(player_frames[c].isna().sum()) for c in check_cols}
    ranges = {}
    for c in ["x", "y", "s", "a", "dir"]:
        s_num = pd.to_numeric(player_frames[c], errors="coerce")
        ranges[c] = {
            "min": round(float(s_num.min()), 4),
            "p01": round(float(s_num.quantile(0.01)), 4),
            "median": round(float(s_num.median()), 4),
            "p99": round(float(s_num.quantile(0.99)), 4),
            "max": round(float(s_num.max()), 4),
        }

    sample_events = ev_bounds["event_id"].drop_duplicates().head(200).tolist()
    sample_pf = player_frames[player_frames["event_id"].isin(sample_events)].sort_values(["event_id", "ts"])
    dts = sample_pf.groupby("event_id")["ts"].diff().dt.total_seconds().dropna()
    dt_rounded = dts.round(3).value_counts().head(10).to_dict()

    return {
        "total_frames": total_frames,
        "entity_type_counts": entity_counts,
        "unique_player_ids_in_tracking": unique_player_ids,
        "unique_events": unique_events,
        "events_with_ball": len(events_with_ball_set),
        "drill_breakdown": drill_df.to_dict(orient="records"),
        "position_optout_matrix": opt_df.to_dict(orient="records"),
        "signal_quality": {
            "all_frames_nulls": null_counts,
            "player_frames_nulls": player_null_counts,
            "player_ranges": ranges,
            "sample_200_events_dt_counts": {str(k): int(v) for k, v in dt_rounded.items()},
            "sample_dt_count_total": int(len(dts)),
        },
    }


def audit_games_and_plays(
    games: pd.DataFrame,
    player_play: pd.DataFrame,
    players: pd.DataFrame,
    combine_results: pd.DataFrame,
    career: pd.DataFrame,
) -> dict[str, Any]:
    """Audit games, regular-season play counts, and outcome metric coverage."""
    games_summary = (
        games.groupby(["season", "season_type"], dropna=False)
        .agg(
            n_games=("game_id", "nunique"),
            min_week=("week", "min"),
            max_week=("week", "max"),
        )
        .reset_index()
    )

    pp = player_play.merge(games[["game_id", "season", "season_type", "week"]], on="game_id", how="left")
    pp = pp.merge(combine_results[["nfl_id", "combine_position"]], on="nfl_id", how="left")

    pp_season_type = (
        pp.assign(nullified=pp["play_nullified_by_penalty"].fillna("MISSING"))
        .groupby(["season", "season_type", "nullified"], dropna=False)
        .size()
        .reset_index(name="n_rows")
    )

    reg_valid = pp[(pp["season_type"] == "REG") & (pp["play_nullified_by_penalty"] != "Y")].copy()

    # Plays per player by combine_position
    counts_per_player = reg_valid.groupby(["combine_position", "nfl_id"]).size().reset_index(name="n_plays")
    pos_play_rows = []
    for pos, grp in counts_per_player.groupby("combine_position", dropna=False):
        pos_play_rows.append(
            {
                "combine_position": pos,
                "players_ge_1": int((grp["n_plays"] >= 1).sum()),
                "players_ge_50": int((grp["n_plays"] >= 50).sum()),
                "players_ge_100": int((grp["n_plays"] >= 100).sum()),
                "players_ge_250": int((grp["n_plays"] >= 250).sum()),
                "median_plays": round(float(grp["n_plays"].median()), 1),
                "total_plays": int(grp["n_plays"].sum()),
            }
        )
    pos_play_df = pd.DataFrame(pos_play_rows).sort_values("players_ge_1", ascending=False).reset_index(drop=True)

    def metric_cov(df_sub: pd.DataFrame, label: str, mask: pd.Series) -> dict[str, Any]:
        sub = df_sub.loc[mask]
        if sub.empty:
            return {
                "group_metric": label,
                "n_valid_plays": 0,
                "players_ge_1": 0,
                "players_ge_20": 0,
                "players_ge_50": 0,
            }
        vc = sub.groupby("nfl_id").size()
        return {
            "group_metric": label,
            "n_valid_plays": int(len(sub)),
            "players_ge_1": int((vc >= 1).sum()),
            "players_ge_20": int((vc >= 20).sum()),
            "players_ge_50": int((vc >= 50).sum()),
        }

    outcome_rows = []
    # Receivers
    rec_df = reg_valid[reg_valid["combine_position"].isin(["WR", "TE", "RB"])]
    outcome_rows.append(metric_cov(rec_df, "REC (WR/TE/RB): route_ran", rec_df["route_ran"].notna()))
    outcome_rows.append(metric_cov(rec_df, "REC (WR/TE/RB): separation_at_pass_forward", rec_df["separation_at_pass_forward"].notna()))
    outcome_rows.append(metric_cov(rec_df, "REC (WR/TE/RB): cushion", rec_df["cushion"].notna()))
    outcome_rows.append(metric_cov(rec_df, "REC (WR/TE/RB): target == True", rec_df["target"] == True))
    outcome_rows.append(
        metric_cov(
            rec_df,
            "REC (WR/TE/RB): YAC & exp_YAC both non-null",
            rec_df["yards_after_catch"].notna() & rec_df["expected_yards_after_catch"].notna(),
        )
    )
    wr_only = reg_valid[reg_valid["combine_position"] == "WR"]
    outcome_rows.append(metric_cov(wr_only, "WR only: route_ran", wr_only["route_ran"].notna()))
    outcome_rows.append(metric_cov(wr_only, "WR only: separation_at_pass_forward", wr_only["separation_at_pass_forward"].notna()))
    outcome_rows.append(metric_cov(wr_only, "WR only: target == True", wr_only["target"] == True))

    # OL
    ol_df = reg_valid[reg_valid["combine_position"].isin(["OL", "T", "G", "C"])]
    for col in [
        "peak_pressure_probability_allowed",
        "pressure_allowed",
        "sack_allowed",
        "time_to_pressure_allowed",
        "dropback_duration",
        "pass_rushers_encountered",
    ]:
        outcome_rows.append(metric_cov(ol_df, f"OL: {col}", ol_df[col].notna()))

    # Pass Rush / DL / EDGE / LB
    dl_lb_df = reg_valid[reg_valid["combine_position"].isin(["DE", "DT", "EDGE", "DL", "OLB", "ILB", "MLB", "LB", "NT"])]
    for col in [
        "player_get_off",
        "time_to_pressure",
        "time_to_qb_hurry",
        "quick_pressure",
        "sack",
        "tackle",
        "tackle_for_loss",
    ]:
        outcome_rows.append(metric_cov(dl_lb_df, f"DL/EDGE/LB: {col}", dl_lb_df[col].notna()))

    # DB
    db_df = reg_valid[reg_valid["combine_position"].isin(["CB", "S", "FS", "SS", "DB"])]
    for col in [
        "coverage_assignment",
        "coverage_assignment_at_snap",
        "team_coverage_man_zone",
        "tackle",
        "assist",
    ]:
        outcome_rows.append(metric_cov(db_df, f"DB: {col}", db_df[col].notna()))

    # RB rushing
    rb_df = reg_valid[reg_valid["combine_position"] == "RB"]
    outcome_rows.append(metric_cov(rb_df, "RB: rush_yards", rb_df["rush_yards"].notna()))

    top_routes = (
        reg_valid["route_ran"].dropna().value_counts().head(15).rename_axis("route_ran").reset_index(name="n_plays")
    )

    career_summary = {
        "n_players": int(len(career)),
        "players_with_off_snaps": int((career["career_offensive_snaps"] > 0).sum()),
        "players_with_def_snaps": int((career["career_defensive_snaps"] > 0).sum()),
        "players_with_st_snaps": int((career["career_special_teams_snaps"] > 0).sum()),
        "total_ap_1st": int(career["ap_all_pro_1st_team"].sum()),
        "total_ap_2nd": int(career["ap_all_pro_2nd_team"].sum()),
        "total_pro_bowl": int(career["pro_bowl_original_ballot"].sum()),
    }

    return {
        "games_summary": games_summary.to_dict(orient="records"),
        "player_play_by_season_type": pp_season_type.to_dict(orient="records"),
        "reg_valid_total_rows": int(len(reg_valid)),
        "reg_valid_unique_players": int(reg_valid["nfl_id"].nunique()),
        "plays_per_position": pos_play_df.to_dict(orient="records"),
        "outcome_coverage": outcome_rows,
        "top_15_routes": top_routes.to_dict(orient="records"),
        "career_summary": career_summary,
        "reg_valid_df": reg_valid,  # kept temporarily for overlap step, removed before JSON dump
    }


def audit_game_tracking(games: pd.DataFrame, player_play: pd.DataFrame) -> dict[str, Any]:
    """Audit game_tracking_2023..2025 alignment with games.csv and player_play.csv."""
    game_type_map = games.set_index("game_id")["season_type"].to_dict()
    pp_keys = set(zip(player_play["game_id"], player_play["play_id"], player_play["nfl_id"]))

    reg_game_ids = set(games.loc[games["season_type"] == "REG", "game_id"])
    reg_pp_keys = set(
        zip(
            player_play.loc[player_play["game_id"].isin(reg_game_ids), "game_id"],
            player_play.loc[player_play["game_id"].isin(reg_game_ids), "play_id"],
            player_play.loc[player_play["game_id"].isin(reg_game_ids), "nfl_id"],
        )
    )

    year_summaries = []
    event_counter: dict[str, int] = {}
    reg_players_seen: set[int] = set()

    for year in [2023, 2024, 2025]:
        path = DATA_DIR / f"game_tracking_{year}.csv"
        df = read_csv_fast(path, usecols=["game_id", "play_id", "nfl_id", "event"])
        n_rows = len(df)
        n_players = int(df["nfl_id"].nunique(dropna=True))

        g_types = df["game_id"].map(game_type_map).fillna("UNMATCHED")
        frame_by_type = g_types.value_counts().to_dict()

        unique_games = df[["game_id"]].drop_duplicates()
        unique_games["season_type"] = unique_games["game_id"].map(game_type_map).fillna("UNMATCHED")
        games_by_type = unique_games["season_type"].value_counts().to_dict()

        n_plays = int(df[["game_id", "play_id"]].drop_duplicates().shape[0])

        unique_triples = df[["game_id", "play_id", "nfl_id"]].drop_duplicates()
        triple_tuples = list(zip(unique_triples["game_id"], unique_triples["play_id"], unique_triples["nfl_id"]))
        n_triples = len(triple_tuples)
        matched_pp = sum(1 for t in triple_tuples if t in pp_keys)

        reg_mask = df["game_id"].isin(reg_game_ids)
        reg_players_seen.update(df.loc[reg_mask, "nfl_id"].dropna().astype(int).unique().tolist())

        reg_triples = unique_triples[unique_triples["game_id"].isin(reg_game_ids)]
        reg_triple_tuples = list(zip(reg_triples["game_id"], reg_triples["play_id"], reg_triples["nfl_id"]))
        matched_reg_pp = sum(1 for t in reg_triple_tuples if t in reg_pp_keys)

        ev_vc = df["event"].dropna().value_counts()
        for ev, cnt in ev_vc.items():
            event_counter[str(ev)] = event_counter.get(str(ev), 0) + int(cnt)

        year_summaries.append(
            {
                "year": year,
                "rows": int(n_rows),
                "unique_nfl_id": n_players,
                "unique_games_total": int(len(unique_games)),
                "games_REG": int(games_by_type.get("REG", 0)),
                "games_POST": int(games_by_type.get("POST", 0)),
                "games_UNMATCHED": int(games_by_type.get("UNMATCHED", 0)),
                "frames_REG": int(frame_by_type.get("REG", 0)),
                "frames_POST": int(frame_by_type.get("POST", 0)),
                "frames_UNMATCHED": int(frame_by_type.get("UNMATCHED", 0)),
                "unique_game_plays": n_plays,
                "unique_player_plays": int(n_triples),
                "player_play_match_pct": round(100.0 * matched_pp / n_triples, 2) if n_triples else 0.0,
                "reg_player_play_match_pct": round(100.0 * matched_reg_pp / len(reg_triple_tuples), 2)
                if reg_triple_tuples
                else 0.0,
            }
        )

    top_20_events = sorted(event_counter.items(), key=lambda kv: kv[1], reverse=True)[:20]

    # Sample first 100,000 rows of 2023 tracking for signal & cadence verification
    gt_sample = read_csv_fast(DATA_DIR / "game_tracking_2023.csv", nrows=100_000)
    num_cols = ["x", "y", "s", "a", "dis", "o", "dir"]
    null_rates = {c: round(100.0 * float(gt_sample[c].isna().mean()), 4) for c in num_cols}
    ranges = {}
    for c in num_cols:
        s_num = pd.to_numeric(gt_sample[c], errors="coerce")
        ranges[c] = {
            "min": round(float(s_num.min()), 4),
            "median": round(float(s_num.median()), 4),
            "max": round(float(s_num.max()), 4),
        }
    gt_sample["ts"] = pd.to_datetime(gt_sample["time"], errors="coerce")
    gt_sample_sorted = gt_sample.sort_values(["game_id", "play_id", "nfl_id", "ts"])
    dts = gt_sample_sorted.groupby(["game_id", "play_id", "nfl_id"])["ts"].diff().dt.total_seconds().dropna()
    dt_counts = dts.round(3).value_counts().head(10).to_dict()

    return {
        "year_summaries": year_summaries,
        "top_20_events": [{"event": k, "count": v} for k, v in top_20_events],
        "reg_players_seen_in_game_tracking": reg_players_seen,
        "sample_100k_2023": {
            "columns": list(gt_sample.columns),
            "null_pct": null_rates,
            "ranges": ranges,
            "dt_counts": {str(k): int(v) for k, v in dt_counts.items()},
        },
        "gt_sample_df": gt_sample,
    }


def compute_overlap_matrix(
    combine_results: pd.DataFrame,
    combine_tracking: pd.DataFrame,
    reg_valid: pd.DataFrame,
    reg_players_seen_gt: set[int],
) -> list[dict[str, Any]]:
    """Compute Combine-to-NFL overlap decision matrix for candidate competition angles."""
    pf = combine_tracking[combine_tracking["entity_type"] == "PLAYER"]

    # Map player -> set of drill_types and set of drill_names
    drills_by_type = pf.groupby("nfl_id")["drill_type"].apply(lambda s: set(s.dropna().astype(str))).to_dict()
    drills_by_name = pf.groupby("nfl_id")["drill_name"].apply(lambda s: set(s.dropna().astype(str))).to_dict()

    bench_ok = set(
        combine_results.loc[
            combine_results["ngs_athleticism_score"].notna() & combine_results["forty"].notna(),
            "nfl_id",
        ].astype(int)
    )

    def build_row(
        angle: str,
        drill_desc: str,
        combine_ids: set[int],
        outcome_df: pd.DataFrame,
        outcome_desc: str,
    ) -> dict[str, Any]:
        play_counts = outcome_df.groupby("nfl_id").size()
        ge_20 = set(play_counts[play_counts >= 20].index.astype(int))
        ge_50 = set(play_counts[play_counts >= 50].index.astype(int))

        ov_20 = combine_ids & ge_20 & reg_players_seen_gt
        ov_50 = combine_ids & ge_50 & reg_players_seen_gt
        ov_20_bench = ov_20 & bench_ok
        ov_50_bench = ov_50 & bench_ok
        return {
            "angle": angle,
            "combine_drill_filter": drill_desc,
            "nfl_outcome_filter": outcome_desc,
            "combine_tracked_players": len(combine_ids),
            "overlap_gt_and_ge20_plays": len(ov_20),
            "overlap_gt_and_ge50_plays": len(ov_50),
            "overlap_ge20_with_ngs_and_40": len(ov_20_bench),
            "overlap_ge50_with_ngs_and_40": len(ov_50_bench),
        }

    # 1. DL / EDGE Hoop & Skill Drills -> Pass Rush
    dl_skill_ids = {
        int(pid) for pid, dtypes in drills_by_type.items() if "SKILL_DRILLS_DL" in dtypes
    }
    dl_hoop_ids = {
        int(pid)
        for pid, dnames in drills_by_name.items()
        if any("HOOP" in dn for dn in dnames)
    }
    rush_plays = reg_valid[reg_valid["player_get_off"].notna()]
    rush_pressure_plays = reg_valid[reg_valid["player_get_off"].notna() | reg_valid["time_to_pressure"].notna()]

    # 2. OL Mirror / Pull / Skill Drills -> Pass Pro
    ol_skill_ids = {
        int(pid) for pid, dtypes in drills_by_type.items() if "SKILL_DRILLS_OL" in dtypes
    }
    ol_mirror_ids = {
        int(pid)
        for pid, dnames in drills_by_name.items()
        if any("MIRROR" in dn for dn in dnames)
    }
    ol_passpro = reg_valid[reg_valid["peak_pressure_probability_allowed"].notna()]

    # 3. WR Gauntlet / Skill Drills -> Separation & YACOE
    wr_skill_ids = {
        int(pid) for pid, dtypes in drills_by_type.items() if "SKILL_DRILLS_WR" in dtypes
    }
    wr_gauntlet_ids = {
        int(pid)
        for pid, dnames in drills_by_name.items()
        if any("GAUNTLET" in dn for dn in dnames)
    }
    wr_sep = reg_valid[
        (reg_valid["combine_position"] == "WR") & reg_valid["separation_at_pass_forward"].notna()
    ]
    wr_routes = reg_valid[
        (reg_valid["combine_position"] == "WR") & reg_valid["route_ran"].notna()
    ]

    # 4. DB Backpedal / Skill Drills -> Coverage / Tackles
    db_skill_ids = {
        int(pid) for pid, dtypes in drills_by_type.items() if "SKILL_DRILLS_DB" in dtypes
    }
    db_backpedal_ids = {
        int(pid)
        for pid, dnames in drills_by_name.items()
        if any("BACK_PEDAL" in dn or "BACKPEDAL" in dn for dn in dnames)
    }
    db_cov = reg_valid[
        reg_valid["combine_position"].isin(["CB", "S", "FS", "SS", "DB"])
        & reg_valid["coverage_assignment"].notna()
    ]

    # 5. All Three-Cone & Shuttle across positions -> overall plays
    tc_ids = {int(pid) for pid, dtypes in drills_by_type.items() if "THREE_CONE_DRILL" in dtypes}
    sh_ids = {int(pid) for pid, dtypes in drills_by_type.items() if "SHORT_SHUTTLE" in dtypes}

    rows = [
        build_row("1a. DL/EDGE Any SKILL_DRILLS_DL", "SKILL_DRILLS_DL", dl_skill_ids, rush_plays, "player_get_off notna"),
        build_row("1b. DL/EDGE Hoop Drill", "drill_name contains HOOP", dl_hoop_ids, rush_pressure_plays, "player_get_off or time_to_pressure"),
        build_row("2a. OL Any SKILL_DRILLS_OL", "SKILL_DRILLS_OL", ol_skill_ids, ol_passpro, "peak_pressure_probability_allowed notna"),
        build_row("2b. OL Mirror Drill", "drill_name contains MIRROR", ol_mirror_ids, ol_passpro, "peak_pressure_probability_allowed notna"),
        build_row("3a. WR Any SKILL_DRILLS_WR", "SKILL_DRILLS_WR", wr_skill_ids, wr_routes, "WR route_ran notna"),
        build_row("3b. WR Any SKILL_DRILLS_WR (Sep)", "SKILL_DRILLS_WR", wr_skill_ids, wr_sep, "WR separation_at_pass_forward notna"),
        build_row("3c. WR Gauntlet Drill (Routes)", "drill_name contains GAUNTLET", wr_gauntlet_ids, wr_routes, "WR route_ran notna"),
        build_row("4a. DB Any SKILL_DRILLS_DB", "SKILL_DRILLS_DB", db_skill_ids, db_cov, "DB coverage_assignment notna"),
        build_row("4b. DB Backpedal Drill", "drill_name contains BACK_PEDAL", db_backpedal_ids, db_cov, "DB coverage_assignment notna"),
        build_row("5a. All Pos THREE_CONE_DRILL", "THREE_CONE_DRILL", tc_ids, reg_valid, "Any REG non-nullified play"),
        build_row("5b. All Pos SHORT_SHUTTLE", "SHORT_SHUTTLE", sh_ids, reg_valid, "Any REG non-nullified play"),
    ]
    return rows


def build_markdown_report(audit: dict[str, Any]) -> str:
    """Format the audit dictionary as a clean Markdown report with zero em/en dashes."""
    lines: list[str] = [
        "# Phase 1 Data Audit: NFL Big Data Bowl 2027",
        "",
        "## 1. Table & Schema Verification",
        "",
    ]
    tbl_rows = []
    for name, info in audit["schema"].items():
        if name in ("game_tracking_2023_schema", "combine_tracking_has_o_column", "player_play_typo_check"):
            continue
        tbl_rows.append(
            {
                "table": name,
                "rows": info["rows"],
                "cols": info["cols"],
                "pk_cols": ", ".join(info["pk_cols"]) if info["pk_cols"] else "N/A",
                "pk_unique": info["pk_unique"],
                "missing_cols": ", ".join(info["missing_expected_cols"]) or "None",
                "unexpected_cols": ", ".join(info["unexpected_cols"]) or "None",
            }
        )
    lines.append(md_table(pd.DataFrame(tbl_rows)))
    lines.append("")
    lines.append(f"- `combine_tracking.csv` has `o` column: **{audit['schema']['combine_tracking_has_o_column']}**")
    lines.append(f"- `game_tracking_2023.csv` has `o` column: **{audit['schema']['game_tracking_2023_schema']['has_o_column']}**")
    lines.append(f"- `player_play.csv` typo check (`visitor_team_win_probility_added`): **{audit['schema']['player_play_typo_check']}**")
    lines.append("")

    lines.append("## 2. Prospect Cohort & Traditional Combine Coverage")
    lines.append("")
    lines.append("### Draft Year & UDFA Breakdown")
    lines.append(md_table(pd.DataFrame(audit["cohort"]["cohort_by_year"])))
    lines.append("")
    lines.append("### Combine Results Participation by Position")
    cov_df = pd.DataFrame(audit["cohort"]["combine_metric_coverage_by_pos"])
    cov_compact = cov_df[
        [
            "combine_position",
            "total",
            "forty_n",
            "forty_pct",
            "three_cone_n",
            "three_cone_pct",
            "short_shuttle_n",
            "short_shuttle_pct",
            "ngs_athleticism_score_n",
            "ngs_final_score_n",
        ]
    ]
    lines.append(md_table(cov_compact))
    lines.append("")

    lines.append("## 3. Combine 10 Hz Tracking & Opt-Out Audit")
    ct = audit["combine_tracking"]
    lines.append(
        f"- Total frames: **{ct['total_frames']:,}** | Unique `nfl_id` (PLAYER): **{ct['unique_player_ids_in_tracking']}** | "
        f"Unique `event_id`: **{ct['unique_events']:,}** | Events with BALL frames: **{ct['events_with_ball']:,}**"
    )
    lines.append(f"- Entity counts: `{ct['entity_type_counts']}`")
    lines.append("")
    lines.append("### Drill Breakdown (`combine_tracking.csv`)")
    lines.append(md_table(pd.DataFrame(ct["drill_breakdown"])))
    lines.append("")
    lines.append("### Position-Level Opt-Out vs. Tracking Capture Matrix")
    lines.append(md_table(pd.DataFrame(ct["position_optout_matrix"])))
    lines.append("")
    lines.append("### Combine Tracking Signal Quality")
    sq = ct["signal_quality"]
    lines.append(f"- PLAYER frame null counts: `{sq['player_frames_nulls']}`")
    lines.append(f"- Sample 200-event `dt` cadence counts (seconds): `{sq['sample_200_events_dt_counts']}`")
    ranges_df = pd.DataFrame(
        [{"metric": k, **v} for k, v in sq["player_ranges"].items()]
    )
    lines.append(md_table(ranges_df))
    lines.append("")

    lines.append("## 4. Games & Play-by-Play Outcome Coverage")
    gp = audit["games_and_plays"]
    lines.append("### `games.csv` Breakdown")
    lines.append(md_table(pd.DataFrame(gp["games_summary"])))
    lines.append("")
    lines.append("### `player_play.csv` Rows by Season, Season Type & Nullified Flag")
    lines.append(md_table(pd.DataFrame(gp["player_play_by_season_type"])))
    lines.append("")
    lines.append(
        f"- Valid REG non-nullified rows: **{gp['reg_valid_total_rows']:,}** across **{gp['reg_valid_unique_players']}** unique players"
    )
    lines.append("")
    lines.append("### Regular-Season Valid Plays per `combine_position`")
    lines.append(md_table(pd.DataFrame(gp["plays_per_position"])))
    lines.append("")
    lines.append("### Outcome Metric Coverage (REG, non-nullified)")
    lines.append(md_table(pd.DataFrame(gp["outcome_coverage"])))
    lines.append("")
    lines.append("### Top 15 `route_ran` Values")
    lines.append(md_table(pd.DataFrame(gp["top_15_routes"])))
    lines.append("")
    lines.append(f"### Career Successes Summary: `{gp['career_summary']}`")
    lines.append("")

    lines.append("## 5. Game Tracking Alignment Audit (`game_tracking_2023..2025.csv`)")
    gt = audit["game_tracking"]
    lines.append(md_table(pd.DataFrame(gt["year_summaries"])))
    lines.append("")
    lines.append("### Top 20 Event Tags Across Game Tracking")
    lines.append(md_table(pd.DataFrame(gt["top_20_events"])))
    lines.append("")
    lines.append("### 2023 Game Tracking 100k Sample Signal Check")
    lines.append(f"- Null %: `{gt['sample_100k_2023']['null_pct']}`")
    lines.append(f"- `dt` cadence counts (seconds): `{gt['sample_100k_2023']['dt_counts']}`")
    gt_ranges_df = pd.DataFrame(
        [{"metric": k, **v} for k, v in gt["sample_100k_2023"]["ranges"].items()]
    )
    lines.append(md_table(gt_ranges_df))
    lines.append("")

    lines.append("## 6. Combine-to-NFL Overlap Matrix (Decision Table)")
    lines.append(md_table(pd.DataFrame(audit["overlap_matrix"])))
    lines.append("")

    text = "\n".join(lines)
    # Guardrail check against em dash / en dash
    text = text.replace("\u2014", "-").replace("\u2013", "-")
    return text


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    missing = [f for f in EXPECTED_FILES if not (DATA_DIR / f).exists()]
    if missing:
        raise FileNotFoundError(f"Missing expected CSV files: {missing}")

    print("[1/6] Reading core tabular files...")
    players = read_csv_fast(DATA_DIR / "players.csv")
    combine_results = read_csv_fast(DATA_DIR / "combine_results.csv")
    career = read_csv_fast(DATA_DIR / "player_career_successes.csv")
    games = read_csv_fast(DATA_DIR / "games.csv")
    player_play = read_csv_fast(DATA_DIR / "player_play.csv")
    combine_tracking = read_csv_fast(DATA_DIR / "combine_tracking.csv")

    print("[2/6] Auditing game tracking files (2023-2025)...")
    gt_audit = audit_game_tracking(games, player_play)
    gt_sample_df = gt_audit.pop("gt_sample_df")
    reg_players_seen_gt = gt_audit.pop("reg_players_seen_in_game_tracking")

    print("[3/6] Auditing schemas & prospect cohorts...")
    schema_audit = audit_tables_and_schemas(
        players, combine_results, career, games, player_play, combine_tracking, gt_sample_df
    )
    cohort_audit = audit_prospect_cohort(players, combine_results)

    print("[4/6] Auditing combine 10 Hz tracking & opt-outs...")
    ct_audit = audit_combine_tracking(combine_tracking, combine_results)

    print("[5/6] Auditing games & regular-season outcome coverage...")
    gp_audit = audit_games_and_plays(games, player_play, players, combine_results, career)
    reg_valid = gp_audit.pop("reg_valid_df")

    print("[6/6] Computing Combine-to-NFL overlap decision matrix...")
    overlap_rows = compute_overlap_matrix(combine_results, combine_tracking, reg_valid, reg_players_seen_gt)

    audit_payload = {
        "schema": schema_audit,
        "cohort": cohort_audit,
        "combine_tracking": ct_audit,
        "games_and_plays": gp_audit,
        "game_tracking": gt_audit,
        "overlap_matrix": overlap_rows,
    }

    json_path = REPORTS_DIR / "phase1_data_audit.json"
    md_path = REPORTS_DIR / "phase1_data_audit.md"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(to_native(audit_payload), f, indent=2)

    md_text = build_markdown_report(audit_payload)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_text)

    print("\n=== AUDIT COMPLETE ===")
    print(f"Saved JSON: {json_path}")
    print(f"Saved MD:   {md_path}\n")
    print("OVERLAP DECISION MATRIX:")
    print(pd.DataFrame(overlap_rows).to_string(index=False))


if __name__ == "__main__":
    main()
