# Phase 2B Multi-Angle Feasibility Probe: WR vs. DB

## 1. BALL Tracking Coverage by Draft Year
| draft_year | n_ball_frames | n_ball_events | n_ball_players |
| --- | --- | --- | --- |
| 2025 | 32095 | 551 | 54 |

## 2. Combine Drill Geometry Diagnostics (WR & DB, Normalized Names)
| drill_type | drill_name | n_players | n_events | median_x_range | median_y_range | median_total_distance | median_peak_speed | median_duration_sec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SKILL_DRILLS_DB | BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL | 122 | 124 | 15.17 | 21.92 | 20.95 | 8.09 | 6.60 |
| SKILL_DRILLS_DB | BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION | 122 | 241 | 38.86 | 26.15 | 32.62 | 9.13 | 9.70 |
| SKILL_DRILLS_DB | BOX_DRILL | 122 | 125 | 9.20 | 9.92 | 9.50 | 7.44 | 7.40 |
| SKILL_DRILLS_DB | W_DRILL | 121 | 124 | 18.69 | 13.65 | 14.23 | 8.09 | 8.00 |
| SKILL_DRILLS_DB | GAUNTLET_DRILL | 119 | 123 | 10.73 | 53.17 | 43.48 | 8.61 | 10.10 |
| SKILL_DRILLS_DB | LINE_DRILL | 118 | 217 | 40.73 | 0.72 | 25.99 | 7.94 | 6.90 |
| SKILL_DRILLS_DB | TERYL_AUSTIN_DRILL_2 | 111 | 113 | 20.97 | 19.67 | 24.18 | 8.42 | 8.30 |
| SKILL_DRILLS_DB | TERYL_AUSTIN_DRILL_1 | 101 | 103 | 22.03 | 11.72 | 18.06 | 8.06 | 7.50 |
| SKILL_DRILLS_WR | DAGGER_ROUTE_LEFT | 107 | 115 | 30.77 | 18.23 | 25.58 | 8.27 | 6.30 |
| SKILL_DRILLS_WR | GAUNTLET_DRILL | 107 | 200 | 10.57 | 53.37 | 45.16 | 8.77 | 9.00 |
| SKILL_DRILLS_WR | SLANT_ROUTE_LEFT | 107 | 110 | 20.63 | 8.95 | 13.05 | 8.27 | 4.20 |
| SKILL_DRILLS_WR | SPEED_OUT_ROUTE_LEFT | 107 | 124 | 14.72 | 11.77 | 12.05 | 6.95 | 4.25 |
| SKILL_DRILLS_WR | CURL_ROUTE_RIGHT | 103 | 110 | 15.85 | 6.42 | 10.90 | 7.06 | 5.50 |
| SKILL_DRILLS_WR | SLOT_STRIKE_ROUTE_LEFT | 101 | 102 | 15.86 | 14.30 | 14.41 | 8.25 | 6.05 |
| SKILL_DRILLS_WR | OVER_SHOULDER_ADJUST | 100 | 101 | 35.83 | 2.71 | 23.03 | 7.55 | 6.40 |
| SKILL_DRILLS_WR | COMEBACK_ROUTE_RIGHT | 98 | 110 | 18.57 | 8.02 | 15.30 | 8.11 | 5.30 |
| SKILL_DRILLS_WR | GO_ROUTE_RIGHT | 98 | 105 | 55.83 | 5.53 | 48.61 | 10.14 | 7.10 |
| SKILL_DRILLS_WR | RED_ZONE_FADE_RIGHT | 98 | 112 | 15.65 | 8.72 | 7.45 | 6.36 | 4.30 |
| SKILL_DRILLS_WR | SLOT_SAIL_ROUTE_RIGHT | 98 | 106 | 30.73 | 21.33 | 27.21 | 8.44 | 6.80 |
| SKILL_DRILLS_WR | POST_CORNER_ROUTE_RIGHT | 96 | 111 | 45.87 | 15.17 | 35.80 | 9.54 | 7.00 |
| SKILL_DRILLS_WR | POST_CORNER_ROUTE_LEFT | 70 | 80 | 22.52 | 14.43 | 20.09 | 8.02 | 5.20 |
| SKILL_DRILLS_WR | CIRCUS_ROUTE_LEFT | 37 | 43 | 24.40 | 16.26 | 21.75 | 8.24 | 5.50 |

## 3. Regular-Season Outcome & Game-Tracking Coverage
- **WR**: 35,427 route plays | 31,035 separation plays (23,000 break routes, 8,545 man coverage)
- **WR in `game_tracking`**: Matched: 35,343 | Missing `ball_snap`: 11 | Extracted: 35,312
- **DB**: 39,581 coverage snaps | Sub-positions: `[{'nfl_position': 'CB', 'db_subpos': 'CB', 'n_players': 49}, {'nfl_position': 'FS', 'db_subpos': 'S', 'n_players': 17}, {'nfl_position': 'ILB', 'db_subpos': 'S', 'n_players': 1}, {'nfl_position': 'MLB', 'db_subpos': 'S', 'n_players': 1}, {'nfl_position': 'SS', 'db_subpos': 'S', 'n_players': 24}]`
- **DB in `game_tracking`**: Matched: 39,581 | Missing `ball_snap`: 18 | Extracted: 39,483

## 4. Angle 3: WR Route Running & Break Mechanics
- Players `>=30` sep plays: **73** | `>=50` sep plays: **69** | 3-Cone opt-outs (`>=30`): **49**

### WR Top Univariate Correlations vs. `sep_oe_all` (Controlling for Weight & Height)
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sep_oe_all | wr_cut_peak_bend_power | 73 | -0.159 | 0.179 | -0.221 | 0.061 | -0.409 | 0.000 |
| sep_oe_all | wr_brk_peak_bend_power | 73 | -0.226 | 0.055 | -0.258 | 0.028 | -0.370 | 0.001 |
| sep_oe_all | wr_brk_speed_ret | 73 | -0.269 | 0.021 | -0.272 | 0.020 | -0.294 | 0.012 |
| sep_oe_all | wr_cut_peak_ac | 73 | -0.109 | 0.357 | -0.171 | 0.148 | -0.289 | 0.013 |
| sep_oe_all | wr_brk_peak_ac | 73 | -0.115 | 0.331 | -0.175 | 0.139 | -0.272 | 0.020 |
| sep_oe_all | three_cone | 24 | -0.307 | 0.144 | -0.286 | 0.175 | -0.224 | 0.293 |
| sep_oe_all | arm_length | 73 | -0.177 | 0.135 | -0.248 | 0.034 | 0.184 | 0.119 |
| sep_oe_all | gaunt_path_drift | 73 | 0.160 | 0.176 | 0.130 | 0.273 | 0.183 | 0.120 |
| sep_oe_all | vertical | 65 | 0.114 | 0.367 | 0.144 | 0.253 | 0.165 | 0.189 |
| sep_oe_all | broad_jump | 66 | 0.088 | 0.481 | 0.104 | 0.407 | 0.156 | 0.211 |
| sep_oe_all | wr_brk_peak_decel | 73 | 0.179 | 0.130 | 0.202 | 0.087 | 0.148 | 0.211 |
| sep_oe_all | ten_yd_split | 67 | -0.129 | 0.297 | -0.210 | 0.088 | -0.146 | 0.240 |
| sep_oe_all | wr_cut_speed_ret | 73 | -0.050 | 0.672 | -0.033 | 0.780 | -0.128 | 0.282 |
| sep_oe_all | short_shuttle | 29 | 0.240 | 0.210 | 0.247 | 0.196 | 0.127 | 0.513 |
| sep_oe_all | wr_stop_peak_decel | 69 | 0.011 | 0.930 | -0.049 | 0.690 | -0.121 | 0.321 |
| sep_oe_all | wr_vert_first_1s_dist | 73 | -0.085 | 0.474 | -0.099 | 0.406 | -0.121 | 0.307 |
| sep_oe_all | gaunt_mean_speed | 73 | 0.163 | 0.167 | 0.102 | 0.388 | 0.096 | 0.417 |
| sep_oe_all | ngs_athleticism_score | 73 | -0.107 | 0.368 | -0.064 | 0.593 | 0.084 | 0.478 |

