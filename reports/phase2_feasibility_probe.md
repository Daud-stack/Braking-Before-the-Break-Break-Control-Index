# Phase 2 Multi-Angle Feasibility Probe: DL/EDGE vs. OL

## 1. Combine Drill Geometry Diagnostics (Normalized Drill Names)
| drill_name | n_players | n_events | median_x_range | median_y_range | median_total_distance | median_peak_speed | median_duration_sec |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BODY_CONTROL_DRILL | 111 | 113 | 20.30 | 5.30 | 13.99 | 8.17 | 5.60 |
| FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE | 120 | 120 | 19.33 | 5.63 | 16.78 | 7.35 | 15.30 |
| FOUR_BAG_AGILITY_DRILL | 112 | 112 | 8.46 | 18.27 | 10.13 | 7.10 | 10.45 |
| OL_PULL_DRILL_FOLD_BLOCK_RIGHT | 119 | 119 | 10.75 | 6.57 | 5.64 | 7.10 | 3.70 |
| PASS_PRO_MIRROR_DRILL | 121 | 121 | 5.83 | 3.83 | 4.95 | 5.68 | 8.40 |
| PASS_RUSH_DRILL | 118 | 225 | 6.73 | 17.30 | 12.71 | 7.67 | 4.40 |
| PASS_RUSH_DROP | 120 | 239 | 10.17 | 1.99 | 3.80 | 5.97 | 4.30 |
| RUN_THE_HOOP_DRILL | 109 | 119 | 9.18 | 6.13 | 8.85 | 6.30 | 7.50 |

## 2. Regular-Season Outcome & Game-Tracking Coverage
- **DL/EDGE**: 33,417 valid REG plays | Matched in `game_tracking`: 33,417 | Missing `ball_snap`: 44 | Extracted: 33,336
- **DL sub-positions**: `[{'nfl_position': 'DE', 'dl_subpos': 'EDGE', 'n_players': 30}, {'nfl_position': 'DT', 'dl_subpos': 'IDL', 'n_players': 37}, {'nfl_position': 'NT', 'dl_subpos': 'IDL', 'n_players': 5}, {'nfl_position': 'OLB', 'dl_subpos': 'EDGE', 'n_players': 26}]`
- **OL**: 46,492 snaps with `peak_pressure_probability_allowed` | Excluded `unblocked_pressure==1.0`: 0 | Blocked-only snaps: 46,492
- **OL in `game_tracking`**: Matched: 46,492 | Missing `ball_snap`: 24 | Extracted: 46,386
- **OL sub-positions**: `[{'nfl_position': 'C', 'ol_subpos': 'IOL', 'n_players': 15}, {'nfl_position': 'G', 'ol_subpos': 'IOL', 'n_players': 39}, {'nfl_position': 'T', 'ol_subpos': 'OT', 'n_players': 35}]`

## 3. Angle 1: DL/EDGE Pass Rush (Hoop + Pass Rush + Agility)
- Players `>=30` snaps: **85** | `>=50` snaps: **82** | 3-Cone opt-outs (`>=30` snaps): **54**

### Top Combine & Baseline Correlations vs. Primary Outcome (Controlling for Weight & Sub-Position)
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| get_off_oe | broad_jump | 73 | -0.269 | 0.021 | -0.299 | 0.010 | -0.263 | 0.025 |
| get_off_oe | vertical | 75 | -0.272 | 0.018 | -0.314 | 0.006 | -0.221 | 0.056 |
| get_off_oe | ngs_final_score | 85 | -0.168 | 0.124 | -0.226 | 0.037 | -0.216 | 0.047 |
| get_off_oe | log_draft_pick | 85 | 0.125 | 0.254 | 0.197 | 0.070 | 0.195 | 0.074 |
| get_off_oe | pr_first_1s_dist | 85 | 0.094 | 0.394 | 0.131 | 0.232 | 0.185 | 0.089 |
| get_off_oe | hoop_speed_retention_arc | 78 | 0.194 | 0.089 | 0.217 | 0.057 | 0.180 | 0.116 |
| get_off_oe | bag_peak_ac | 81 | 0.064 | 0.573 | 0.143 | 0.204 | 0.175 | 0.118 |
| get_off_oe | arm_length | 85 | 0.038 | 0.733 | 0.130 | 0.236 | 0.147 | 0.179 |
| get_off_oe | hoop_peak_speed | 78 | -0.199 | 0.081 | -0.226 | 0.047 | -0.144 | 0.209 |
| get_off_oe | ngs_athleticism_score | 85 | -0.161 | 0.142 | -0.167 | 0.126 | -0.140 | 0.202 |
| get_off_oe | hoop_peak_decel | 78 | -0.186 | 0.104 | -0.161 | 0.159 | -0.112 | 0.329 |
| get_off_oe | short_shuttle | 32 | 0.225 | 0.215 | 0.163 | 0.374 | 0.111 | 0.547 |
| get_off_oe | forty | 69 | 0.230 | 0.057 | 0.214 | 0.077 | 0.106 | 0.388 |
| get_off_oe | hoop_p90_kappa_at_speed | 78 | -0.032 | 0.779 | -0.021 | 0.856 | 0.094 | 0.415 |
| get_off_oe | pr_first_1s_peak_at | 85 | -0.113 | 0.303 | 0.003 | 0.981 | 0.089 | 0.418 |
| get_off_oe | ten_yd_split | 69 | 0.201 | 0.098 | 0.204 | 0.093 | 0.083 | 0.497 |
| get_off_oe | hoop_active_duration | 78 | 0.271 | 0.016 | 0.207 | 0.070 | 0.078 | 0.495 |
| get_off_oe | pr_peak_ac | 85 | -0.066 | 0.550 | -0.050 | 0.651 | 0.078 | 0.478 |

