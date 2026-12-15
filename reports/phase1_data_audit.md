# Phase 1 Data Audit: NFL Big Data Bowl 2027

## 1. Table & Schema Verification

| table | rows | cols | pk_cols | pk_unique | missing_cols | unexpected_cols |
| --- | --- | --- | --- | --- | --- | --- |
| players.csv | 510 | 10 | nfl_id | True | None | None |
| combine_results.csv | 510 | 18 | nfl_id | True | None | None |
| player_career_successes.csv | 510 | 9 | nfl_id | True | None | None |
| games.csv | 1002 | 7 | game_id | True | None | None |
| player_play.csv | 314197 | 64 | game_id, play_id, nfl_id | True | None | None |
| combine_tracking.csv | 463189 | 14 | N/A |  | None | None |

- `combine_tracking.csv` has `o` column: **False**
- `game_tracking_2023.csv` has `o` column: **True**
- `player_play.csv` typo check (`visitor_team_win_probility_added`): **{'has_visitor_team_win_probility_added': True, 'has_visitor_team_win_probability_added': False}**

## 2. Prospect Cohort & Traditional Combine Coverage

### Draft Year & UDFA Breakdown
| draft_year | total_players | drafted | udfa |
| --- | --- | --- | --- |
| 2023 | 160 | 116 | 44 |
| 2024 | 177 | 141 | 36 |
| 2025 | 173 | 126 | 47 |

### Combine Results Participation by Position
| combine_position | total | forty_n | forty_pct | three_cone_n | three_cone_pct | short_shuttle_n | short_shuttle_pct | ngs_athleticism_score_n | ngs_final_score_n |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DB | 122 | 104 | 85.20 | 25 | 20.50 | 33 | 27.00 | 122 | 122 |
| OL | 121 | 95 | 78.50 | 61 | 50.40 | 64 | 52.90 | 121 | 121 |
| DL | 118 | 94 | 79.70 | 43 | 36.40 | 46 | 39.00 | 118 | 118 |
| WR | 107 | 97 | 90.70 | 33 | 30.80 | 38 | 35.50 | 107 | 107 |
| TE | 42 | 34 | 81.00 | 18 | 42.90 | 20 | 47.60 | 42 | 41 |
| ALL | 510 | 424 | 83.10 | 180 | 35.30 | 201 | 39.40 | 510 | 509 |

## 3. Combine 10 Hz Tracking & Opt-Out Audit
- Total frames: **463,189** | Unique `nfl_id` (PLAYER): **510** | Unique `event_id`: **6,310** | Events with BALL frames: **551**
- Entity counts: `{'PLAYER': 431094, 'BALL': 32095}`