### WR Top Univariate Correlations vs. `sep_oe_breaks`
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sep_oe_breaks | wr_cut_peak_bend_power | 73 | -0.157 | 0.185 | -0.218 | 0.064 | -0.347 | 0.003 |
| sep_oe_breaks | wr_brk_peak_bend_power | 73 | -0.159 | 0.179 | -0.228 | 0.052 | -0.303 | 0.009 |
| sep_oe_breaks | three_cone | 24 | -0.347 | 0.097 | -0.352 | 0.091 | -0.277 | 0.189 |
| sep_oe_breaks | wr_brk_peak_ac | 73 | -0.114 | 0.338 | -0.195 | 0.098 | -0.260 | 0.026 |
| sep_oe_breaks | vertical | 65 | 0.240 | 0.054 | 0.225 | 0.072 | 0.260 | 0.037 |
| sep_oe_breaks | broad_jump | 66 | 0.135 | 0.279 | 0.176 | 0.158 | 0.211 | 0.090 |
| sep_oe_breaks | wr_cut_peak_ac | 73 | -0.072 | 0.544 | -0.140 | 0.238 | -0.207 | 0.080 |
| sep_oe_breaks | short_shuttle | 29 | 0.232 | 0.227 | 0.283 | 0.137 | 0.198 | 0.304 |
| sep_oe_breaks | arm_length | 73 | -0.055 | 0.641 | -0.161 | 0.174 | 0.197 | 0.096 |
| sep_oe_breaks | wr_brk_speed_ret | 73 | -0.123 | 0.300 | -0.163 | 0.168 | -0.167 | 0.159 |
| sep_oe_breaks | ten_yd_split | 67 | -0.120 | 0.333 | -0.207 | 0.093 | -0.155 | 0.212 |
| sep_oe_breaks | gaunt_path_drift | 73 | 0.184 | 0.119 | 0.092 | 0.439 | 0.128 | 0.279 |
| sep_oe_breaks | gaunt_peak_speed | 73 | 0.142 | 0.231 | 0.133 | 0.261 | 0.128 | 0.282 |
| sep_oe_breaks | wr_brk_peak_decel | 73 | 0.098 | 0.412 | 0.151 | 0.203 | 0.104 | 0.381 |
| sep_oe_breaks | wr_cut_speed_ret | 73 | -0.035 | 0.772 | -0.013 | 0.912 | -0.086 | 0.467 |

### WR Top Univariate Correlations vs. `sep_oe_man`
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sep_oe_man | wr_cut_peak_bend_power | 73 | -0.177 | 0.135 | -0.261 | 0.025 | -0.325 | 0.005 |
| sep_oe_man | wr_brk_peak_bend_power | 73 | -0.257 | 0.028 | -0.291 | 0.012 | -0.319 | 0.006 |
| sep_oe_man | wr_brk_stem_speed | 73 | -0.202 | 0.087 | -0.208 | 0.077 | -0.246 | 0.036 |
| sep_oe_man | wr_brk_peak_ac | 73 | -0.171 | 0.149 | -0.206 | 0.080 | -0.236 | 0.044 |
| sep_oe_man | wr_cut_peak_ac | 73 | -0.098 | 0.411 | -0.191 | 0.105 | -0.233 | 0.047 |
| sep_oe_man | wr_brk_speed_ret | 73 | -0.195 | 0.098 | -0.231 | 0.050 | -0.228 | 0.053 |
| sep_oe_man | short_shuttle | 29 | 0.303 | 0.110 | 0.204 | 0.289 | 0.171 | 0.376 |
| sep_oe_man | wr_brk_peak_decel | 73 | 0.194 | 0.099 | 0.183 | 0.121 | 0.162 | 0.171 |
| sep_oe_man | wr_vert_peak_speed | 73 | 0.287 | 0.014 | 0.193 | 0.103 | 0.159 | 0.180 |
| sep_oe_man | arm_length | 73 | -0.119 | 0.315 | -0.019 | 0.872 | 0.151 | 0.202 |
| sep_oe_man | log_draft_pick | 73 | 0.191 | 0.105 | 0.150 | 0.204 | 0.125 | 0.291 |
| sep_oe_man | ngs_final_score | 73 | -0.114 | 0.337 | -0.133 | 0.262 | -0.112 | 0.344 |
| sep_oe_man | wr_brk_peak_omega | 73 | 0.168 | 0.155 | 0.130 | 0.273 | 0.112 | 0.347 |
| sep_oe_man | wr_vert_first_1s_dist | 73 | -0.070 | 0.557 | -0.104 | 0.383 | -0.105 | 0.376 |
| sep_oe_man | wr_brk_first_1s_dist | 73 | -0.021 | 0.860 | -0.112 | 0.346 | -0.104 | 0.380 |

### WR Top Univariate Correlations vs. `tprr_oe`
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tprr_oe | three_cone | 24 | -0.349 | 0.094 | -0.383 | 0.065 | -0.410 | 0.047 |
| tprr_oe | log_draft_pick | 73 | -0.428 | 0.000 | -0.421 | 0.000 | -0.409 | 0.000 |
| tprr_oe | ngs_final_score | 73 | 0.368 | 0.001 | 0.300 | 0.010 | 0.296 | 0.011 |
| tprr_oe | wr_brk_peak_bend_power | 73 | 0.234 | 0.046 | 0.241 | 0.040 | 0.253 | 0.030 |
| tprr_oe | wr_brk_reaccel | 73 | -0.209 | 0.076 | -0.217 | 0.066 | -0.228 | 0.053 |
| tprr_oe | wr_brk_peak_ac | 73 | 0.132 | 0.266 | 0.218 | 0.064 | 0.222 | 0.059 |
| tprr_oe | vertical | 65 | 0.231 | 0.064 | 0.193 | 0.123 | 0.183 | 0.145 |
| tprr_oe | gaunt_speed_cv | 73 | 0.021 | 0.858 | 0.155 | 0.189 | 0.170 | 0.151 |
| tprr_oe | gaunt_path_drift | 73 | -0.153 | 0.196 | -0.135 | 0.254 | -0.145 | 0.220 |
| tprr_oe | broad_jump | 66 | 0.076 | 0.543 | 0.129 | 0.303 | 0.134 | 0.284 |
| tprr_oe | forty | 67 | -0.055 | 0.661 | -0.083 | 0.504 | -0.133 | 0.282 |
| tprr_oe | wr_brk_stem_speed | 73 | 0.208 | 0.077 | 0.117 | 0.324 | 0.127 | 0.286 |
| tprr_oe | short_shuttle | 29 | -0.008 | 0.968 | -0.101 | 0.601 | -0.124 | 0.523 |
| tprr_oe | gaunt_peak_speed | 73 | 0.052 | 0.660 | 0.108 | 0.365 | 0.123 | 0.302 |
| tprr_oe | wr_brk_peak_jerk | 73 | 0.121 | 0.307 | 0.108 | 0.362 | 0.120 | 0.313 |

### WR Top Univariate Correlations vs. `yac_oe_mean`
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| yac_oe_mean | wr_vert_peak_speed | 73 | -0.310 | 0.008 | -0.279 | 0.017 | -0.233 | 0.047 |
| yac_oe_mean | ten_yd_split | 67 | 0.260 | 0.034 | 0.245 | 0.045 | 0.225 | 0.067 |
| yac_oe_mean | three_cone | 24 | 0.270 | 0.203 | 0.189 | 0.377 | 0.187 | 0.380 |
| yac_oe_mean | log_draft_pick | 73 | -0.261 | 0.026 | -0.218 | 0.063 | -0.186 | 0.115 |
| yac_oe_mean | wr_cut_speed_ret | 73 | 0.255 | 0.030 | 0.134 | 0.258 | 0.173 | 0.143 |
| yac_oe_mean | wr_brk_peak_bend_power | 73 | 0.202 | 0.086 | 0.140 | 0.238 | 0.169 | 0.152 |
| yac_oe_mean | short_shuttle | 29 | -0.111 | 0.567 | -0.009 | 0.964 | 0.154 | 0.425 |
| yac_oe_mean | wr_brk_peak_ac | 73 | 0.073 | 0.541 | 0.118 | 0.320 | 0.145 | 0.220 |
| yac_oe_mean | ngs_athleticism_score | 73 | -0.082 | 0.488 | -0.073 | 0.539 | -0.140 | 0.238 |
| yac_oe_mean | broad_jump | 66 | -0.067 | 0.594 | -0.121 | 0.332 | -0.137 | 0.272 |
| yac_oe_mean | ngs_final_score | 73 | 0.198 | 0.093 | 0.153 | 0.196 | 0.129 | 0.278 |
| yac_oe_mean | wr_cut_peak_bend_power | 73 | 0.113 | 0.340 | 0.071 | 0.552 | 0.125 | 0.292 |