### Combine -> Game 10 Hz Kinematic Translation (Top 15 by |partial_r|)
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| game_dl_p95_accel | three_cone | 31 | -0.843 | 0.000 | -0.798 | 0.000 | -0.491 | 0.005 |
| game_dl_x_burst_1s | three_cone | 31 | -0.696 | 0.000 | -0.704 | 0.000 | -0.377 | 0.036 |
| game_dl_first_1s_dist | three_cone | 31 | -0.750 | 0.000 | -0.717 | 0.000 | -0.359 | 0.047 |
| game_dl_p90_kappa | three_cone | 31 | -0.512 | 0.003 | -0.597 | 0.000 | -0.328 | 0.072 |
| game_dl_p95_ac | three_cone | 31 | -0.675 | 0.000 | -0.690 | 0.000 | -0.286 | 0.118 |
| game_dl_p95_accel | hoop_active_duration | 78 | -0.622 | 0.000 | -0.640 | 0.000 | -0.278 | 0.014 |
| game_dl_peak_speed | bc_peak_ac | 81 | 0.544 | 0.000 | 0.532 | 0.000 | 0.273 | 0.014 |
| game_dl_x_burst_1s | hoop_active_duration | 78 | -0.612 | 0.000 | -0.600 | 0.000 | -0.272 | 0.016 |
| game_dl_o_dir_cos | pr_peak_bend_power | 85 | -0.387 | 0.000 | -0.351 | 0.001 | -0.270 | 0.013 |
| game_dl_first_1s_dist | hoop_active_duration | 78 | -0.615 | 0.000 | -0.601 | 0.000 | -0.269 | 0.017 |
| game_dl_p90_kappa | bc_peak_ac | 81 | 0.479 | 0.000 | 0.491 | 0.000 | 0.247 | 0.026 |
| game_dl_o_dir_cos | pr_peak_ac | 85 | -0.373 | 0.000 | -0.317 | 0.003 | -0.245 | 0.024 |
| game_dl_p95_accel | forty | 69 | -0.800 | 0.000 | -0.805 | 0.000 | -0.240 | 0.047 |
| game_dl_x_burst_1s | hoop_first_1s_dist | 78 | 0.255 | 0.024 | 0.344 | 0.002 | 0.237 | 0.037 |
| game_dl_peak_speed | hoop_active_duration | 78 | -0.607 | 0.000 | -0.623 | 0.000 | -0.228 | 0.044 |

### Game 10 Hz Kinematics -> NFL Outcomes (Top 15 by |partial_r|)
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| get_off_oe_eb | game_dl_first_1s_dist | 85 | -0.511 | 0.000 | -0.510 | 0.000 | -0.603 | 0.000 |
| get_off_oe | game_dl_first_1s_dist | 85 | -0.505 | 0.000 | -0.501 | 0.000 | -0.591 | 0.000 |
| get_off_oe_eb | game_dl_x_burst_1s | 85 | -0.519 | 0.000 | -0.515 | 0.000 | -0.581 | 0.000 |
| get_off_oe | game_dl_x_burst_1s | 85 | -0.517 | 0.000 | -0.513 | 0.000 | -0.579 | 0.000 |
| pressure_oe_eb | game_dl_first_1s_dist | 85 | 0.187 | 0.086 | 0.262 | 0.016 | 0.348 | 0.001 |
| pressure_oe | game_dl_first_1s_dist | 85 | 0.196 | 0.073 | 0.252 | 0.020 | 0.330 | 0.002 |
| quick_pressure_oe | game_dl_first_1s_dist | 85 | 0.108 | 0.325 | 0.186 | 0.089 | 0.304 | 0.005 |
| pressure_oe_eb | game_dl_x_burst_1s | 85 | 0.134 | 0.220 | 0.200 | 0.066 | 0.252 | 0.020 |
| pressure_oe | game_dl_x_burst_1s | 85 | 0.140 | 0.201 | 0.184 | 0.091 | 0.229 | 0.035 |
| pressure_oe_eb | game_dl_p95_bend_power | 85 | 0.113 | 0.302 | 0.149 | 0.173 | 0.204 | 0.061 |
| quick_pressure_oe | game_dl_x_burst_1s | 85 | 0.056 | 0.613 | 0.119 | 0.278 | 0.197 | 0.071 |
| pressure_oe_eb | game_dl_peak_speed | 85 | 0.122 | 0.265 | 0.130 | 0.236 | 0.189 | 0.083 |
| quick_pressure_oe | game_dl_p95_bend_power | 85 | 0.071 | 0.519 | 0.085 | 0.438 | 0.189 | 0.084 |
| pressure_oe | game_dl_p95_bend_power | 85 | 0.116 | 0.291 | 0.123 | 0.261 | 0.148 | 0.175 |
| quick_pressure_oe | game_dl_p90_kappa | 85 | -0.092 | 0.405 | -0.112 | 0.308 | -0.143 | 0.193 |

### Out-of-Sample Cross-Validation (`>=30` Snaps, Primary Outcome)
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5x10_RepeatedKFold | 63 | get_off_oe | M0_Anthro_Pos | -0.1229 | 0.0666 | -0.1660 | 0.0000 |  |
| 5x10_RepeatedKFold | 63 | get_off_oe | M1_Stopwatch_NGS | -0.0758 | 0.0652 | -0.1674 | 0.0000 |  |
| 5x10_RepeatedKFold | 63 | get_off_oe | M2_Add_Draft | -0.0628 | 0.0648 | -0.1578 | 0.0001 |  |
| 5x10_RepeatedKFold | 63 | get_off_oe | M3_Track_Over_Stopwatch_Trio | -0.0823 | 0.0654 | -0.1517 | 0.0001 |  |
| 5x10_RepeatedKFold | 63 | get_off_oe | M4_Track_Over_Draft_Trio | -0.0757 | 0.0652 | -0.1459 | 0.0002 |  |
| 5x10_RepeatedKFold | 63 | get_off_oe | M3b_Track_Over_Stopwatch_InnerSel3 | -0.2138 | 0.0692 | -0.2449 | 0.0000 | bag_peak_ac(34), pr_first_1s_dist(33), hoop_speed_retention_arc(18), pr_peak_ac(16) |
| 5x10_RepeatedKFold | 63 | get_off_oe | M4b_Track_Over_Draft_InnerSel3 | -0.2008 | 0.0689 | -0.2325 | 0.0000 | bag_peak_ac(34), pr_first_1s_dist(33), hoop_speed_retention_arc(18), pr_peak_ac(16) |

### Out-of-Sample Cross-Validation (`>=50` Snaps, Primary Outcome)
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5x10_RepeatedKFold | 60 | get_off_oe | M0_Anthro_Pos | -0.1007 | 0.0665 | -0.0760 | 0.0627 |  |
| 5x10_RepeatedKFold | 60 | get_off_oe | M1_Stopwatch_NGS | -0.0863 | 0.0661 | -0.0710 | 0.0822 |  |
| 5x10_RepeatedKFold | 60 | get_off_oe | M2_Add_Draft | -0.0586 | 0.0652 | -0.0475 | 0.2455 |  |
| 5x10_RepeatedKFold | 60 | get_off_oe | M3_Track_Over_Stopwatch_Trio | -0.0788 | 0.0658 | -0.1099 | 0.0071 |  |
| 5x10_RepeatedKFold | 60 | get_off_oe | M4_Track_Over_Draft_Trio | -0.0574 | 0.0652 | -0.0898 | 0.0278 |  |
| 5x10_RepeatedKFold | 60 | get_off_oe | M3b_Track_Over_Stopwatch_InnerSel3 | -0.2015 | 0.0695 | -0.1206 | 0.0031 | bag_peak_ac(36), pr_first_1s_dist(28), hoop_active_duration(27), hoop_speed_retention_arc(19) |
| 5x10_RepeatedKFold | 60 | get_off_oe | M4b_Track_Over_Draft_InnerSel3 | -0.1690 | 0.0685 | -0.0983 | 0.0160 | bag_peak_ac(36), pr_first_1s_dist(28), hoop_active_duration(27), hoop_speed_retention_arc(19) |