### Drill Breakdown (`combine_tracking.csv`)
| drill_type | drill_name | n_players | n_events | events_with_ball | median_duration_sec | min_duration_sec | max_duration_sec | top_positions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FORTY_YARD_DASH | FORTY_YARD_DASH | 418 | 793 | 0 | 5.00 | 4.40 | 8.90 | DB(195), OL(179), DL(177) |
| SHORT_SHUTTLE | SHORT_SHUTTLE | 170 | 223 | 0 | 5.00 | 1.00 | 20.10 | OL(70), DL(44), TE(37) |
| SKILL_DRILLS_DB | BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 122 | 124 | 0 | 6.60 | 5.10 | 11.60 | DB(124) |
| SKILL_DRILLS_DB | BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 122 | 241 | 0 | 9.70 | 5.30 | 17.20 | DB(241) |
| SKILL_DRILLS_DB | BOX_DRILL | 122 | 125 | 0 | 7.40 | 4.00 | 13.50 | DB(125) |
| SKILL_DRILLS_DB | W_DRILL | 121 | 124 | 0 | 8.00 | 5.30 | 16.40 | DB(124) |
| SKILL_DRILLS_DB | GAUNTLET_DRILL | 119 | 123 | 0 | 10.10 | 7.70 | 12.40 | DB(123) |
| SKILL_DRILLS_DB | TERYL_AUSTIN_DRILL_2 | 111 | 113 | 0 | 8.30 | 6.70 | 14.60 | DB(113) |
| SKILL_DRILLS_DB | TERYL_AUSTIN_DRILL_1 | 101 | 103 | 0 | 7.50 | 5.80 | 10.00 | DB(103) |
| SKILL_DRILLS_DB | LINE_DRILL | 85 | 167 | 0 | 6.70 | 5.30 | 13.90 | DB(167) |
| SKILL_DRILLS_DB | LINE | 33 | 50 | 0 | 7.00 | 6.50 | 7.90 | DB(50) |
| SKILL_DRILLS_DL | PASS_RUSH_DRILL | 114 | 217 | 0 | 4.40 | 3.70 | 9.20 | DL(217) |
| SKILL_DRILLS_DL | FOUR_BAG_AGILITY_DRILL | 112 | 112 | 0 | 10.45 | 3.20 | 14.90 | DL(112) |
| SKILL_DRILLS_DL | FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION | 112 | 112 | 0 | 11.55 | 4.40 | 15.20 | DL(112) |
| SKILL_DRILLS_DL | RUN_AND_CLUB_DRILL | 112 | 113 | 0 | 7.00 | 5.60 | 12.10 | DL(113) |
| SKILL_DRILLS_DL | BODY_CONTROL_DRILL | 111 | 113 | 0 | 5.60 | 3.20 | 10.40 | DL(113) |
| SKILL_DRILLS_DL | RUN_THE_HOOP_DRILL | 109 | 119 | 0 | 7.50 | 6.30 | 9.50 | DL(119) |
| SKILL_DRILLS_DL | BACK_PEDAL_AND_REACT | 55 | 58 | 0 | 10.50 | 8.50 | 12.30 | DL(58) |
| SKILL_DRILLS_DL | SHORT_ZONE_BREAKS | 36 | 105 | 0 | 7.30 | 4.60 | 16.90 | DL(105) |
| SKILL_DRILLS_DL | SHORT_ZONE_BREAK_FLAT_WHEEL | 20 | 20 | 0 | 11.40 | 10.10 | 15.10 | DL(20) |
| SKILL_DRILLS_DL | SHORT_ZONE_BREAK_FORWARD | 20 | 20 | 0 | 5.75 | 5.00 | 12.80 | DL(20) |
| SKILL_DRILLS_DL | SHORT_ZONE_BREAK_INSIDE | 18 | 18 | 0 | 7.80 | 6.50 | 13.70 | DL(18) |
| SKILL_DRILLS_LB | BACK_PEDAL_AND_REACT | 4 | 4 | 0 | 11.25 | 10.50 | 11.40 | DL(4) |
| SKILL_DRILLS_LB | PASS_RUSH_DRILL | 4 | 8 | 0 | 4.75 | 4.30 | 10.20 | DL(8) |
| SKILL_DRILLS_LB | SHORT_ZONE_BREAKS | 4 | 14 | 0 | 8.05 | 5.90 | 12.00 | DL(14) |
| SKILL_DRILLS_LB | SHUFFLE_SPRINT_AND_COD_DRILL | 4 | 4 | 0 | 9.60 | 9.00 | 10.00 | DL(4) |
| SKILL_DRILLS_LB | WAVE_DRILL | 4 | 4 | 0 | 11.75 | 11.20 | 12.60 | DL(4) |
| SKILL_DRILLS_LB | FOUR_BAG_SHUFFLE_DRILL | 3 | 3 | 0 | 12.30 | 11.20 | 12.70 | DL(3) |
| SKILL_DRILLS_OL | FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 120 | 120 | 0 | 15.30 | 9.50 | 20.10 | OL(120) |
| SKILL_DRILLS_OL | PASS_RUSH_DROP | 120 | 239 | 0 | 4.30 | 2.40 | 8.40 | OL(239) |
| SKILL_DRILLS_OL | OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 119 | 119 | 0 | 3.70 | 2.10 | 20.80 | OL(119) |
| SKILL_DRILLS_OL | SCREEN_DRILL | 119 | 120 | 0 | 6.60 | 4.90 | 8.70 | OL(120) |
| SKILL_DRILLS_OL | OL_PULL_DRILL_DEEP_SHORT_PULL_LEFT | 98 | 98 | 0 | 4.30 | 3.30 | 11.30 | OL(98) |
| SKILL_DRILLS_OL | OL_PULL_DRILL_LONG_PULL_RIGHT | 93 | 93 | 0 | 4.90 | 4.10 | 7.70 | OL(93) |
| SKILL_DRILLS_OL | PASS_PRO-MIRROR_DRILL | 84 | 84 | 0 | 8.25 | 5.40 | 10.10 | OL(84) |
| SKILL_DRILLS_OL | PASS_PRO_MIRROR_DRILL | 37 | 37 | 0 | 8.80 | 7.40 | 16.00 | OL(37) |
| SKILL_DRILLS_TE | FLAT_ROUTE_LEFT | 42 | 42 | 17 | 5.10 | 4.50 | 8.10 | TE(42) |
| SKILL_DRILLS_TE | GAUNTLET_DRILL | 41 | 81 | 0 | 8.90 | 7.80 | 12.20 | TE(81) |
| SKILL_DRILLS_TE | HOOK_ROUTE_RIGHT | 41 | 45 | 17 | 6.30 | 4.50 | 9.00 | TE(45) |
| SKILL_DRILLS_TE | IN_ROUTE_LEFT | 40 | 43 | 18 | 6.20 | 4.10 | 8.20 | TE(43) |
| SKILL_DRILLS_TE | WHEEL_ROUTE_LEFT | 40 | 45 | 16 | 5.60 | 4.60 | 7.00 | TE(45) |
| SKILL_DRILLS_TE | BLOCK_EXPLOSION | 39 | 40 | 0 | 4.95 | 3.60 | 10.90 | TE(40) |
| SKILL_DRILLS_TE | CORNER_ROUTE | 30 | 61 | 34 | 6.80 | 5.90 | 9.70 | TE(61) |
| SKILL_DRILLS_TE | OVER_SHOULDER_ADJUST | 30 | 34 | 20 | 6.20 | 5.40 | 10.20 | TE(34) |
| SKILL_DRILLS_TE | END_ZONE_FADE_RIGHT | 28 | 35 | 19 | 4.10 | 3.40 | 5.10 | TE(35) |
| SKILL_DRILLS_TE | OVER_THE_SHOULDER_ADJUST | 12 | 12 | 0 | 6.15 | 5.80 | 7.10 | TE(12) |
| SKILL_DRILLS_WR | DAGGER_ROUTE_LEFT | 107 | 115 | 37 | 6.30 | 4.80 | 14.20 | WR(115) |
| SKILL_DRILLS_WR | GAUNTLET_DRILL | 107 | 200 | 0 | 9.00 | 7.10 | 11.00 | WR(200) |
| SKILL_DRILLS_WR | SLANT_ROUTE_LEFT | 107 | 110 | 36 | 4.20 | 2.00 | 5.40 | WR(110) |
| SKILL_DRILLS_WR | CURL_ROUTE_RIGHT | 103 | 110 | 33 | 5.50 | 2.90 | 10.30 | WR(110) |
| SKILL_DRILLS_WR | SLOT_STRIKE_ROUTE_LEFT | 101 | 102 | 34 | 6.05 | 3.30 | 11.90 | WR(102) |
| SKILL_DRILLS_WR | OVER_SHOULDER_ADJUST | 100 | 101 | 32 | 6.40 | 5.50 | 11.20 | WR(101) |
| SKILL_DRILLS_WR | COMEBACK_ROUTE_RIGHT | 98 | 110 | 36 | 5.30 | 4.50 | 11.90 | WR(110) |
| SKILL_DRILLS_WR | GO_ROUTE_RIGHT | 98 | 105 | 30 | 7.10 | 6.20 | 9.50 | WR(105) |
| SKILL_DRILLS_WR | RED_ZONE_FADE_RIGHT | 98 | 112 | 29 | 4.30 | 3.20 | 8.60 | WR(112) |
| SKILL_DRILLS_WR | SLOT_SAIL_ROUTE_RIGHT | 98 | 106 | 31 | 6.80 | 2.40 | 14.90 | WR(106) |
| SKILL_DRILLS_WR | POST_CORNER_ROUTE_RIGHT | 96 | 111 | 37 | 7.00 | 5.70 | 9.40 | WR(111) |
| SKILL_DRILLS_WR | SPEED_OUT_ROUTE_LEFT | 76 | 87 | 38 | 4.10 | 3.30 | 7.70 | WR(87) |
| SKILL_DRILLS_WR | POST_CORNER_ROUTE_LEFT | 70 | 80 | 0 | 5.20 | 4.40 | 6.80 | WR(80) |
| SKILL_DRILLS_WR | CIRCUS_ROUTE_LEFT | 37 | 43 | 37 | 5.50 | 4.30 | 14.50 | WR(43) |
| SKILL_DRILLS_WR | SPEED_OUT_LEFT | 31 | 37 | 0 | 4.40 | 4.00 | 5.00 | WR(37) |
| THREE_CONE_DRILL | THREE_CONE_DRILL | 160 | 203 | 0 | 7.80 | 0.90 | 10.00 | DL(60), OL(55), DB(31) |