### WR Combine -> Game 10 Hz Translation (Top 15 by |partial_r|)
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| game_wr_peak_speed_brk | forty | 67 | -0.448 | 0.000 | -0.464 | 0.000 | -0.404 | 0.001 |
| game_wr_o_dir_cos_brk | three_cone | 24 | 0.260 | 0.221 | 0.176 | 0.412 | 0.349 | 0.095 |
| game_wr_p95_ac | wr_cut_peak_ac | 73 | 0.354 | 0.002 | 0.323 | 0.005 | 0.339 | 0.003 |
| game_wr_peak_speed | forty | 67 | -0.405 | 0.001 | -0.403 | 0.001 | -0.335 | 0.006 |
| game_wr_p95_ac_brk | wr_cut_peak_bend_power | 73 | 0.244 | 0.038 | 0.350 | 0.002 | 0.335 | 0.004 |
| game_wr_p95_ac_brk | wr_cut_peak_ac | 73 | 0.290 | 0.013 | 0.314 | 0.007 | 0.314 | 0.007 |
| game_wr_o_dir_cos | three_cone | 24 | 0.330 | 0.115 | 0.207 | 0.333 | 0.306 | 0.145 |
| game_wr_p95_ac | wr_cut_peak_bend_power | 73 | 0.224 | 0.057 | 0.303 | 0.009 | 0.299 | 0.010 |
| game_wr_peak_speed_brk | wr_brk_peak_ac | 73 | -0.200 | 0.091 | -0.242 | 0.039 | -0.292 | 0.012 |
| game_wr_p95_ac_brk | wr_brk_peak_bend_power | 73 | 0.264 | 0.024 | 0.302 | 0.010 | 0.289 | 0.013 |
| game_wr_p95_ac | wr_brk_peak_ac | 73 | 0.292 | 0.012 | 0.284 | 0.015 | 0.287 | 0.014 |
| game_wr_p95_ac | wr_brk_peak_bend_power | 73 | 0.267 | 0.022 | 0.292 | 0.012 | 0.284 | 0.015 |
| game_wr_peak_speed_brk | wr_brk_speed_ret | 73 | -0.230 | 0.051 | -0.236 | 0.044 | -0.275 | 0.019 |
| game_wr_p95_ac_brk | wr_brk_peak_ac | 73 | 0.250 | 0.033 | 0.272 | 0.020 | 0.264 | 0.024 |
| game_wr_peak_speed | wr_brk_peak_ac | 73 | -0.168 | 0.154 | -0.226 | 0.054 | -0.260 | 0.026 |

### WR Game 10 Hz -> NFL Outcomes (Top 15 by |partial_r|)
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sep_oe_breaks | game_wr_first_1s_dist_brk | 73 | 0.191 | 0.105 | 0.440 | 0.000 | 0.314 | 0.007 |
| tprr_oe_eb | game_wr_p95_ac | 73 | 0.260 | 0.027 | 0.277 | 0.018 | 0.311 | 0.007 |
| tprr_oe | game_wr_p95_ac | 73 | 0.264 | 0.024 | 0.254 | 0.030 | 0.295 | 0.011 |
| yac_oe_mean | game_wr_p95_ac_brk | 73 | 0.246 | 0.036 | 0.232 | 0.048 | 0.288 | 0.013 |
| sep_oe_breaks | game_wr_first_1s_dist | 73 | 0.171 | 0.148 | 0.423 | 0.000 | 0.274 | 0.019 |
| sep_oe_breaks_eb | game_wr_first_1s_dist_brk | 73 | 0.220 | 0.062 | 0.425 | 0.000 | 0.272 | 0.020 |
| sep_oe_man | game_wr_peak_speed_brk | 73 | 0.220 | 0.062 | 0.283 | 0.015 | 0.262 | 0.025 |
| sep_oe_breaks | game_wr_o_dir_cos | 73 | -0.240 | 0.041 | -0.257 | 0.028 | -0.261 | 0.026 |
| tprr_oe | game_wr_p95_bend_power | 73 | 0.237 | 0.044 | 0.140 | 0.239 | 0.249 | 0.034 |
| yac_oe_mean | game_wr_p95_bend_power_brk | 73 | 0.075 | 0.530 | 0.122 | 0.304 | 0.242 | 0.039 |
| yac_oe_mean | game_wr_p95_ac | 73 | 0.168 | 0.155 | 0.190 | 0.108 | 0.242 | 0.039 |
| sep_oe_breaks_eb | game_wr_first_1s_dist | 73 | 0.204 | 0.084 | 0.419 | 0.000 | 0.239 | 0.042 |
| tprr_oe_eb | game_wr_p95_ac_brk | 73 | 0.208 | 0.078 | 0.209 | 0.076 | 0.238 | 0.042 |
| sep_oe_all | game_wr_p95_ac_brk | 73 | -0.024 | 0.840 | -0.100 | 0.400 | -0.237 | 0.044 |
| tprr_oe | game_wr_p95_bend_power_brk | 73 | 0.222 | 0.059 | 0.140 | 0.238 | 0.236 | 0.045 |

### WR Out-of-Sample CV (`>=30` Sep Plays, `sep_oe_all`)
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5x10_RepeatedKFold | 67 | sep_oe_all | M0_Anthro | 0.1402 | 0.1912 | 0.3831 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_all | M1_Stopwatch_NGS | 0.0907 | 0.1966 | 0.3188 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_all | M2_Add_Draft | 0.0903 | 0.1966 | 0.3128 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_all | M3_Track_Only_Trio | -0.0601 | 0.2123 | -0.0081 | 0.8343 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_all | M4_Track_Over_Stopwatch_Trio | 0.1108 | 0.1944 | 0.3424 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_all | M5_Track_Over_Draft_Trio | 0.1068 | 0.1948 | 0.3337 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_all | M4b_Track_Over_Stopwatch_InnerSel3 | 0.1221 | 0.1932 | 0.3673 | 0.0000 | wr_cut_peak_bend_power(47), wr_brk_peak_bend_power(45), wr_brk_speed_ret(34), wr_cut_peak_ac(10) |
| 5x10_RepeatedKFold | 67 | sep_oe_all | M5b_Track_Over_Draft_InnerSel3 | 0.1192 | 0.1935 | 0.3619 | 0.0000 | wr_cut_peak_bend_power(47), wr_brk_peak_bend_power(45), wr_brk_speed_ret(34), wr_cut_peak_ac(10) |