### Out-of-Sample Cross-Validation (`>=30` Snaps, Secondary Outcomes)
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5x10_RepeatedKFold | 63 | pressure_oe | M0_Anthro_Pos | 0.0243 | 0.0231 | 0.1806 | 0.0000 |  |
| 5x10_RepeatedKFold | 63 | pressure_oe | M1_Stopwatch_NGS | 0.0375 | 0.0230 | 0.2122 | 0.0000 |  |
| 5x10_RepeatedKFold | 63 | pressure_oe | M2_Add_Draft | 0.0983 | 0.0222 | 0.3173 | 0.0000 |  |
| 5x10_RepeatedKFold | 63 | pressure_oe | M3_Track_Over_Stopwatch_Trio | 0.0141 | 0.0232 | 0.1740 | 0.0000 |  |
| 5x10_RepeatedKFold | 63 | pressure_oe | M4_Track_Over_Draft_Trio | 0.0504 | 0.0228 | 0.2631 | 0.0000 |  |
| 5x10_RepeatedKFold | 63 | pressure_oe | M3b_Track_Over_Stopwatch_InnerSel3 | -0.0678 | 0.0242 | 0.0826 | 0.0382 | hoop_peak_bend_power(27), hoop_active_duration(24), pr_peak_speed(24), hoop_peak_ac(19) |
| 5x10_RepeatedKFold | 63 | pressure_oe | M4b_Track_Over_Draft_InnerSel3 | -0.0298 | 0.0238 | 0.1770 | 0.0000 | hoop_peak_bend_power(27), hoop_active_duration(24), pr_peak_speed(24), hoop_peak_ac(19) |
| 5x10_RepeatedKFold | 63 | quick_pressure_oe | M0_Anthro_Pos | -0.0093 | 0.0106 | 0.0960 | 0.0159 |  |
| 5x10_RepeatedKFold | 63 | quick_pressure_oe | M1_Stopwatch_NGS | 0.0322 | 0.0104 | 0.1950 | 0.0000 |  |
| 5x10_RepeatedKFold | 63 | quick_pressure_oe | M2_Add_Draft | 0.0478 | 0.0103 | 0.2302 | 0.0000 |  |
| 5x10_RepeatedKFold | 63 | quick_pressure_oe | M3_Track_Over_Stopwatch_Trio | 0.0056 | 0.0105 | 0.1332 | 0.0008 |  |
| 5x10_RepeatedKFold | 63 | quick_pressure_oe | M4_Track_Over_Draft_Trio | 0.0171 | 0.0105 | 0.1671 | 0.0000 |  |
| 5x10_RepeatedKFold | 63 | quick_pressure_oe | M3b_Track_Over_Stopwatch_InnerSel3 | -0.0999 | 0.0111 | 0.0542 | 0.1746 | hoop_peak_omega(38), hoop_active_duration(24), hoop_first_1s_peak_at(13), pr_peak_decel(12) |
| 5x10_RepeatedKFold | 63 | quick_pressure_oe | M4b_Track_Over_Draft_InnerSel3 | -0.0730 | 0.0109 | 0.0826 | 0.0381 | hoop_peak_omega(38), hoop_active_duration(24), hoop_first_1s_peak_at(13), pr_peak_decel(12) |
| 5x10_RepeatedKFold | 63 | get_off_oe_eb | M0_Anthro_Pos | -0.1224 | 0.0593 | -0.1727 | 0.0000 |  |
| 5x10_RepeatedKFold | 63 | get_off_oe_eb | M1_Stopwatch_NGS | -0.0839 | 0.0582 | -0.1501 | 0.0002 |  |
| 5x10_RepeatedKFold | 63 | get_off_oe_eb | M2_Add_Draft | -0.0650 | 0.0577 | -0.1506 | 0.0001 |  |
| 5x10_RepeatedKFold | 63 | get_off_oe_eb | M3_Track_Over_Stopwatch_Trio | -0.0832 | 0.0582 | -0.1486 | 0.0002 |  |
| 5x10_RepeatedKFold | 63 | get_off_oe_eb | M4_Track_Over_Draft_Trio | -0.0780 | 0.0581 | -0.1419 | 0.0004 |  |
| 5x10_RepeatedKFold | 63 | get_off_oe_eb | M3b_Track_Over_Stopwatch_InnerSel3 | -0.2195 | 0.0618 | -0.2321 | 0.0000 | pr_first_1s_dist(34), bag_peak_ac(32), hoop_speed_retention_arc(18), pr_peak_ac(11) |
| 5x10_RepeatedKFold | 63 | get_off_oe_eb | M4b_Track_Over_Draft_InnerSel3 | -0.1983 | 0.0612 | -0.2219 | 0.0000 | pr_first_1s_dist(34), bag_peak_ac(32), hoop_speed_retention_arc(18), pr_peak_ac(11) |
| 5x10_RepeatedKFold | 63 | pressure_oe_eb | M0_Anthro_Pos | 0.0723 | 0.0162 | 0.2750 | 0.0000 |  |
| 5x10_RepeatedKFold | 63 | pressure_oe_eb | M1_Stopwatch_NGS | 0.1017 | 0.0159 | 0.3219 | 0.0000 |  |
| 5x10_RepeatedKFold | 63 | pressure_oe_eb | M2_Add_Draft | 0.1532 | 0.0155 | 0.3918 | 0.0000 |  |
| 5x10_RepeatedKFold | 63 | pressure_oe_eb | M3_Track_Over_Stopwatch_Trio | 0.0844 | 0.0161 | 0.2989 | 0.0000 |  |
| 5x10_RepeatedKFold | 63 | pressure_oe_eb | M4_Track_Over_Draft_Trio | 0.1203 | 0.0158 | 0.3583 | 0.0000 |  |
| 5x10_RepeatedKFold | 63 | pressure_oe_eb | M3b_Track_Over_Stopwatch_InnerSel3 | 0.0000 | 0.0168 | 0.2142 | 0.0000 | hoop_peak_bend_power(28), hoop_peak_ac(25), hoop_speed_retention_arc(21), hoop_active_duration(19) |
| 5x10_RepeatedKFold | 63 | pressure_oe_eb | M4b_Track_Over_Draft_InnerSel3 | 0.0390 | 0.0165 | 0.2764 | 0.0000 | hoop_peak_bend_power(28), hoop_peak_ac(25), hoop_speed_retention_arc(21), hoop_active_duration(19) |