### Position-Level Opt-Out vs. Tracking Capture Matrix
| combine_position | total_players | res_forty | res_three_cone | res_short_shuttle | trk_forty | trk_three_cone | trk_short_shuttle | trk_any_skill_drill | miss_3cone_but_has_skill | miss_3cone_and_shuttle_but_has_skill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DB | 122 | 104 | 25 | 33 | 102 | 24 | 28 | 122 | 97 | 89 |
| OL | 121 | 95 | 61 | 64 | 95 | 48 | 54 | 121 | 60 | 48 |
| DL | 118 | 94 | 43 | 46 | 93 | 45 | 38 | 118 | 75 | 67 |
| WR | 107 | 97 | 33 | 38 | 94 | 24 | 29 | 107 | 74 | 63 |
| TE | 42 | 34 | 18 | 20 | 34 | 19 | 21 | 42 | 24 | 20 |

### Combine Tracking Signal Quality
- PLAYER frame null counts: `{'x': 0, 'y': 0, 's': 0, 'a': 0, 'dis': 0, 'dir': 0, 'time': 0}`
- Sample 200-event `dt` cadence counts (seconds): `{'0.1': 9968}`
| metric | min | p01 | median | p99 | max |
| --- | --- | --- | --- | --- | --- |
| x | 1.30 | 11.43 | 44.67 | 99.98 | 103.90 |
| y | -7.20 | -1.02 | 25.90 | 52.77 | 66.28 |
| s | 0.00 | 0.14 | 4.98 | 10.73 | 11.85 |
| a | 0.00 | 0.14 | 2.57 | 7.40 | 10.72 |
| dir | 0.00 | 1.09 | 109.55 | 358.87 | 360.00 |