### WR Out-of-Sample CV (`>=50` Sep Plays, `sep_oe_all`)
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5x10_RepeatedKFold | 64 | sep_oe_all | M0_Anthro | 0.1099 | 0.1919 | 0.3566 | 0.0000 |  |
| 5x10_RepeatedKFold | 64 | sep_oe_all | M1_Stopwatch_NGS | 0.0861 | 0.1945 | 0.3260 | 0.0000 |  |
| 5x10_RepeatedKFold | 64 | sep_oe_all | M2_Add_Draft | 0.0775 | 0.1954 | 0.3138 | 0.0000 |  |
| 5x10_RepeatedKFold | 64 | sep_oe_all | M3_Track_Only_Trio | -0.0798 | 0.2114 | -0.0110 | 0.7815 |  |
| 5x10_RepeatedKFold | 64 | sep_oe_all | M4_Track_Over_Stopwatch_Trio | 0.1034 | 0.1926 | 0.3420 | 0.0000 |  |
| 5x10_RepeatedKFold | 64 | sep_oe_all | M5_Track_Over_Draft_Trio | 0.0973 | 0.1933 | 0.3322 | 0.0000 |  |
| 5x10_RepeatedKFold | 64 | sep_oe_all | M4b_Track_Over_Stopwatch_InnerSel3 | 0.1403 | 0.1886 | 0.3870 | 0.0000 | wr_cut_peak_bend_power(48), wr_brk_peak_bend_power(45), wr_brk_speed_ret(32), wr_cut_peak_ac(13) |
| 5x10_RepeatedKFold | 64 | sep_oe_all | M5b_Track_Over_Draft_InnerSel3 | 0.1391 | 0.1888 | 0.3837 | 0.0000 | wr_cut_peak_bend_power(48), wr_brk_peak_bend_power(45), wr_brk_speed_ret(32), wr_cut_peak_ac(13) |

### WR Out-of-Sample CV (`>=30` Sep Plays, Secondary Outcomes)
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5x10_RepeatedKFold | 67 | sep_oe_breaks | M0_Anthro | 0.0935 | 0.2303 | 0.3204 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_breaks | M1_Stopwatch_NGS | 0.0437 | 0.2365 | 0.2438 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_breaks | M2_Add_Draft | 0.0354 | 0.2376 | 0.2279 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_breaks | M3_Track_Only_Trio | -0.0715 | 0.2504 | -0.0698 | 0.0709 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_breaks | M4_Track_Over_Stopwatch_Trio | 0.0549 | 0.2351 | 0.2591 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_breaks | M5_Track_Over_Draft_Trio | 0.0499 | 0.2358 | 0.2521 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_breaks | M4b_Track_Over_Stopwatch_InnerSel3 | 0.0488 | 0.2359 | 0.2754 | 0.0000 | wr_brk_peak_bend_power(48), wr_cut_peak_bend_power(47), wr_brk_peak_ac(27), wr_brk_speed_ret(10) |
| 5x10_RepeatedKFold | 67 | sep_oe_breaks | M5b_Track_Over_Draft_InnerSel3 | 0.0453 | 0.2363 | 0.2722 | 0.0000 | wr_brk_peak_bend_power(48), wr_cut_peak_bend_power(47), wr_brk_peak_ac(27), wr_brk_speed_ret(10) |
| 5x10_RepeatedKFold | 67 | sep_oe_man | M0_Anthro | -0.0989 | 0.2566 | -0.2375 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_man | M1_Stopwatch_NGS | -0.1241 | 0.2595 | -0.2770 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_man | M2_Add_Draft | -0.1208 | 0.2591 | -0.2812 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_man | M3_Track_Only_Trio | -0.0411 | 0.2497 | 0.0231 | 0.5509 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_man | M4_Track_Over_Stopwatch_Trio | -0.0924 | 0.2558 | -0.2049 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_man | M5_Track_Over_Draft_Trio | -0.0865 | 0.2551 | -0.2329 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_man | M4b_Track_Over_Stopwatch_InnerSel3 | -0.1299 | 0.2601 | -0.1705 | 0.0000 | wr_cut_peak_bend_power(42), wr_brk_peak_bend_power(38), wr_brk_stem_speed(25), wr_brk_peak_decel(16) |
| 5x10_RepeatedKFold | 67 | sep_oe_man | M5b_Track_Over_Draft_InnerSel3 | -0.1251 | 0.2596 | -0.1804 | 0.0000 | wr_cut_peak_bend_power(42), wr_brk_peak_bend_power(38), wr_brk_stem_speed(25), wr_brk_peak_decel(16) |
| 5x10_RepeatedKFold | 67 | tprr_oe | M0_Anthro | -0.0497 | 0.0415 | -0.1703 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | tprr_oe | M1_Stopwatch_NGS | -0.0364 | 0.0412 | -0.2355 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | tprr_oe | M2_Add_Draft | 0.0913 | 0.0386 | 0.3252 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | tprr_oe | M3_Track_Only_Trio | -0.0623 | 0.0417 | -0.0643 | 0.0961 |  |
| 5x10_RepeatedKFold | 67 | tprr_oe | M4_Track_Over_Stopwatch_Trio | -0.0664 | 0.0418 | -0.1585 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | tprr_oe | M5_Track_Over_Draft_Trio | 0.0722 | 0.0390 | 0.3067 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | tprr_oe | M4b_Track_Over_Stopwatch_InnerSel3 | -0.1656 | 0.0437 | -0.1268 | 0.0010 | wr_stop_peak_decel(23), gaunt_speed_cv(22), wr_brk_peak_omega(20), wr_brk_speed_ret(17) |
| 5x10_RepeatedKFold | 67 | tprr_oe | M5b_Track_Over_Draft_InnerSel3 | -0.0684 | 0.0419 | 0.1896 | 0.0000 | wr_stop_peak_decel(23), gaunt_speed_cv(22), wr_brk_peak_omega(20), wr_brk_speed_ret(17) |
| 5x10_RepeatedKFold | 67 | yac_oe_mean | M0_Anthro | -0.0367 | 1.2619 | -0.1619 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | yac_oe_mean | M1_Stopwatch_NGS | -0.0408 | 1.2644 | -0.0949 | 0.0140 |  |
| 5x10_RepeatedKFold | 67 | yac_oe_mean | M2_Add_Draft | -0.0170 | 1.2498 | 0.0606 | 0.1173 |  |
| 5x10_RepeatedKFold | 67 | yac_oe_mean | M3_Track_Only_Trio | -0.0226 | 1.2533 | -0.1876 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | yac_oe_mean | M4_Track_Over_Stopwatch_Trio | -0.0397 | 1.2637 | -0.1944 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | yac_oe_mean | M5_Track_Over_Draft_Trio | -0.0414 | 1.2648 | -0.1021 | 0.0082 |  |
| 5x10_RepeatedKFold | 67 | yac_oe_mean | M4b_Track_Over_Stopwatch_InnerSel3 | -0.0917 | 1.2950 | -0.0769 | 0.0465 | wr_vert_peak_speed(41), wr_cut_speed_ret(35), wr_brk_peak_bend_power(17), wr_brk_peak_omega(15) |
| 5x10_RepeatedKFold | 67 | yac_oe_mean | M5b_Track_Over_Draft_InnerSel3 | -0.0694 | 1.2816 | 0.0101 | 0.7942 | wr_vert_peak_speed(41), wr_cut_speed_ret(35), wr_brk_peak_bend_power(17), wr_brk_peak_omega(15) |
| 5x10_RepeatedKFold | 67 | sep_oe_all_eb | M0_Anthro | 0.1795 | 0.1445 | 0.4296 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_all_eb | M1_Stopwatch_NGS | 0.1357 | 0.1483 | 0.3799 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_all_eb | M2_Add_Draft | 0.1397 | 0.1479 | 0.3806 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_all_eb | M3_Track_Only_Trio | -0.0434 | 0.1629 | 0.0509 | 0.1880 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_all_eb | M4_Track_Over_Stopwatch_Trio | 0.1686 | 0.1454 | 0.4144 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_all_eb | M5_Track_Over_Draft_Trio | 0.1654 | 0.1457 | 0.4093 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | sep_oe_all_eb | M4b_Track_Over_Stopwatch_InnerSel3 | 0.1669 | 0.1456 | 0.4169 | 0.0000 | wr_brk_peak_bend_power(49), wr_cut_peak_bend_power(46), wr_brk_speed_ret(26), wr_brk_peak_decel(11) |
| 5x10_RepeatedKFold | 67 | sep_oe_all_eb | M5b_Track_Over_Draft_InnerSel3 | 0.1655 | 0.1457 | 0.4139 | 0.0000 | wr_brk_peak_bend_power(49), wr_cut_peak_bend_power(46), wr_brk_speed_ret(26), wr_brk_peak_decel(11) |
| 5x10_RepeatedKFold | 67 | tprr_oe_eb | M0_Anthro | -0.0498 | 0.0326 | -0.1766 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | tprr_oe_eb | M1_Stopwatch_NGS | -0.0366 | 0.0324 | -0.2468 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | tprr_oe_eb | M2_Add_Draft | 0.1122 | 0.0300 | 0.3547 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | tprr_oe_eb | M3_Track_Only_Trio | -0.0492 | 0.0326 | -0.0072 | 0.8533 |  |
| 5x10_RepeatedKFold | 67 | tprr_oe_eb | M4_Track_Over_Stopwatch_Trio | -0.0824 | 0.0332 | -0.1258 | 0.0011 |  |
| 5x10_RepeatedKFold | 67 | tprr_oe_eb | M5_Track_Over_Draft_Trio | 0.1101 | 0.0301 | 0.3501 | 0.0000 |  |
| 5x10_RepeatedKFold | 67 | tprr_oe_eb | M4b_Track_Over_Stopwatch_InnerSel3 | -0.2161 | 0.0351 | -0.1295 | 0.0008 | wr_brk_first_1s_dist(25), wr_brk_peak_ac(19), wr_brk_peak_jerk(17), gaunt_speed_cv(16) |
| 5x10_RepeatedKFold | 67 | tprr_oe_eb | M5b_Track_Over_Draft_InnerSel3 | -0.0599 | 0.0328 | 0.2111 | 0.0000 | wr_brk_first_1s_dist(25), wr_brk_peak_ac(19), wr_brk_peak_jerk(17), gaunt_speed_cv(16) |