### 3-Cone Opt-Out Subgroup Signal (`>=30` Snaps, `three_cone` is null)
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| get_off_oe | pr_first_1s_dist | 54 | 0.294 | 0.031 | 0.350 | 0.009 | 0.445 | 0.001 |
| get_off_oe | hoop_speed_retention_arc | 49 | 0.330 | 0.020 | 0.330 | 0.021 | 0.333 | 0.019 |
| get_off_oe | bag_peak_ac | 50 | 0.214 | 0.136 | 0.304 | 0.032 | 0.330 | 0.019 |
| get_off_oe | ngs_athleticism_score | 54 | -0.300 | 0.028 | -0.313 | 0.021 | -0.304 | 0.026 |
| get_off_oe | pr_first_1s_peak_at | 54 | -0.025 | 0.859 | 0.118 | 0.396 | 0.221 | 0.108 |
| get_off_oe | hoop_peak_speed | 49 | -0.256 | 0.076 | -0.259 | 0.073 | -0.210 | 0.148 |
| get_off_oe | hoop_first_1s_dist | 49 | -0.129 | 0.375 | -0.200 | 0.168 | -0.181 | 0.212 |
| get_off_oe | hoop_peak_decel | 49 | -0.229 | 0.113 | -0.201 | 0.165 | -0.166 | 0.255 |
| get_off_oe | bc_peak_speed | 50 | -0.244 | 0.088 | -0.178 | 0.217 | -0.137 | 0.344 |
| get_off_oe | forty | 41 | 0.191 | 0.233 | 0.165 | 0.302 | 0.129 | 0.422 |

### Sub-Position `EDGE`: Top Univariate Correlations
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| get_off_oe | log_draft_pick | 48 | 0.285 | 0.050 | 0.376 | 0.009 | 0.380 | 0.008 |
| get_off_oe | ngs_final_score | 48 | -0.294 | 0.043 | -0.356 | 0.013 | -0.374 | 0.009 |
| get_off_oe | short_shuttle | 17 | 0.319 | 0.213 | 0.310 | 0.226 | 0.294 | 0.253 |
| get_off_oe | arm_length | 48 | 0.052 | 0.727 | 0.246 | 0.091 | 0.266 | 0.068 |
| get_off_oe | hoop_p90_kappa_at_speed | 45 | 0.179 | 0.240 | 0.235 | 0.120 | 0.257 | 0.089 |
| get_off_oe | broad_jump | 41 | -0.241 | 0.130 | -0.287 | 0.068 | -0.240 | 0.130 |
| get_off_oe | bag_peak_ac | 44 | 0.143 | 0.354 | 0.224 | 0.145 | 0.239 | 0.118 |
| get_off_oe | ngs_athleticism_score | 48 | -0.121 | 0.413 | -0.150 | 0.310 | -0.228 | 0.119 |
| get_off_oe | hoop_peak_bend_power | 45 | 0.143 | 0.348 | 0.148 | 0.333 | 0.189 | 0.214 |
| get_off_oe | pr_active_duration | 48 | 0.089 | 0.548 | 0.231 | 0.115 | 0.173 | 0.239 |
| get_off_oe | hoop_peak_decel | 45 | -0.211 | 0.163 | -0.198 | 0.191 | -0.164 | 0.281 |
| get_off_oe | pr_first_1s_dist | 48 | 0.071 | 0.633 | 0.131 | 0.374 | 0.160 | 0.276 |

### Sub-Position `IDL`: Top Univariate Correlations
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| get_off_oe | vertical | 33 | -0.558 | 0.001 | -0.575 | 0.000 | -0.375 | 0.032 |
| get_off_oe | hoop_first_1s_peak_at | 33 | -0.385 | 0.027 | -0.377 | 0.031 | -0.335 | 0.057 |
| get_off_oe | broad_jump | 32 | -0.512 | 0.003 | -0.523 | 0.002 | -0.270 | 0.136 |
| get_off_oe | pr_active_duration | 37 | -0.151 | 0.374 | -0.192 | 0.256 | -0.253 | 0.131 |
| get_off_oe | short_shuttle | 15 | 0.166 | 0.554 | 0.111 | 0.693 | -0.239 | 0.390 |
| get_off_oe | pr_first_1s_dist | 37 | 0.117 | 0.490 | 0.156 | 0.357 | 0.218 | 0.194 |
| get_off_oe | hoop_peak_omega | 33 | 0.041 | 0.822 | 0.093 | 0.606 | 0.215 | 0.229 |
| get_off_oe | hoop_speed_retention_arc | 33 | 0.324 | 0.066 | 0.348 | 0.047 | 0.214 | 0.232 |
| get_off_oe | hoop_first_1s_dist | 33 | -0.287 | 0.105 | -0.252 | 0.157 | -0.171 | 0.342 |
| get_off_oe | hoop_peak_speed | 33 | -0.370 | 0.034 | -0.394 | 0.023 | -0.163 | 0.364 |
| get_off_oe | pr_first_1s_peak_at | 37 | -0.108 | 0.524 | 0.003 | 0.988 | 0.141 | 0.406 |
| get_off_oe | bag_peak_ac | 37 | -0.008 | 0.962 | 0.103 | 0.543 | 0.122 | 0.470 |

### Sub-Position `EDGE`: LOOCV Benchmark
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LOOCV | 35 | get_off_oe | M0_Anthro_Pos | -0.1577 | 0.0625 | -0.2448 | 0.1563 |  |
| LOOCV | 35 | get_off_oe | M1_Stopwatch_NGS | -0.1329 | 0.0618 | -0.2141 | 0.2167 |  |
| LOOCV | 35 | get_off_oe | M2_Add_Draft | -0.0770 | 0.0603 | -0.0158 | 0.9283 |  |
| LOOCV | 35 | get_off_oe | M3_Track_Over_Stopwatch_Trio | -0.1820 | 0.0632 | -0.4724 | 0.0042 |  |
| LOOCV | 35 | get_off_oe | M4_Track_Over_Draft_Trio | -0.1668 | 0.0628 | -0.2657 | 0.1229 |  |
| LOOCV | 35 | get_off_oe | M3b_Track_Over_Stopwatch_InnerSel3 | -0.3059 | 0.0664 | -0.2387 | 0.1673 | bag_peak_ac(33), pr_peak_ac(32), hoop_p90_kappa_at_speed(31), hoop_peak_bend_power(2) |
| LOOCV | 35 | get_off_oe | M4b_Track_Over_Draft_InnerSel3 | -0.2619 | 0.0653 | -0.0811 | 0.6434 | bag_peak_ac(33), pr_peak_ac(32), hoop_p90_kappa_at_speed(31), hoop_peak_bend_power(2) |