## 4. Games & Play-by-Play Outcome Coverage
### `games.csv` Breakdown
| season | season_type | n_games | min_week | max_week |
| --- | --- | --- | --- | --- |
| 2023 | POST | 13 | 19 | 23 |
| 2023 | PRE | 49 | 0 | 3 |
| 2023 | REG | 272 | 1 | 18 |
| 2024 | POST | 13 | 19 | 23 |
| 2024 | PRE | 49 | 0 | 3 |
| 2024 | REG | 272 | 1 | 18 |
| 2025 | POST | 13 | 19 | 23 |
| 2025 | PRE | 49 | 0 | 3 |
| 2025 | REG | 272 | 1 | 18 |

### `player_play.csv` Rows by Season, Season Type & Nullified Flag
| season | season_type | nullified | n_rows |
| --- | --- | --- | --- |
| 2023 | POST | N | 1506 |
| 2023 | POST | Y | 54 |
| 2023 | PRE | N | 9791 |
| 2023 | PRE | Y | 616 |
| 2023 | REG | N | 37644 |
| 2023 | REG | Y | 1144 |
| 2024 | POST | N | 4138 |
| 2024 | POST | Y | 213 |
| 2024 | PRE | N | 17603 |
| 2024 | PRE | Y | 1008 |
| 2024 | REG | N | 82378 |
| 2024 | REG | Y | 3184 |
| 2025 | POST | N | 7049 |
| 2025 | POST | Y | 209 |
| 2025 | PRE | N | 21208 |
| 2025 | PRE | Y | 1533 |
| 2025 | REG | N | 120390 |
| 2025 | REG | Y | 4529 |

- Valid REG non-nullified rows: **240,412** across **401** unique players