### WR 3-Cone Opt-Out Subgroup (`three_cone` is null)
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tprr_oe | gaunt_speed_cv | 49 | 0.249 | 0.084 | 0.351 | 0.013 | 0.404 | 0.004 |
| sep_oe_all | wr_brk_peak_bend_power | 49 | -0.196 | 0.177 | -0.243 | 0.093 | -0.345 | 0.015 |
| sep_oe_all | wr_cut_peak_bend_power | 49 | -0.066 | 0.651 | -0.144 | 0.322 | -0.332 | 0.020 |
| tprr_oe | gaunt_peak_speed | 49 | 0.259 | 0.072 | 0.305 | 0.033 | 0.312 | 0.029 |
| sep_oe_all | gaunt_path_drift | 49 | 0.252 | 0.080 | 0.191 | 0.188 | 0.292 | 0.041 |
| sep_oe_all | wr_brk_speed_ret | 49 | -0.282 | 0.049 | -0.264 | 0.067 | -0.289 | 0.044 |
| tprr_oe | wr_brk_peak_ac | 49 | 0.207 | 0.153 | 0.280 | 0.051 | 0.278 | 0.053 |
| sep_oe_breaks | wr_cut_peak_bend_power | 49 | -0.064 | 0.663 | -0.145 | 0.320 | -0.276 | 0.055 |
| sep_oe_breaks | wr_brk_peak_bend_power | 49 | -0.114 | 0.434 | -0.204 | 0.159 | -0.257 | 0.075 |
| tprr_oe | wr_brk_peak_bend_power | 49 | 0.252 | 0.081 | 0.251 | 0.082 | 0.256 | 0.075 |
| sep_oe_all | wr_cut_peak_ac | 49 | -0.066 | 0.651 | -0.137 | 0.349 | -0.237 | 0.101 |
| sep_oe_breaks | gaunt_path_drift | 49 | 0.290 | 0.044 | 0.157 | 0.283 | 0.208 | 0.151 |

## 5. Angle 4: DB Coverage & Backpedal Transitions
- Players `>=30` cov snaps: **78** | `>=50` cov snaps: **74** | 3-Cone opt-outs (`>=30`): **61**

### DB Top Univariate Correlations vs. `tackle_oe` (Controlling for Weight, Height, CB/S)
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tackle_oe | db_gaunt_path_drift | 77 | 0.091 | 0.429 | 0.257 | 0.024 | 0.259 | 0.023 |
| tackle_oe | box_peak_jerk | 78 | 0.182 | 0.110 | 0.231 | 0.042 | 0.243 | 0.032 |
| tackle_oe | bp45_peak_bend_power | 78 | -0.197 | 0.084 | -0.240 | 0.035 | -0.230 | 0.043 |
| tackle_oe | bp45_peak_speed | 78 | -0.021 | 0.857 | -0.202 | 0.076 | -0.182 | 0.110 |
| tackle_oe | bp45_peak_ac | 78 | -0.131 | 0.254 | -0.181 | 0.113 | -0.182 | 0.111 |
| tackle_oe | db_pool_peak_ac | 78 | -0.077 | 0.503 | -0.185 | 0.106 | -0.180 | 0.115 |
| tackle_oe | box_active_duration | 78 | 0.100 | 0.382 | 0.129 | 0.259 | 0.173 | 0.130 |
| tackle_oe | w_mean_speed | 78 | -0.103 | 0.370 | -0.180 | 0.115 | -0.169 | 0.139 |
| tackle_oe | box_mean_speed | 78 | 0.161 | 0.160 | 0.178 | 0.120 | 0.161 | 0.159 |
| tackle_oe | db_pool_peak_speed | 78 | -0.124 | 0.278 | -0.143 | 0.211 | -0.149 | 0.192 |
| tackle_oe | w_active_duration | 78 | 0.144 | 0.208 | 0.164 | 0.151 | 0.144 | 0.208 |
| tackle_oe | bp45_peak_omega | 78 | -0.071 | 0.538 | -0.125 | 0.275 | -0.137 | 0.230 |
| tackle_oe | bp45_active_duration | 78 | -0.013 | 0.911 | -0.119 | 0.301 | -0.136 | 0.236 |
| tackle_oe | box_peak_decel | 78 | 0.062 | 0.591 | 0.079 | 0.491 | 0.130 | 0.255 |
| tackle_oe | bp45_peak_jerk | 78 | -0.101 | 0.380 | -0.138 | 0.228 | -0.128 | 0.263 |
| tackle_oe | box_peak_ac | 78 | -0.074 | 0.520 | -0.114 | 0.321 | -0.125 | 0.276 |
| tackle_oe | db_pool_peak_decel | 78 | -0.050 | 0.663 | -0.126 | 0.272 | -0.124 | 0.279 |
| tackle_oe | bp90_peak_decel | 78 | -0.050 | 0.667 | -0.141 | 0.219 | -0.123 | 0.282 |

### DB Top Univariate Correlations vs. `def_epa_oe`
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| def_epa_oe | db_gaunt_path_drift | 77 | 0.248 | 0.029 | 0.346 | 0.002 | 0.359 | 0.001 |
| def_epa_oe | three_cone | 17 | 0.306 | 0.232 | 0.242 | 0.349 | 0.206 | 0.428 |
| def_epa_oe | forty | 68 | 0.037 | 0.766 | -0.037 | 0.763 | -0.153 | 0.213 |
| def_epa_oe | db_gaunt_speed_cv | 77 | -0.145 | 0.209 | -0.134 | 0.246 | -0.149 | 0.197 |
| def_epa_oe | ngs_athleticism_score | 78 | 0.090 | 0.431 | 0.107 | 0.352 | 0.105 | 0.359 |
| def_epa_oe | bp45_peak_decel | 78 | -0.108 | 0.345 | -0.089 | 0.440 | -0.103 | 0.368 |
| def_epa_oe | bp45_active_duration | 78 | -0.104 | 0.364 | -0.091 | 0.430 | -0.099 | 0.386 |
| def_epa_oe | bp45_peak_jerk | 78 | -0.085 | 0.458 | -0.078 | 0.500 | -0.095 | 0.410 |
| def_epa_oe | db_gaunt_mean_speed | 77 | 0.137 | 0.233 | 0.110 | 0.339 | 0.092 | 0.426 |
| def_epa_oe | db_pool_peak_decel | 78 | -0.116 | 0.314 | -0.087 | 0.449 | -0.090 | 0.434 |
| def_epa_oe | bp90_reaccel | 78 | 0.092 | 0.422 | 0.105 | 0.360 | 0.084 | 0.465 |
| def_epa_oe | ten_yd_split | 68 | 0.083 | 0.499 | -0.006 | 0.963 | -0.084 | 0.497 |
| def_epa_oe | bp45_peak_omega | 78 | -0.072 | 0.529 | -0.067 | 0.562 | -0.083 | 0.472 |
| def_epa_oe | arm_length | 78 | -0.110 | 0.336 | -0.034 | 0.766 | -0.079 | 0.493 |
| def_epa_oe | w_active_duration | 78 | 0.173 | 0.130 | 0.054 | 0.641 | 0.078 | 0.499 |