### Sub-Position `IDL`: LOOCV Benchmark
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LOOCV | 28 | get_off_oe | M0_Anthro_Pos | -0.1695 | 0.0739 | -0.3715 | 0.0516 |  |
| LOOCV | 28 | get_off_oe | M1_Stopwatch_NGS | -0.1477 | 0.0732 | -0.3974 | 0.0362 |  |
| LOOCV | 28 | get_off_oe | M2_Add_Draft | -0.1671 | 0.0738 | -0.4243 | 0.0244 |  |
| LOOCV | 28 | get_off_oe | M3_Track_Over_Stopwatch_Trio | -0.1501 | 0.0732 | -0.3910 | 0.0397 |  |
| LOOCV | 28 | get_off_oe | M4_Track_Over_Draft_Trio | -0.1564 | 0.0735 | -0.4332 | 0.0213 |  |
| LOOCV | 28 | get_off_oe | M3b_Track_Over_Stopwatch_InnerSel3 | -0.8479 | 0.0929 | -0.3744 | 0.0497 | hoop_first_1s_peak_at(28), pr_active_duration(22), hoop_peak_omega(9), hoop_speed_retention_arc(7) |
| LOOCV | 28 | get_off_oe | M4b_Track_Over_Draft_InnerSel3 | -0.6823 | 0.0886 | -0.4635 | 0.0130 | hoop_first_1s_peak_at(28), pr_active_duration(22), hoop_peak_omega(9), hoop_speed_retention_arc(7) |

## 3. Angle 2: OL Pass Protection (Mirror + Drop + Wave + Pull)
- Players `>=30` snaps: **74** | `>=50` snaps: **70** | 3-Cone opt-outs (`>=30` snaps): **38**

### Top Combine & Baseline Correlations vs. Primary Outcome (Controlling for Weight & Sub-Position)
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| peak_prob_oe | log_draft_pick | 74 | 0.360 | 0.002 | 0.322 | 0.005 | 0.333 | 0.004 |
| peak_prob_oe | wave_p95_accel | 74 | -0.307 | 0.008 | -0.273 | 0.018 | -0.288 | 0.013 |
| peak_prob_oe | ngs_final_score | 74 | -0.291 | 0.012 | -0.292 | 0.012 | -0.276 | 0.017 |
| peak_prob_oe | wave_mean_speed | 74 | -0.206 | 0.078 | -0.201 | 0.086 | -0.242 | 0.038 |
| peak_prob_oe | drop_time_to_peak_speed | 73 | 0.044 | 0.711 | 0.244 | 0.038 | 0.242 | 0.039 |
| peak_prob_oe | drop_peak_speed | 73 | -0.104 | 0.382 | -0.178 | 0.132 | -0.216 | 0.067 |
| peak_prob_oe | pull_peak_speed | 73 | -0.147 | 0.214 | -0.206 | 0.080 | -0.212 | 0.071 |
| peak_prob_oe | wave_peak_decel | 74 | -0.235 | 0.044 | -0.202 | 0.085 | -0.208 | 0.075 |
| peak_prob_oe | pull_first_1s_dist | 73 | -0.136 | 0.251 | -0.130 | 0.271 | -0.179 | 0.130 |
| peak_prob_oe | drop_p95_accel | 73 | -0.069 | 0.559 | -0.077 | 0.517 | -0.151 | 0.203 |
| peak_prob_oe | forty | 60 | 0.181 | 0.168 | 0.120 | 0.360 | 0.143 | 0.275 |
| peak_prob_oe | short_shuttle | 40 | -0.013 | 0.935 | 0.002 | 0.989 | 0.142 | 0.381 |
| peak_prob_oe | ngs_athleticism_score | 74 | -0.163 | 0.166 | -0.112 | 0.343 | -0.136 | 0.248 |
| peak_prob_oe | mirror_high_ac_frac | 74 | 0.099 | 0.403 | 0.162 | 0.169 | 0.129 | 0.272 |
| peak_prob_oe | broad_jump | 62 | 0.126 | 0.331 | 0.153 | 0.235 | 0.122 | 0.345 |
| peak_prob_oe | drop_peak_decel | 73 | 0.131 | 0.271 | 0.118 | 0.322 | 0.117 | 0.326 |
| peak_prob_oe | mirror_p95_jerk | 74 | -0.132 | 0.262 | -0.080 | 0.500 | -0.113 | 0.337 |
| peak_prob_oe | three_cone | 36 | -0.046 | 0.789 | 0.019 | 0.910 | 0.105 | 0.542 |

### Combine -> Game 10 Hz Kinematic Translation (Top 15 by |partial_r|)
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| game_ol_kick_depth_1s | mirror_mean_speed | 74 | -0.291 | 0.012 | -0.305 | 0.008 | -0.372 | 0.001 |
| game_ol_kick_depth_1s | mirror_reversal_dwell_sec | 74 | 0.215 | 0.066 | 0.116 | 0.325 | 0.319 | 0.006 |
| game_ol_kick_depth_1s | wave_mean_speed | 74 | 0.115 | 0.328 | 0.119 | 0.312 | 0.302 | 0.009 |
| game_ol_p95_lat_accel | mirror_peak_decel | 74 | 0.199 | 0.089 | 0.186 | 0.112 | 0.296 | 0.010 |
| game_ol_kick_depth_1s | wave_p95_ac | 74 | 0.256 | 0.028 | 0.288 | 0.013 | 0.277 | 0.017 |
| game_ol_p95_ac | mirror_peak_decel | 74 | 0.185 | 0.116 | 0.158 | 0.180 | 0.273 | 0.019 |
| game_ol_anchor_decel | mirror_mean_speed | 74 | -0.179 | 0.128 | -0.228 | 0.051 | -0.272 | 0.019 |
| game_ol_anchor_decel | mirror_p95_accel | 74 | -0.174 | 0.137 | -0.215 | 0.066 | -0.263 | 0.024 |
| game_ol_p95_lat_speed | mirror_peak_decel | 74 | 0.238 | 0.041 | 0.235 | 0.044 | 0.262 | 0.024 |
| game_ol_o_std_deg | drop_active_duration | 73 | -0.181 | 0.124 | -0.134 | 0.259 | -0.259 | 0.027 |
| game_ol_anchor_decel | three_cone | 36 | -0.288 | 0.089 | -0.330 | 0.049 | -0.254 | 0.136 |
| game_ol_o_std_deg | mirror_p95_jerk | 74 | 0.171 | 0.146 | 0.205 | 0.080 | 0.252 | 0.030 |
| game_ol_anchor_decel | mirror_speed_std_to_mean | 74 | 0.219 | 0.061 | 0.201 | 0.087 | 0.252 | 0.030 |
| game_ol_anchor_decel | mirror_high_ac_frac | 74 | -0.242 | 0.038 | -0.197 | 0.092 | -0.248 | 0.033 |
| game_ol_o_std_deg | mirror_peak_decel | 74 | 0.133 | 0.258 | 0.136 | 0.248 | 0.246 | 0.034 |