### Regular-Season Valid Plays per `combine_position`
| combine_position | players_ge_1 | players_ge_50 | players_ge_100 | players_ge_250 | median_plays | total_plays |
| --- | --- | --- | --- | --- | --- | --- |
| DL | 98 | 88 | 76 | 55 | 289.50 | 50407 |
| DB | 96 | 78 | 71 | 63 | 416.50 | 63995 |
| OL | 91 | 77 | 69 | 64 | 748.00 | 82848 |
| WR | 83 | 69 | 63 | 43 | 277.00 | 35427 |
| TE | 33 | 23 | 21 | 11 | 183.00 | 7735 |

### Outcome Metric Coverage (REG, non-nullified)
| group_metric | n_valid_plays | players_ge_1 | players_ge_20 | players_ge_50 |
| --- | --- | --- | --- | --- |
| REC (WR/TE/RB): route_ran | 43162 | 116 | 107 | 92 |
| REC (WR/TE/RB): separation_at_pass_forward | 37816 | 116 | 104 | 91 |
| REC (WR/TE/RB): cushion | 39705 | 116 | 104 | 91 |
| REC (WR/TE/RB): target == True | 7838 | 107 | 77 | 48 |
| REC (WR/TE/RB): YAC & exp_YAC both non-null | 4716 | 106 | 60 | 35 |
| WR only: route_ran | 35427 | 83 | 78 | 69 |
| WR only: separation_at_pass_forward | 31035 | 83 | 77 | 69 |
| WR only: target == True | 6513 | 79 | 59 | 36 |
| OL: peak_pressure_probability_allowed | 46492 | 89 | 79 | 70 |
| OL: pressure_allowed | 48697 | 89 | 80 | 70 |
| OL: sack_allowed | 48697 | 89 | 80 | 70 |
| OL: time_to_pressure_allowed | 4101 | 87 | 60 | 34 |
| OL: dropback_duration | 48697 | 89 | 80 | 70 |
| OL: pass_rushers_encountered | 48697 | 89 | 80 | 70 |
| DL/EDGE/LB: player_get_off | 33417 | 98 | 93 | 82 |
| DL/EDGE/LB: time_to_pressure | 2704 | 90 | 33 | 17 |
| DL/EDGE/LB: time_to_qb_hurry | 2760 | 90 | 34 | 17 |
| DL/EDGE/LB: quick_pressure | 2695 | 90 | 33 | 17 |
| DL/EDGE/LB: sack | 28970 | 98 | 89 | 79 |
| DL/EDGE/LB: tackle | 3455 | 90 | 50 | 22 |
| DL/EDGE/LB: tackle_for_loss | 3455 | 90 | 50 | 22 |
| DB: coverage_assignment | 39581 | 92 | 86 | 74 |
| DB: coverage_assignment_at_snap | 39272 | 92 | 86 | 73 |
| DB: team_coverage_man_zone | 63161 | 95 | 89 | 78 |
| DB: tackle | 5831 | 88 | 64 | 40 |
| DB: assist | 5831 | 88 | 64 | 40 |
| RB: rush_yards | 0 | 0 | 0 | 0 |

### Top 15 `route_ran` Values
| route_ran | n_plays |
| --- | --- |
| GO | 7694 |
| HITCH | 7050 |
| CROSS | 5487 |
| IN | 4603 |
| OUT | 4114 |
| POST | 4038 |
| CORNER | 3568 |
| SLANT | 2730 |
| FLAT | 2689 |
| SCREEN | 1093 |
| WHEEL | 73 |
| ANGLE | 42 |

### Career Successes Summary: `{'n_players': 510, 'players_with_off_snaps': 213, 'players_with_def_snaps': 193, 'players_with_st_snaps': 402, 'total_ap_1st': 6, 'total_ap_2nd': 2, 'total_pro_bowl': 14}`

## 5. Game Tracking Alignment Audit (`game_tracking_2023..2025.csv`)
| year | rows | unique_nfl_id | unique_games_total | games_REG | games_POST | games_UNMATCHED | frames_REG | frames_POST | frames_UNMATCHED | unique_game_plays | unique_player_plays | player_play_match_pct | reg_player_play_match_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2023.00 | 3665443.00 | 156.00 | 333.00 | 271.00 | 13.00 | 0.00 | 2822464.00 | 114085.00 | 0.00 | 31690.00 | 50911.00 | 99.12 | 98.91 |
| 2024.00 | 7827944.00 | 318.00 | 334.00 | 272.00 | 13.00 | 0.00 | 6225495.00 | 309862.00 | 0.00 | 40331.00 | 108720.00 | 99.21 | 99.03 |
| 2025.00 | 11160903.00 | 448.00 | 334.00 | 272.00 | 13.00 | 0.00 | 9060152.00 | 523090.00 | 0.00 | 42544.00 | 155313.00 | 99.23 | 99.23 |