### DB Top Univariate Correlations vs. `log_def_snaps_per_season`
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| log_def_snaps_per_season | log_draft_pick | 78 | -0.636 | 0.000 | -0.526 | 0.000 | -0.551 | 0.000 |
| log_def_snaps_per_season | db_gaunt_path_drift | 77 | -0.254 | 0.026 | -0.349 | 0.002 | -0.374 | 0.001 |
| log_def_snaps_per_season | ngs_final_score | 78 | 0.391 | 0.000 | 0.309 | 0.006 | 0.346 | 0.002 |
| log_def_snaps_per_season | vertical | 65 | 0.330 | 0.007 | 0.297 | 0.016 | 0.289 | 0.020 |
| log_def_snaps_per_season | box_active_duration | 78 | -0.202 | 0.076 | -0.221 | 0.052 | -0.278 | 0.014 |
| log_def_snaps_per_season | three_cone | 17 | 0.095 | 0.718 | 0.034 | 0.896 | 0.251 | 0.331 |
| log_def_snaps_per_season | bp45_reaccel | 78 | -0.257 | 0.023 | -0.219 | 0.054 | -0.235 | 0.038 |
| log_def_snaps_per_season | broad_jump | 60 | 0.265 | 0.041 | 0.192 | 0.142 | 0.218 | 0.095 |
| log_def_snaps_per_season | bp45_active_duration | 78 | -0.270 | 0.017 | -0.220 | 0.053 | -0.211 | 0.064 |
| log_def_snaps_per_season | w_mean_speed | 78 | 0.165 | 0.150 | 0.203 | 0.074 | 0.200 | 0.079 |
| log_def_snaps_per_season | w_peak_jerk | 78 | 0.253 | 0.026 | 0.198 | 0.082 | 0.196 | 0.086 |
| log_def_snaps_per_season | bp90_peak_ac | 78 | 0.247 | 0.029 | 0.203 | 0.075 | 0.192 | 0.093 |
| log_def_snaps_per_season | bp45_peak_decel | 78 | -0.216 | 0.057 | -0.187 | 0.100 | -0.189 | 0.097 |
| log_def_snaps_per_season | bp90_peak_jerk | 78 | 0.183 | 0.109 | 0.187 | 0.100 | 0.174 | 0.128 |
| log_def_snaps_per_season | db_pool_peak_decel | 78 | -0.183 | 0.110 | -0.162 | 0.156 | -0.169 | 0.140 |

### DB Combine -> Game 10 Hz Translation (Top 15 by |partial_r|)
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| game_db_o_dir_cos | box_peak_ac | 78 | -0.352 | 0.002 | -0.367 | 0.001 | -0.377 | 0.001 |
| game_db_peak_decel | bp45_reaccel | 78 | -0.177 | 0.121 | -0.135 | 0.237 | -0.340 | 0.002 |
| game_db_o_rate_p95 | bp90_peak_ac | 78 | -0.107 | 0.351 | -0.132 | 0.249 | -0.313 | 0.005 |
| game_db_o_rate_p95 | w_active_duration | 78 | -0.062 | 0.592 | -0.150 | 0.191 | -0.282 | 0.012 |
| game_db_p95_accel | w_active_duration | 78 | -0.241 | 0.033 | -0.230 | 0.043 | -0.281 | 0.013 |
| game_db_p95_jerk | bp45_reaccel | 78 | -0.221 | 0.052 | -0.288 | 0.011 | -0.273 | 0.016 |
| game_db_peak_decel | bp45_peak_speed | 78 | -0.267 | 0.018 | -0.274 | 0.015 | -0.264 | 0.020 |
| game_db_p95_accel | w_peak_decel | 78 | -0.129 | 0.261 | -0.153 | 0.180 | -0.262 | 0.021 |
| game_db_p95_ac | bp45_reaccel | 78 | -0.216 | 0.057 | -0.261 | 0.021 | -0.258 | 0.023 |
| game_db_peak_speed | bp45_peak_jerk | 78 | 0.133 | 0.246 | 0.083 | 0.469 | 0.254 | 0.025 |
| game_db_peak_speed | three_cone | 17 | -0.439 | 0.078 | -0.449 | 0.071 | -0.243 | 0.346 |
| game_db_peak_speed | bp90_reaccel | 78 | -0.191 | 0.094 | -0.229 | 0.044 | -0.234 | 0.039 |
| game_db_o_rate_p95 | bp45_reaccel | 78 | -0.254 | 0.025 | -0.315 | 0.005 | -0.229 | 0.044 |
| game_db_o_rate_p95 | w_mean_speed | 78 | 0.181 | 0.113 | 0.182 | 0.111 | 0.227 | 0.046 |
| game_db_peak_speed | w_mean_speed | 78 | 0.124 | 0.281 | 0.174 | 0.127 | 0.227 | 0.046 |

### DB Game 10 Hz -> NFL Outcomes (Top 15 by |partial_r|)
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| def_epa_oe | game_db_peak_speed | 78 | -0.175 | 0.125 | -0.275 | 0.015 | -0.283 | 0.012 |
| log_def_snaps_per_season | game_db_peak_speed | 78 | 0.092 | 0.421 | 0.186 | 0.103 | 0.258 | 0.022 |
| def_epa_oe | game_db_p95_accel | 78 | -0.157 | 0.169 | -0.276 | 0.014 | -0.249 | 0.028 |
| log_def_snaps_per_season | game_db_p95_ac | 78 | 0.141 | 0.217 | 0.193 | 0.091 | 0.195 | 0.087 |
| log_def_snaps_per_season | game_db_p95_accel | 78 | 0.132 | 0.251 | 0.193 | 0.090 | 0.184 | 0.107 |
| tackle_oe | game_db_o_dir_cos | 78 | 0.027 | 0.816 | 0.123 | 0.284 | 0.179 | 0.117 |
| def_epa_oe | game_db_p95_jerk | 78 | -0.198 | 0.082 | -0.192 | 0.093 | -0.177 | 0.122 |
| tackle_oe | game_db_peak_decel | 78 | 0.109 | 0.341 | 0.157 | 0.171 | 0.132 | 0.249 |
| tackle_oe_eb | game_db_o_dir_cos | 78 | 0.012 | 0.917 | 0.093 | 0.416 | 0.125 | 0.277 |
| log_def_snaps_per_season | game_db_p95_jerk | 78 | -0.027 | 0.814 | -0.117 | 0.307 | -0.118 | 0.303 |
| tackle_oe | game_db_p95_jerk | 78 | -0.058 | 0.617 | 0.108 | 0.346 | 0.111 | 0.335 |
| tackle_oe_eb | game_db_peak_decel | 78 | 0.118 | 0.302 | 0.131 | 0.254 | 0.104 | 0.363 |
| log_def_snaps_per_season | game_db_peak_decel | 78 | -0.062 | 0.589 | -0.080 | 0.484 | -0.103 | 0.372 |
| def_epa_oe | game_db_p95_ac | 78 | 0.010 | 0.930 | -0.106 | 0.357 | -0.091 | 0.429 |
| tackle_oe_eb | game_db_p95_ac | 78 | -0.048 | 0.676 | -0.090 | 0.434 | -0.080 | 0.487 |