### Game 10 Hz Kinematics -> NFL Outcomes (Top 15 by |partial_r|)
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pressure_allowed_oe_eb | game_ol_o_std_deg | 74 | 0.236 | 0.043 | 0.264 | 0.023 | 0.287 | 0.013 |
| pressure_allowed_oe | game_ol_o_std_deg | 74 | 0.204 | 0.081 | 0.242 | 0.038 | 0.282 | 0.015 |
| peak_prob_oe | game_ol_o_std_deg | 74 | 0.158 | 0.178 | 0.203 | 0.083 | 0.260 | 0.025 |
| peak_prob_oe_eb | game_ol_o_std_deg | 74 | 0.164 | 0.164 | 0.205 | 0.080 | 0.241 | 0.038 |
| peak_prob_oe | game_ol_anchor_decel | 74 | -0.172 | 0.143 | -0.152 | 0.196 | -0.192 | 0.101 |
| peak_prob_oe_eb | game_ol_anchor_decel | 74 | -0.180 | 0.126 | -0.157 | 0.181 | -0.191 | 0.103 |
| pressure_allowed_oe_eb | game_ol_p95_jerk | 74 | 0.137 | 0.245 | 0.169 | 0.151 | 0.155 | 0.188 |
| pressure_allowed_oe | game_ol_p95_jerk | 74 | 0.144 | 0.221 | 0.161 | 0.171 | 0.154 | 0.189 |
| peak_prob_oe | game_ol_p95_ac | 74 | 0.078 | 0.508 | 0.122 | 0.299 | 0.125 | 0.289 |
| peak_prob_oe_eb | game_ol_kick_depth_1s | 74 | 0.147 | 0.212 | 0.169 | 0.149 | 0.121 | 0.303 |
| pressure_allowed_oe_eb | game_ol_anchor_decel | 74 | -0.141 | 0.231 | -0.092 | 0.435 | -0.102 | 0.387 |
| peak_prob_oe_eb | game_ol_p95_ac | 74 | 0.080 | 0.498 | 0.122 | 0.301 | 0.101 | 0.390 |
| pressure_allowed_oe_eb | game_ol_p95_ac | 74 | 0.109 | 0.357 | 0.143 | 0.224 | 0.096 | 0.414 |
| peak_prob_oe | game_ol_kick_depth_1s | 74 | 0.119 | 0.314 | 0.134 | 0.254 | 0.093 | 0.429 |
| pressure_allowed_oe | game_ol_p95_ac | 74 | 0.087 | 0.459 | 0.118 | 0.318 | 0.087 | 0.459 |

### Out-of-Sample Cross-Validation (`>=30` Snaps, Primary Outcome)
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5x10_RepeatedKFold | 59 | peak_prob_oe | M0_Anthro_Pos | -0.0959 | 0.0227 | -0.2465 | 0.0000 |  |
| 5x10_RepeatedKFold | 59 | peak_prob_oe | M1_Stopwatch_NGS | -0.1051 | 0.0228 | -0.1747 | 0.0000 |  |
| 5x10_RepeatedKFold | 59 | peak_prob_oe | M2_Add_Draft | -0.0643 | 0.0224 | 0.0466 | 0.2588 |  |
| 5x10_RepeatedKFold | 59 | peak_prob_oe | M3_Track_Over_Stopwatch_Trio | -0.1005 | 0.0228 | -0.2368 | 0.0000 |  |
| 5x10_RepeatedKFold | 59 | peak_prob_oe | M4_Track_Over_Draft_Trio | -0.1154 | 0.0229 | -0.0804 | 0.0510 |  |
| 5x10_RepeatedKFold | 59 | peak_prob_oe | M3b_Track_Over_Stopwatch_InnerSel3 | -0.1311 | 0.0231 | -0.0304 | 0.4608 | pull_peak_speed(41), wave_p95_accel(35), wave_mean_speed(25), drop_active_duration(14) |
| 5x10_RepeatedKFold | 59 | peak_prob_oe | M4b_Track_Over_Draft_InnerSel3 | -0.0635 | 0.0224 | 0.1370 | 0.0008 | pull_peak_speed(41), wave_p95_accel(35), wave_mean_speed(25), drop_active_duration(14) |

### Out-of-Sample Cross-Validation (`>=50` Snaps, Primary Outcome)
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5x10_RepeatedKFold | 55 | peak_prob_oe | M0_Anthro_Pos | -0.0471 | 0.0212 | -0.2739 | 0.0000 |  |
| 5x10_RepeatedKFold | 55 | peak_prob_oe | M1_Stopwatch_NGS | -0.0661 | 0.0214 | -0.2305 | 0.0000 |  |
| 5x10_RepeatedKFold | 55 | peak_prob_oe | M2_Add_Draft | -0.0816 | 0.0216 | -0.0114 | 0.7898 |  |
| 5x10_RepeatedKFold | 55 | peak_prob_oe | M3_Track_Over_Stopwatch_Trio | -0.0511 | 0.0213 | -0.3001 | 0.0000 |  |
| 5x10_RepeatedKFold | 55 | peak_prob_oe | M4_Track_Over_Draft_Trio | -0.0884 | 0.0216 | -0.1233 | 0.0038 |  |
| 5x10_RepeatedKFold | 55 | peak_prob_oe | M3b_Track_Over_Stopwatch_InnerSel3 | -0.1529 | 0.0223 | -0.1224 | 0.0040 | pull_peak_speed(40), wave_p95_accel(27), drop_active_duration(23), wave_peak_decel(17) |
| 5x10_RepeatedKFold | 55 | peak_prob_oe | M4b_Track_Over_Draft_InnerSel3 | -0.1266 | 0.0220 | 0.0653 | 0.1261 | pull_peak_speed(40), wave_p95_accel(27), drop_active_duration(23), wave_peak_decel(17) |