### Top 20 Event Tags Across Game Tracking
| event | count |
| --- | --- |
| ball_snap | 314278 |
| pass_forward | 187479 |
| first_contact | 184368 |
| tackle | 184269 |
| pass_arrived | 141322 |
| pass_outcome_caught | 113171 |
| handoff | 92594 |
| pass_outcome_incomplete | 64869 |
| play_action | 51855 |
| out_of_bounds | 34791 |
| autoevent_passinterrupted | 24748 |
| run | 16589 |
| qb_sack | 12529 |
| man_in_motion | 10534 |
| line_set | 8759 |
| touchdown | 7794 |
| play_submit | 7781 |
| dropped_pass | 5496 |
| pass_outcome_touchdown | 4275 |
| pass_outcome_interception | 4264 |

### 2023 Game Tracking 100k Sample Signal Check
- Null %: `{'x': 0.0, 'y': 0.0, 's': 0.0, 'a': 0.0, 'dis': 0.0, 'o': 0.0, 'dir': 0.0}`
- `dt` cadence counts (seconds): `{'0.1': 98608}`
| metric | min | median | max |
| --- | --- | --- | --- |
| x | -0.93 | 62.10 | 121.82 |
| y | -3.88 | 27.03 | 58.07 |
| s | 0.00 | 2.10 | 10.06 |
| a | 0.00 | 1.39 | 9.93 |
| dis | 0.00 | 0.21 | 2.08 |
| o | 0.00 | 178.85 | 360.00 |
| dir | 0.00 | 178.52 | 360.00 |

## 6. Combine-to-NFL Overlap Matrix (Decision Table)
| angle | combine_drill_filter | nfl_outcome_filter | combine_tracked_players | overlap_gt_and_ge20_plays | overlap_gt_and_ge50_plays | overlap_ge20_with_ngs_and_40 | overlap_ge50_with_ngs_and_40 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1a. DL/EDGE Any SKILL_DRILLS_DL | SKILL_DRILLS_DL | player_get_off notna | 114 | 90 | 79 | 72 | 63 |
| 1b. DL/EDGE Hoop Drill | drill_name contains HOOP | player_get_off or time_to_pressure | 109 | 85 | 75 | 68 | 60 |
| 2a. OL Any SKILL_DRILLS_OL | SKILL_DRILLS_OL | peak_pressure_probability_allowed notna | 121 | 79 | 70 | 65 | 56 |
| 2b. OL Mirror Drill | drill_name contains MIRROR | peak_pressure_probability_allowed notna | 121 | 79 | 70 | 65 | 56 |
| 3a. WR Any SKILL_DRILLS_WR | SKILL_DRILLS_WR | WR route_ran notna | 107 | 78 | 69 | 71 | 64 |
| 3b. WR Any SKILL_DRILLS_WR (Sep) | SKILL_DRILLS_WR | WR separation_at_pass_forward notna | 107 | 77 | 69 | 71 | 64 |
| 3c. WR Gauntlet Drill (Routes) | drill_name contains GAUNTLET | WR route_ran notna | 267 | 78 | 69 | 71 | 64 |
| 4a. DB Any SKILL_DRILLS_DB | SKILL_DRILLS_DB | DB coverage_assignment notna | 122 | 86 | 74 | 75 | 64 |
| 4b. DB Backpedal Drill | drill_name contains BACK_PEDAL | DB coverage_assignment notna | 181 | 86 | 74 | 75 | 64 |
| 5a. All Pos THREE_CONE_DRILL | THREE_CONE_DRILL | Any REG non-nullified play | 160 | 120 | 110 | 110 | 103 |
| 5b. All Pos SHORT_SHUTTLE | SHORT_SHUTTLE | Any REG non-nullified play | 170 | 126 | 115 | 115 | 107 |