### DB Out-of-Sample CV (`>=30` Cov Snaps, `tackle_oe`)
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5x10_RepeatedKFold | 68 | tackle_oe | M0_Anthro | -0.0422 | 0.0307 | -0.2618 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | tackle_oe | M1_Stopwatch_NGS | -0.0392 | 0.0306 | -0.2668 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | tackle_oe | M2_Add_Draft | -0.0365 | 0.0306 | -0.2619 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | tackle_oe | M3_Track_Only_Trio | -0.0567 | 0.0309 | -0.0918 | 0.0166 |  |
| 5x10_RepeatedKFold | 68 | tackle_oe | M4_Track_Over_Stopwatch_Trio | -0.0605 | 0.0310 | -0.2829 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | tackle_oe | M5_Track_Over_Draft_Trio | -0.0610 | 0.0310 | -0.2563 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | tackle_oe | M4b_Track_Over_Stopwatch_InnerSel3 | -0.1584 | 0.0323 | -0.1913 | 0.0000 | bp45_peak_bend_power(32), box_peak_jerk(23), db_pool_peak_ac(21), db_gaunt_path_drift(15) |
| 5x10_RepeatedKFold | 68 | tackle_oe | M5b_Track_Over_Draft_InnerSel3 | -0.1511 | 0.0323 | -0.1791 | 0.0000 | bp45_peak_bend_power(32), box_peak_jerk(23), db_pool_peak_ac(21), db_gaunt_path_drift(15) |

### DB Out-of-Sample CV (`>=50` Cov Snaps, `tackle_oe`)
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5x10_RepeatedKFold | 64 | tackle_oe | M0_Anthro | -0.0349 | 0.0238 | -0.2342 | 0.0000 |  |
| 5x10_RepeatedKFold | 64 | tackle_oe | M1_Stopwatch_NGS | -0.0578 | 0.0240 | -0.2494 | 0.0000 |  |
| 5x10_RepeatedKFold | 64 | tackle_oe | M2_Add_Draft | -0.0440 | 0.0239 | -0.2686 | 0.0000 |  |
| 5x10_RepeatedKFold | 64 | tackle_oe | M3_Track_Only_Trio | -0.0683 | 0.0241 | -0.1224 | 0.0019 |  |
| 5x10_RepeatedKFold | 64 | tackle_oe | M4_Track_Over_Stopwatch_Trio | -0.0706 | 0.0242 | -0.2119 | 0.0000 |  |
| 5x10_RepeatedKFold | 64 | tackle_oe | M5_Track_Over_Draft_Trio | -0.0692 | 0.0242 | -0.2157 | 0.0000 |  |
| 5x10_RepeatedKFold | 64 | tackle_oe | M4b_Track_Over_Stopwatch_InnerSel3 | -0.1313 | 0.0248 | -0.1792 | 0.0000 | box_peak_jerk(34), w_active_duration(30), bp45_peak_omega(23), bp45_peak_ac(21) |
| 5x10_RepeatedKFold | 64 | tackle_oe | M5b_Track_Over_Draft_InnerSel3 | -0.1163 | 0.0247 | -0.1887 | 0.0000 | box_peak_jerk(34), w_active_duration(30), bp45_peak_omega(23), bp45_peak_ac(21) |

### DB Out-of-Sample CV (`>=30` Cov Snaps, Secondary Outcomes)
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5x10_RepeatedKFold | 68 | def_epa_oe | M0_Anthro | -0.0723 | 0.1320 | -0.2065 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | def_epa_oe | M1_Stopwatch_NGS | -0.0727 | 0.1320 | -0.2402 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | def_epa_oe | M2_Add_Draft | -0.0682 | 0.1317 | -0.2459 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | def_epa_oe | M3_Track_Only_Trio | -0.0411 | 0.1300 | -0.2557 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | def_epa_oe | M4_Track_Over_Stopwatch_Trio | -0.0647 | 0.1315 | -0.2895 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | def_epa_oe | M5_Track_Over_Draft_Trio | -0.0612 | 0.1313 | -0.2863 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | def_epa_oe | M4b_Track_Over_Stopwatch_InnerSel3 | -0.1231 | 0.1351 | -0.0994 | 0.0095 | db_gaunt_path_drift(49), db_gaunt_speed_cv(20), bp45_peak_speed(16), box_peak_ac(12) |
| 5x10_RepeatedKFold | 68 | def_epa_oe | M5b_Track_Over_Draft_InnerSel3 | -0.1342 | 0.1357 | -0.1180 | 0.0021 | db_gaunt_path_drift(49), db_gaunt_speed_cv(20), bp45_peak_speed(16), box_peak_ac(12) |
| 5x10_RepeatedKFold | 68 | tackle_oe_eb | M0_Anthro | -0.0452 | 0.0196 | -0.2822 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | tackle_oe_eb | M1_Stopwatch_NGS | -0.0376 | 0.0195 | -0.2703 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | tackle_oe_eb | M2_Add_Draft | -0.0321 | 0.0194 | -0.2436 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | tackle_oe_eb | M3_Track_Only_Trio | -0.0607 | 0.0197 | -0.1725 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | tackle_oe_eb | M4_Track_Over_Stopwatch_Trio | -0.0620 | 0.0197 | -0.2614 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | tackle_oe_eb | M5_Track_Over_Draft_Trio | -0.0560 | 0.0197 | -0.2728 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | tackle_oe_eb | M4b_Track_Over_Stopwatch_InnerSel3 | -0.2012 | 0.0210 | -0.2721 | 0.0000 | box_peak_jerk(34), bp45_peak_bend_power(20), bp45_peak_ac(13), bp45_peak_speed(11) |
| 5x10_RepeatedKFold | 68 | tackle_oe_eb | M5b_Track_Over_Draft_InnerSel3 | -0.1932 | 0.0209 | -0.2827 | 0.0000 | box_peak_jerk(34), bp45_peak_bend_power(20), bp45_peak_ac(13), bp45_peak_speed(11) |
| 5x10_RepeatedKFold | 68 | log_def_snaps_per_season | M0_Anthro | -0.0444 | 1.0198 | -0.2841 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | log_def_snaps_per_season | M1_Stopwatch_NGS | -0.0538 | 1.0243 | -0.2809 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | log_def_snaps_per_season | M2_Add_Draft | 0.1463 | 0.9219 | 0.3860 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | log_def_snaps_per_season | M3_Track_Only_Trio | -0.0493 | 1.0221 | -0.2762 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | log_def_snaps_per_season | M4_Track_Over_Stopwatch_Trio | -0.0548 | 1.0248 | -0.2863 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | log_def_snaps_per_season | M5_Track_Over_Draft_Trio | 0.1085 | 0.9421 | 0.3406 | 0.0000 |  |
| 5x10_RepeatedKFold | 68 | log_def_snaps_per_season | M4b_Track_Over_Stopwatch_InnerSel3 | -0.0281 | 1.0118 | 0.2127 | 0.0000 | db_gaunt_path_drift(49), box_active_duration(30), bp45_reaccel(23), bp90_peak_ac(14) |
| 5x10_RepeatedKFold | 68 | log_def_snaps_per_season | M5b_Track_Over_Draft_InnerSel3 | 0.2719 | 0.8515 | 0.5309 | 0.0000 | db_gaunt_path_drift(49), box_active_duration(30), bp45_reaccel(23), bp90_peak_ac(14) |