### Out-of-Sample Cross-Validation (`>=30` Snaps, Secondary Outcomes)
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5x10_RepeatedKFold | 59 | pressure_allowed_oe | M0_Anthro_Pos | -0.0625 | 0.0227 | -0.3151 | 0.0000 |  |
| 5x10_RepeatedKFold | 59 | pressure_allowed_oe | M1_Stopwatch_NGS | -0.0703 | 0.0228 | -0.2808 | 0.0000 |  |
| 5x10_RepeatedKFold | 59 | pressure_allowed_oe | M2_Add_Draft | -0.0704 | 0.0228 | 0.0488 | 0.2366 |  |
| 5x10_RepeatedKFold | 59 | pressure_allowed_oe | M3_Track_Over_Stopwatch_Trio | -0.0545 | 0.0226 | -0.3207 | 0.0000 |  |
| 5x10_RepeatedKFold | 59 | pressure_allowed_oe | M4_Track_Over_Draft_Trio | -0.1106 | 0.0232 | -0.0411 | 0.3184 |  |
| 5x10_RepeatedKFold | 59 | pressure_allowed_oe | M3b_Track_Over_Stopwatch_InnerSel3 | -0.1484 | 0.0236 | -0.0376 | 0.3619 | wave_mean_speed(46), pull_peak_speed(39), wave_p95_accel(23), pull_first_1s_dist(20) |
| 5x10_RepeatedKFold | 59 | pressure_allowed_oe | M4b_Track_Over_Draft_InnerSel3 | -0.0283 | 0.0223 | 0.2027 | 0.0000 | wave_mean_speed(46), pull_peak_speed(39), wave_p95_accel(23), pull_first_1s_dist(20) |
| 5x10_RepeatedKFold | 59 | peak_prob_oe_eb | M0_Anthro_Pos | -0.0918 | 0.0185 | -0.2736 | 0.0000 |  |
| 5x10_RepeatedKFold | 59 | peak_prob_oe_eb | M1_Stopwatch_NGS | -0.0972 | 0.0186 | -0.2247 | 0.0000 |  |
| 5x10_RepeatedKFold | 59 | peak_prob_oe_eb | M2_Add_Draft | -0.0901 | 0.0185 | -0.0348 | 0.3988 |  |
| 5x10_RepeatedKFold | 59 | peak_prob_oe_eb | M3_Track_Over_Stopwatch_Trio | -0.0961 | 0.0185 | -0.2731 | 0.0000 |  |
| 5x10_RepeatedKFold | 59 | peak_prob_oe_eb | M4_Track_Over_Draft_Trio | -0.1267 | 0.0188 | -0.1638 | 0.0001 |  |
| 5x10_RepeatedKFold | 59 | peak_prob_oe_eb | M3b_Track_Over_Stopwatch_InnerSel3 | -0.1628 | 0.0191 | -0.0860 | 0.0368 | pull_peak_speed(41), wave_p95_accel(32), drop_active_duration(21), wave_peak_decel(13) |
| 5x10_RepeatedKFold | 59 | peak_prob_oe_eb | M4b_Track_Over_Draft_InnerSel3 | -0.1190 | 0.0187 | 0.0745 | 0.0705 | pull_peak_speed(41), wave_p95_accel(32), drop_active_duration(21), wave_peak_decel(13) |
| 5x10_RepeatedKFold | 59 | pressure_allowed_oe_eb | M0_Anthro_Pos | -0.0638 | 0.0175 | -0.3383 | 0.0000 |  |
| 5x10_RepeatedKFold | 59 | pressure_allowed_oe_eb | M1_Stopwatch_NGS | -0.0735 | 0.0175 | -0.2985 | 0.0000 |  |
| 5x10_RepeatedKFold | 59 | pressure_allowed_oe_eb | M2_Add_Draft | -0.0842 | 0.0176 | 0.0342 | 0.4075 |  |
| 5x10_RepeatedKFold | 59 | pressure_allowed_oe_eb | M3_Track_Over_Stopwatch_Trio | -0.0584 | 0.0174 | -0.3488 | 0.0000 |  |
| 5x10_RepeatedKFold | 59 | pressure_allowed_oe_eb | M4_Track_Over_Draft_Trio | -0.1308 | 0.0180 | -0.0965 | 0.0190 |  |
| 5x10_RepeatedKFold | 59 | pressure_allowed_oe_eb | M3b_Track_Over_Stopwatch_InnerSel3 | -0.1779 | 0.0184 | -0.1489 | 0.0003 | wave_mean_speed(40), pull_peak_speed(36), wave_p95_accel(23), pull_first_1s_dist(22) |
| 5x10_RepeatedKFold | 59 | pressure_allowed_oe_eb | M4b_Track_Over_Draft_InnerSel3 | -0.0778 | 0.0176 | 0.1339 | 0.0011 | wave_mean_speed(40), pull_peak_speed(36), wave_p95_accel(23), pull_first_1s_dist(22) |

### 3-Cone Opt-Out Subgroup Signal (`>=30` Snaps, `three_cone` is null)
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| peak_prob_oe | drop_peak_speed | 37 | -0.268 | 0.109 | -0.363 | 0.027 | -0.373 | 0.023 |
| peak_prob_oe | drop_time_to_peak_speed | 37 | 0.111 | 0.512 | 0.351 | 0.033 | 0.343 | 0.038 |
| peak_prob_oe | wave_p95_accel | 38 | -0.431 | 0.007 | -0.311 | 0.057 | -0.335 | 0.040 |
| peak_prob_oe | ngs_athleticism_score | 38 | -0.331 | 0.042 | -0.241 | 0.145 | -0.299 | 0.068 |
| peak_prob_oe | mirror_p95_jerk | 38 | -0.205 | 0.218 | -0.148 | 0.374 | -0.245 | 0.139 |
| peak_prob_oe | drop_p95_accel | 37 | -0.090 | 0.597 | -0.101 | 0.551 | -0.234 | 0.164 |
| peak_prob_oe | mirror_active_duration | 38 | -0.220 | 0.184 | -0.256 | 0.120 | -0.227 | 0.170 |
| peak_prob_oe | forty | 24 | 0.208 | 0.329 | 0.229 | 0.283 | 0.216 | 0.311 |
| peak_prob_oe | drop_first_1s_dist | 37 | 0.297 | 0.074 | 0.260 | 0.120 | 0.214 | 0.204 |
| peak_prob_oe | wave_peak_decel | 38 | -0.282 | 0.086 | -0.192 | 0.248 | -0.200 | 0.228 |