### DB 3-Cone Opt-Out Subgroup (`three_cone` is null)
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| log_def_snaps_per_season | db_gaunt_path_drift | 60 | -0.324 | 0.011 | -0.418 | 0.001 | -0.471 | 0.000 |
| def_epa_oe | db_gaunt_path_drift | 60 | 0.264 | 0.042 | 0.357 | 0.005 | 0.372 | 0.003 |
| log_def_snaps_per_season | box_active_duration | 61 | -0.267 | 0.038 | -0.237 | 0.066 | -0.347 | 0.006 |
| tackle_oe | db_gaunt_path_drift | 60 | 0.164 | 0.210 | 0.336 | 0.009 | 0.332 | 0.010 |
| log_def_snaps_per_season | bp45_reaccel | 61 | -0.269 | 0.036 | -0.221 | 0.087 | -0.265 | 0.039 |
| tackle_oe | box_peak_jerk | 61 | 0.230 | 0.074 | 0.258 | 0.045 | 0.264 | 0.040 |
| def_epa_oe | forty | 54 | -0.051 | 0.714 | -0.140 | 0.313 | -0.272 | 0.047 |
| tackle_oe | box_peak_decel | 61 | 0.137 | 0.293 | 0.147 | 0.259 | 0.249 | 0.053 |
| tackle_oe | bp90_peak_decel | 61 | -0.183 | 0.158 | -0.248 | 0.054 | -0.240 | 0.062 |
| def_epa_oe | bp90_peak_speed | 61 | 0.218 | 0.092 | 0.239 | 0.063 | 0.222 | 0.086 |
| log_def_snaps_per_season | w_peak_jerk | 61 | 0.287 | 0.025 | 0.211 | 0.103 | 0.220 | 0.088 |
| tackle_oe | bp45_peak_bend_power | 61 | -0.188 | 0.146 | -0.239 | 0.064 | -0.215 | 0.096 |

### DB Sub-Position `CB`: Top Univariate Correlations
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| def_epa_oe | db_gaunt_path_drift | 42 | 0.329 | 0.033 | 0.314 | 0.043 | 0.393 | 0.010 |
| def_epa_oe | bp45_peak_omega | 42 | -0.247 | 0.115 | -0.283 | 0.070 | -0.362 | 0.019 |
| def_epa_oe | bp45_peak_decel | 42 | -0.285 | 0.068 | -0.261 | 0.094 | -0.307 | 0.048 |
| def_epa_oe | bp45_active_duration | 42 | -0.202 | 0.199 | -0.246 | 0.117 | -0.304 | 0.050 |
| def_epa_oe | db_pool_peak_decel | 42 | -0.277 | 0.076 | -0.253 | 0.106 | -0.302 | 0.052 |
| def_epa_oe | bp45_peak_ac | 42 | -0.257 | 0.101 | -0.224 | 0.154 | -0.276 | 0.077 |
| def_epa_oe | db_gaunt_mean_speed | 42 | 0.235 | 0.134 | 0.267 | 0.087 | 0.274 | 0.079 |
| def_epa_oe | forty | 37 | -0.181 | 0.285 | -0.257 | 0.125 | -0.268 | 0.109 |
| def_epa_oe | bp90_active_duration | 42 | -0.245 | 0.118 | -0.158 | 0.319 | -0.230 | 0.143 |
| def_epa_oe | box_peak_jerk | 42 | 0.150 | 0.344 | 0.168 | 0.289 | 0.230 | 0.144 |
| def_epa_oe | db_pool_peak_ac | 42 | -0.236 | 0.132 | -0.179 | 0.257 | -0.220 | 0.162 |
| def_epa_oe | bp90_peak_decel | 42 | -0.103 | 0.518 | -0.145 | 0.361 | -0.198 | 0.208 |

### DB Sub-Position `S`: Top Univariate Correlations
| outcome | feature | n | spearman_r | spearman_p | pearson_r | pearson_p | partial_r | partial_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| def_epa_oe | db_gaunt_path_drift | 35 | 0.119 | 0.495 | 0.365 | 0.031 | 0.355 | 0.036 |
| def_epa_oe | db_pool_peak_ac | 36 | 0.199 | 0.244 | 0.225 | 0.188 | 0.223 | 0.192 |
| def_epa_oe | bp45_peak_ac | 36 | 0.166 | 0.334 | 0.208 | 0.224 | 0.199 | 0.243 |
| def_epa_oe | db_gaunt_speed_cv | 35 | -0.029 | 0.869 | -0.212 | 0.221 | -0.197 | 0.256 |
| def_epa_oe | arm_length | 36 | -0.147 | 0.392 | -0.200 | 0.242 | -0.195 | 0.255 |
| def_epa_oe | w_active_duration | 36 | 0.269 | 0.113 | 0.163 | 0.343 | 0.183 | 0.286 |
| def_epa_oe | box_peak_jerk | 36 | -0.155 | 0.366 | -0.171 | 0.320 | -0.176 | 0.305 |
| def_epa_oe | box_mean_speed | 36 | -0.196 | 0.252 | -0.142 | 0.409 | -0.172 | 0.315 |
| def_epa_oe | bp45_peak_bend_power | 36 | 0.202 | 0.239 | 0.161 | 0.349 | 0.150 | 0.382 |
| def_epa_oe | ngs_athleticism_score | 36 | 0.146 | 0.396 | 0.157 | 0.359 | 0.149 | 0.385 |
| def_epa_oe | log_draft_pick | 36 | 0.085 | 0.622 | 0.131 | 0.447 | 0.149 | 0.387 |
| def_epa_oe | bp45_peak_speed | 36 | -0.136 | 0.429 | -0.138 | 0.423 | -0.145 | 0.399 |

### DB Sub-Position `CB`: LOOCV Benchmark (`tackle_oe`)
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LOOCV | 37 | tackle_oe | M0_Anthro | 0.1433 | 0.0206 | 0.3936 | 0.0159 |  |
| LOOCV | 37 | tackle_oe | M1_Stopwatch_NGS | 0.0165 | 0.0221 | 0.2279 | 0.1749 |  |
| LOOCV | 37 | tackle_oe | M2_Add_Draft | -0.0187 | 0.0225 | 0.1894 | 0.2616 |  |
| LOOCV | 37 | tackle_oe | M3_Track_Only_Trio | -0.1353 | 0.0237 | -0.3845 | 0.0188 |  |
| LOOCV | 37 | tackle_oe | M4_Track_Over_Stopwatch_Trio | -0.0655 | 0.0230 | 0.0847 | 0.6181 |  |
| LOOCV | 37 | tackle_oe | M5_Track_Over_Draft_Trio | -0.1001 | 0.0234 | 0.0240 | 0.8877 |  |
| LOOCV | 37 | tackle_oe | M4b_Track_Over_Stopwatch_InnerSel3 | -0.1439 | 0.0238 | 0.2267 | 0.1772 | box_active_duration(37), bp90_active_duration(37), w_peak_ac(28), box_mean_speed(4) |
| LOOCV | 37 | tackle_oe | M5b_Track_Over_Draft_InnerSel3 | -0.1167 | 0.0235 | 0.2474 | 0.1398 | box_active_duration(37), bp90_active_duration(37), w_peak_ac(28), box_mean_speed(4) |

### DB Sub-Position `S`: LOOCV Benchmark (`tackle_oe`)
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | top_selected_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LOOCV | 31 | tackle_oe | M0_Anthro | -0.3570 | 0.0428 | -0.7187 | 0.0000 |  |
| LOOCV | 31 | tackle_oe | M1_Stopwatch_NGS | -0.3319 | 0.0424 | -0.7258 | 0.0000 |  |
| LOOCV | 31 | tackle_oe | M2_Add_Draft | -0.2837 | 0.0416 | -0.7409 | 0.0000 |  |
| LOOCV | 31 | tackle_oe | M3_Track_Only_Trio | -0.1559 | 0.0395 | -0.1673 | 0.3683 |  |
| LOOCV | 31 | tackle_oe | M4_Track_Over_Stopwatch_Trio | -0.2799 | 0.0416 | -0.7797 | 0.0000 |  |
| LOOCV | 31 | tackle_oe | M5_Track_Over_Draft_Trio | -0.2525 | 0.0411 | -0.8027 | 0.0000 |  |
| LOOCV | 31 | tackle_oe | M4b_Track_Over_Stopwatch_InnerSel3 | -0.2276 | 0.0407 | -0.1677 | 0.3671 | db_pool_peak_ac(30), bp45_peak_bend_power(27), db_gaunt_path_drift(17), bp45_peak_ac(14) |
| LOOCV | 31 | tackle_oe | M5b_Track_Over_Draft_InnerSel3 | -0.2317 | 0.0408 | -0.1433 | 0.4417 | db_pool_peak_ac(30), bp45_peak_bend_power(27), db_gaunt_path_drift(17), bp45_peak_ac(14) |