### Sub-Position `OT`: Top Univariate Correlations
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| peak_prob_oe | ngs_athleticism_score | 31 | -0.405 | 0.024 | -0.343 | 0.059 | -0.450 | 0.011 |
| peak_prob_oe | wave_p95_accel | 31 | -0.446 | 0.012 | -0.344 | 0.058 | -0.385 | 0.033 |
| peak_prob_oe | log_draft_pick | 31 | 0.399 | 0.026 | 0.391 | 0.030 | 0.382 | 0.034 |
| peak_prob_oe | forty | 25 | 0.299 | 0.146 | 0.330 | 0.107 | 0.380 | 0.061 |
| peak_prob_oe | ngs_final_score | 31 | -0.338 | 0.063 | -0.396 | 0.027 | -0.379 | 0.035 |
| peak_prob_oe | drop_peak_speed | 31 | -0.222 | 0.230 | -0.320 | 0.079 | -0.357 | 0.048 |
| peak_prob_oe | drop_p95_accel | 31 | -0.261 | 0.156 | -0.256 | 0.164 | -0.338 | 0.063 |
| peak_prob_oe | drop_time_to_peak_speed | 31 | 0.055 | 0.767 | 0.318 | 0.081 | 0.331 | 0.069 |
| peak_prob_oe | wave_peak_decel | 31 | -0.355 | 0.050 | -0.306 | 0.094 | -0.326 | 0.074 |
| peak_prob_oe | ten_yd_split | 25 | 0.292 | 0.157 | 0.183 | 0.380 | 0.270 | 0.192 |
| peak_prob_oe | pull_peak_speed | 30 | -0.189 | 0.316 | -0.264 | 0.159 | -0.256 | 0.173 |
| peak_prob_oe | pull_first_1s_dist | 30 | -0.263 | 0.160 | -0.214 | 0.256 | -0.229 | 0.224 |

### Sub-Position `IOL`: Top Univariate Correlations
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| peak_prob_oe | wave_mean_speed | 43 | -0.255 | 0.098 | -0.282 | 0.067 | -0.302 | 0.049 |
| peak_prob_oe | wave_p95_accel | 43 | -0.252 | 0.102 | -0.263 | 0.088 | -0.265 | 0.086 |
| peak_prob_oe | log_draft_pick | 43 | 0.315 | 0.040 | 0.306 | 0.046 | 0.235 | 0.130 |
| peak_prob_oe | mirror_speed_std_to_mean | 43 | -0.196 | 0.208 | -0.202 | 0.194 | -0.231 | 0.135 |
| peak_prob_oe | drop_peak_decel | 42 | 0.173 | 0.273 | 0.154 | 0.331 | 0.211 | 0.179 |
| peak_prob_oe | pull_peak_speed | 43 | -0.124 | 0.429 | -0.175 | 0.262 | -0.208 | 0.181 |
| peak_prob_oe | broad_jump | 38 | 0.335 | 0.040 | 0.294 | 0.073 | 0.200 | 0.228 |
| peak_prob_oe | mirror_active_duration | 43 | 0.202 | 0.194 | 0.153 | 0.326 | 0.196 | 0.207 |
| peak_prob_oe | ngs_final_score | 43 | -0.250 | 0.106 | -0.224 | 0.149 | -0.189 | 0.226 |
| peak_prob_oe | mirror_mean_speed | 43 | 0.197 | 0.206 | 0.121 | 0.441 | 0.165 | 0.289 |
| peak_prob_oe | mirror_p95_accel | 43 | 0.124 | 0.427 | 0.137 | 0.380 | 0.147 | 0.348 |
| peak_prob_oe | pull_p95_ac | 43 | 0.189 | 0.224 | 0.201 | 0.195 | 0.143 | 0.359 |

### Sub-Position `OT`: LOOCV Benchmark
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LOOCV | 25 | peak_prob_oe | M0_Anthro_Pos | -0.0895 | 0.0257 | -0.9955 | 0.0000 |  |
| LOOCV | 25 | peak_prob_oe | M1_Stopwatch_NGS | -0.2078 | 0.0270 | -0.6238 | 0.0009 |  |
| LOOCV | 25 | peak_prob_oe | M2_Add_Draft | -0.2038 | 0.0270 | -0.4383 | 0.0284 |  |
| LOOCV | 25 | peak_prob_oe | M3_Track_Over_Stopwatch_Trio | -0.1629 | 0.0265 | -0.6339 | 0.0007 |  |
| LOOCV | 25 | peak_prob_oe | M4_Track_Over_Draft_Trio | -0.1841 | 0.0268 | -0.5533 | 0.0041 |  |
| LOOCV | 25 | peak_prob_oe | M3b_Track_Over_Stopwatch_InnerSel3 | -0.0713 | 0.0255 | 0.2067 | 0.3215 | wave_p95_accel(25), pull_peak_speed(24), wave_peak_decel(24), mirror_mean_speed(1) |
| LOOCV | 25 | peak_prob_oe | M4b_Track_Over_Draft_InnerSel3 | 0.0031 | 0.0246 | 0.2437 | 0.2404 | wave_p95_accel(25), pull_peak_speed(24), wave_peak_decel(24), mirror_mean_speed(1) |

### Sub-Position `IOL`: LOOCV Benchmark
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LOOCV | 34 | peak_prob_oe | M0_Anthro_Pos | -0.0832 | 0.0198 | -0.0625 | 0.7257 |  |
| LOOCV | 34 | peak_prob_oe | M1_Stopwatch_NGS | -0.1552 | 0.0204 | -0.3059 | 0.0785 |  |
| LOOCV | 34 | peak_prob_oe | M2_Add_Draft | -0.0673 | 0.0196 | 0.0386 | 0.8283 |  |
| LOOCV | 34 | peak_prob_oe | M3_Track_Over_Stopwatch_Trio | -0.0663 | 0.0196 | -0.8840 | 0.0000 |  |
| LOOCV | 34 | peak_prob_oe | M4_Track_Over_Draft_Trio | -0.1574 | 0.0204 | -0.2458 | 0.1612 |  |
| LOOCV | 34 | peak_prob_oe | M3b_Track_Over_Stopwatch_InnerSel3 | -0.3616 | 0.0222 | -0.2156 | 0.2207 | wave_mean_speed(32), pull_peak_speed(27), mirror_speed_std_to_mean(20), mirror_p95_accel(15) |
| LOOCV | 34 | peak_prob_oe | M4b_Track_Over_Draft_InnerSel3 | -0.2233 | 0.0210 | -0.0838 | 0.6376 | wave_mean_speed(32), pull_peak_speed(27), mirror_speed_std_to_mean(20), mirror_p95_accel(15) |
