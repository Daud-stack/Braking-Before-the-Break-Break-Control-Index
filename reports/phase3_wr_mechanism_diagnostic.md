# Phase 3: WR Route Break Mechanism Diagnostic & Calibration Audit

## 1. Draft-Year Calibration ANOVA (Combine Breaking Routes)
| drill_name | metric | mean_2023 | mean_2024 | mean_2025 | anova_F | anova_p |
| --- | --- | --- | --- | --- | --- | --- |
| COMEBACK_ROUTE_RIGHT | stem_entry_speed | 8.224 | 8.166 | 8.004 | 7.713 | 0.001 |
| COMEBACK_ROUTE_RIGHT | apex_bend_power | 27.020 | 25.522 | 14.133 | 44.904 | 0.000 |
| COMEBACK_ROUTE_RIGHT | apex_ac | 7.958 | 8.095 | 6.168 | 25.120 | 0.000 |
| COMEBACK_ROUTE_RIGHT | peak_decel | 6.071 | 6.517 | 8.510 | 107.986 | 0.000 |
| COMEBACK_ROUTE_RIGHT | apex_turn_radius | 1.958 | 1.759 | 2.450 | 1.348 | 0.264 |
| COMEBACK_ROUTE_RIGHT | min_break_speed | 3.191 | 2.966 | 0.551 | 444.329 | 0.000 |
| CURL_ROUTE_RIGHT | stem_entry_speed | 7.003 | 6.818 | 7.005 | 3.518 | 0.033 |
| CURL_ROUTE_RIGHT | apex_bend_power | 18.931 | 15.971 | 15.158 | 3.443 | 0.036 |
| CURL_ROUTE_RIGHT | apex_ac | 6.853 | 8.009 | 7.705 | 15.011 | 0.000 |
| CURL_ROUTE_RIGHT | peak_decel | 6.131 | 7.343 | 7.271 | 11.494 | 0.000 |
| CURL_ROUTE_RIGHT | apex_turn_radius | 2.180 | 0.824 | 0.742 | 5.180 | 0.007 |
| CURL_ROUTE_RIGHT | min_break_speed | 2.491 | 1.800 | 1.790 | 4.959 | 0.009 |
| DAGGER_ROUTE_LEFT | stem_entry_speed | 7.970 | 8.253 | 8.299 | 21.156 | 0.000 |
| DAGGER_ROUTE_LEFT | apex_bend_power | 47.128 | 51.226 | 51.110 | 10.111 | 0.000 |
| DAGGER_ROUTE_LEFT | apex_ac | 7.050 | 7.205 | 7.154 | 0.993 | 0.374 |
| DAGGER_ROUTE_LEFT | peak_decel | 2.292 | 2.153 | 1.989 | 2.142 | 0.122 |
| DAGGER_ROUTE_LEFT | apex_turn_radius | 6.632 | 7.375 | 7.471 | 6.851 | 0.002 |
| DAGGER_ROUTE_LEFT | min_break_speed | 6.564 | 6.935 | 7.015 | 9.439 | 0.000 |
| SLANT_ROUTE_LEFT | stem_entry_speed | 7.337 | 7.071 | 5.700 | 38.472 | 0.000 |
| SLANT_ROUTE_LEFT | apex_bend_power | 34.936 | 31.649 | 25.447 | 15.373 | 0.000 |
| SLANT_ROUTE_LEFT | apex_ac | 4.767 | 4.463 | 4.384 | 2.932 | 0.058 |
| SLANT_ROUTE_LEFT | peak_decel | -0.586 | -0.946 | -1.997 | 14.951 | 0.000 |
| SLANT_ROUTE_LEFT | apex_turn_radius | 11.291 | 11.253 | 7.575 | 24.860 | 0.000 |
| SLANT_ROUTE_LEFT | min_break_speed | 7.190 | 6.877 | 5.698 | 21.680 | 0.000 |
| SPEED_OUT_ROUTE_LEFT | stem_entry_speed | 6.547 | 6.953 | 7.057 | 38.635 | 0.000 |
| SPEED_OUT_ROUTE_LEFT | apex_bend_power | 43.140 | 47.914 | 39.850 | 13.576 | 0.000 |
| SPEED_OUT_ROUTE_LEFT | apex_ac | 7.167 | 7.553 | 7.131 | 6.793 | 0.002 |
| SPEED_OUT_ROUTE_LEFT | peak_decel | 1.537 | 1.551 | 2.447 | 7.631 | 0.001 |
| SPEED_OUT_ROUTE_LEFT | apex_turn_radius | 5.216 | 5.539 | 4.894 | 2.420 | 0.093 |
| SPEED_OUT_ROUTE_LEFT | min_break_speed | 5.894 | 6.226 | 5.434 | 8.685 | 0.000 |
| POST_CORNER_ROUTE_RIGHT | stem_entry_speed | 7.769 | 7.624 | 9.015 | 78.962 | 0.000 |
| POST_CORNER_ROUTE_RIGHT | apex_bend_power | 39.277 | 45.430 | 38.489 | 19.254 | 0.000 |
| POST_CORNER_ROUTE_RIGHT | apex_ac | 5.202 | 6.139 | 4.396 | 74.376 | 0.000 |
| POST_CORNER_ROUTE_RIGHT | peak_decel | -0.224 | -0.126 | -0.136 | 0.073 | 0.930 |
| POST_CORNER_ROUTE_RIGHT | apex_turn_radius | 11.253 | 9.067 | 17.223 | 145.270 | 0.000 |
| POST_CORNER_ROUTE_RIGHT | min_break_speed | 7.493 | 7.370 | 8.613 | 41.961 | 0.000 |
| POST_CORNER_ROUTE_LEFT | stem_entry_speed | 7.970 | 8.079 |  | 3.515 | 0.065 |
| POST_CORNER_ROUTE_LEFT | apex_bend_power | 48.969 | 49.254 |  | 0.046 | 0.832 |
| POST_CORNER_ROUTE_LEFT | apex_ac | 7.176 | 6.918 |  | 4.164 | 0.045 |
| POST_CORNER_ROUTE_LEFT | peak_decel | 2.006 | 1.832 |  | 0.685 | 0.411 |
| POST_CORNER_ROUTE_LEFT | apex_turn_radius | 6.849 | 7.819 |  | 5.837 | 0.018 |
| POST_CORNER_ROUTE_LEFT | min_break_speed | 6.728 | 6.957 |  | 1.566 | 0.215 |
| SLOT_STRIKE_ROUTE_LEFT | stem_entry_speed | 5.182 | 5.553 | 5.516 | 1.911 | 0.153 |
| SLOT_STRIKE_ROUTE_LEFT | apex_bend_power | 17.915 | 16.890 | 16.836 | 0.059 | 0.942 |
| SLOT_STRIKE_ROUTE_LEFT | apex_ac | 7.321 | 7.463 | 7.387 | 0.163 | 0.850 |
| SLOT_STRIKE_ROUTE_LEFT | peak_decel | 4.387 | 5.015 | 4.949 | 0.349 | 0.706 |
| SLOT_STRIKE_ROUTE_LEFT | apex_turn_radius | 2.504 | 2.881 | 2.493 | 0.159 | 0.853 |
| SLOT_STRIKE_ROUTE_LEFT | min_break_speed | 2.623 | 2.636 | 2.454 | 0.057 | 0.944 |
| SLOT_SAIL_ROUTE_RIGHT | stem_entry_speed | 8.059 | 7.391 | 7.313 | 17.919 | 0.000 |
| SLOT_SAIL_ROUTE_RIGHT | apex_bend_power | 49.994 | 48.858 | 46.830 | 1.484 | 0.232 |
| SLOT_SAIL_ROUTE_RIGHT | apex_ac | 7.200 | 7.598 | 7.268 | 1.890 | 0.156 |
| SLOT_SAIL_ROUTE_RIGHT | peak_decel | 1.695 | 1.698 | 1.625 | 0.044 | 0.957 |
| SLOT_SAIL_ROUTE_RIGHT | apex_turn_radius | 7.060 | 5.773 | 5.865 | 6.777 | 0.002 |
| SLOT_SAIL_ROUTE_RIGHT | min_break_speed | 6.872 | 6.373 | 6.255 | 3.603 | 0.031 |

## 2. NFL WR Outcome Metadata & Draft-Year Means
- Route plays: **35,427** | Separation plays: **31,035**
- `lined_up_position` counts: `{'WR': 21600, 'SLOT_WR': 12452, 'TE': 1154, 'RB': 180, 'FB': 40, 'T': 1}`

### Outcome Means by Draft Year (`>=30` Sep Plays)
| draft_year | n_wrs | slot_rate | sep_oe_v1 | sep_oe_v2 | tprr_oe | yprr |
| --- | --- | --- | --- | --- | --- | --- |
| 2023.000 | 30.000 | 0.794 | 0.027 | 0.036 | -0.017 | 1.270 |
| 2024.000 | 26.000 | 0.804 | 0.001 | 0.010 | -0.014 | 1.249 |
| 2025.000 | 17.000 | 0.803 | 0.018 | 0.024 | -0.020 | 1.143 |

## 3. Confounder Stress Test vs. `sep_oe_v2` (Slot, TTT, Pass Length, Cushion, Route, Coverage, Year Controlled)
| outcome | feature | n | pearson_r | spearman_r | partial_wh_r | partial_wh_p | partial_full_r | partial_full_p | r_2023 | r_2024 | r_2025 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sep_oe_v2 | apex_bend_power | 73 | -0.189 | -0.218 | -0.289 | 0.013 | -0.400 | 0.000 | -0.386 | -0.132 | -0.107 |
| sep_oe_v2 | apex_bend_power_z | 73 | -0.122 | -0.138 | -0.296 | 0.011 | -0.297 | 0.011 | -0.373 | -0.021 | 0.255 |
| sep_oe_v2 | min_break_speed | 73 | -0.139 | -0.172 | -0.191 | 0.106 | -0.280 | 0.017 | -0.344 | 0.068 | -0.184 |
| sep_oe_v2 | stem_entry_speed_z | 73 | -0.093 | -0.076 | -0.224 | 0.057 | -0.220 | 0.061 | -0.187 | -0.189 | 0.256 |
| sep_oe_v2 | f40_first_1s_dist | 65 | -0.131 | -0.141 | -0.131 | 0.298 | -0.194 | 0.122 | -0.055 | -0.123 | -0.602 |
| sep_oe_v2 | three_cone | 24 | -0.222 | -0.254 | -0.160 | 0.456 | -0.187 | 0.382 | 0.126 | -0.340 |  |
| sep_oe_v2 | min_break_speed_z | 73 | -0.067 | -0.079 | -0.183 | 0.120 | -0.186 | 0.115 | -0.434 | 0.152 | 0.185 |
| sep_oe_v2 | apex_ac | 73 | -0.071 | -0.094 | -0.173 | 0.142 | -0.186 | 0.115 | -0.135 | -0.411 | 0.463 |
| sep_oe_v2 | vertical | 65 | 0.132 | 0.119 | 0.153 | 0.222 | 0.180 | 0.150 | 0.217 | -0.005 | 0.280 |
| sep_oe_v2 | f40_time_to_90pct_vmax | 65 | 0.242 | 0.265 | 0.190 | 0.130 | 0.176 | 0.162 | 0.141 | 0.227 | 0.387 |
| sep_oe_v2 | f40_peak_accel | 65 | -0.150 | -0.173 | -0.165 | 0.189 | -0.173 | 0.167 | -0.185 | -0.123 | -0.185 |
| sep_oe_v2 | peak_decel | 73 | 0.106 | 0.043 | 0.118 | 0.320 | 0.166 | 0.161 | 0.303 | -0.304 | 0.265 |
| sep_oe_v2 | apex_ac_z | 73 | -0.079 | -0.055 | -0.179 | 0.130 | -0.164 | 0.165 | -0.139 | -0.340 | 0.397 |
| sep_oe_v2 | apex_turn_radius | 73 | -0.135 | -0.143 | -0.140 | 0.238 | -0.153 | 0.197 | -0.231 | 0.155 | -0.314 |
| sep_oe_v2 | ten_yd_split | 67 | -0.204 | -0.125 | -0.142 | 0.251 | -0.139 | 0.261 | -0.419 | 0.034 | -0.029 |
| sep_oe_v2 | decel_distance_z | 73 | -0.142 | -0.155 | -0.157 | 0.184 | -0.139 | 0.242 | 0.074 | -0.311 | -0.268 |
| sep_oe_v2 | broad_jump | 66 | 0.090 | 0.089 | 0.136 | 0.275 | 0.134 | 0.284 | 0.275 | -0.098 | 0.132 |
| sep_oe_v2 | cut_crispness_ratio | 73 | 0.068 | -0.001 | 0.082 | 0.493 | 0.134 | 0.260 | 0.152 | -0.341 | 0.400 |
| sep_oe_v2 | ngs_athleticism_score | 73 | -0.064 | -0.100 | 0.080 | 0.499 | 0.120 | 0.311 | 0.191 | -0.247 | -0.201 |
| sep_oe_v2 | exit_recovery_ratio_z | 73 | 0.095 | 0.082 | 0.110 | 0.352 | 0.116 | 0.330 | 0.003 | 0.121 | 0.206 |
| sep_oe_v2 | release_1s_dist_z | 73 | -0.126 | 0.086 | -0.096 | 0.421 | -0.114 | 0.335 | -0.108 | 0.081 | -0.396 |
| sep_oe_v2 | exit_speed_1s_z | 73 | -0.044 | -0.054 | -0.100 | 0.400 | -0.106 | 0.372 | -0.226 | 0.069 | 0.128 |
| sep_oe_v2 | exit_peak_accel | 73 | 0.041 | 0.038 | 0.049 | 0.681 | 0.103 | 0.385 | 0.310 | -0.239 | 0.082 |
| sep_oe_v2 | f40_peak_speed | 65 | 0.221 | 0.143 | 0.103 | 0.413 | 0.100 | 0.427 | 0.278 | 0.146 | 0.195 |
| sep_oe_v2 | log_draft_pick | 73 | 0.176 | 0.158 | 0.100 | 0.401 | 0.092 | 0.438 | 0.050 | 0.229 | 0.353 |

### Confounder Stress Test vs. `sep_oe_v2_breaks`
| outcome | feature | n | pearson_r | spearman_r | partial_wh_r | partial_wh_p | partial_full_r | partial_full_p | r_2023 | r_2024 | r_2025 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sep_oe_v2_breaks | vertical | 65 | 0.215 | 0.226 | 0.252 | 0.043 | 0.292 | 0.018 | 0.237 | 0.215 | 0.376 |
| sep_oe_v2_breaks | apex_bend_power | 73 | -0.139 | -0.149 | -0.205 | 0.082 | -0.255 | 0.030 | -0.322 | -0.067 | 0.018 |
| sep_oe_v2_breaks | three_cone | 24 | -0.300 | -0.315 | -0.219 | 0.304 | -0.238 | 0.263 | -0.046 | -0.350 |  |
| sep_oe_v2_breaks | f40_peak_accel | 65 | -0.153 | -0.153 | -0.176 | 0.160 | -0.207 | 0.098 | -0.269 | -0.120 | -0.136 |
| sep_oe_v2_breaks | f40_first_1s_dist | 65 | -0.129 | -0.147 | -0.130 | 0.304 | -0.205 | 0.102 | -0.128 | -0.182 | -0.341 |
| sep_oe_v2_breaks | broad_jump | 66 | 0.161 | 0.128 | 0.191 | 0.124 | 0.197 | 0.113 | 0.209 | 0.028 | 0.332 |
| sep_oe_v2_breaks | apex_ac | 73 | -0.129 | -0.161 | -0.205 | 0.082 | -0.194 | 0.099 | -0.073 | -0.427 | 0.181 |
| sep_oe_v2_breaks | f40_time_to_90pct_vmax | 65 | 0.227 | 0.261 | 0.172 | 0.170 | 0.190 | 0.130 | 0.137 | 0.279 | 0.234 |
| sep_oe_v2_breaks | apex_bend_power_z | 73 | -0.071 | -0.085 | -0.184 | 0.120 | -0.188 | 0.112 | -0.347 | 0.029 | 0.267 |
| sep_oe_v2_breaks | decel_distance_z | 73 | -0.156 | -0.205 | -0.173 | 0.144 | -0.164 | 0.165 | 0.002 | -0.287 | -0.206 |
| sep_oe_v2_breaks | decel_duration_z | 73 | -0.183 | -0.190 | -0.161 | 0.173 | -0.153 | 0.195 | 0.130 | -0.290 | -0.494 |
| sep_oe_v2_breaks | short_shuttle | 29 | 0.289 | 0.256 | 0.220 | 0.251 | 0.148 | 0.443 | 0.399 | -0.099 | 0.312 |
| sep_oe_v2_breaks | apex_ac_z | 73 | -0.074 | -0.072 | -0.134 | 0.259 | -0.140 | 0.237 | -0.091 | -0.356 | 0.241 |
| sep_oe_v2_breaks | min_break_speed | 73 | -0.070 | -0.091 | -0.105 | 0.376 | -0.138 | 0.244 | -0.286 | 0.131 | -0.000 |
| sep_oe_v2_breaks | ten_yd_split | 67 | -0.195 | -0.109 | -0.145 | 0.241 | -0.134 | 0.279 | -0.480 | 0.141 | -0.050 |
| sep_oe_v2_breaks | stem_entry_speed_z | 73 | -0.030 | -0.055 | -0.135 | 0.256 | -0.132 | 0.265 | -0.217 | -0.051 | 0.312 |
| sep_oe_v2_breaks | exit_recovery_ratio_z | 73 | 0.108 | 0.108 | 0.133 | 0.260 | 0.126 | 0.289 | 0.020 | 0.206 | 0.102 |
| sep_oe_v2_breaks | f40_late_speed_retention | 65 | -0.204 | -0.155 | -0.106 | 0.400 | -0.120 | 0.340 | -0.184 | -0.073 | -0.313 |

### Confounder Stress Test vs. `sep_oe_v2_targeted` vs. `sep_oe_v2_untargeted`
**Targeted Plays Only:**
| outcome | feature | n | pearson_r | spearman_r | partial_wh_r | partial_wh_p | partial_full_r | partial_full_p | r_2023 | r_2024 | r_2025 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sep_oe_v2_targeted | f40_first_1s_dist | 61 | -0.038 | -0.041 | -0.010 | 0.941 | -0.240 | 0.062 | -0.112 | -0.123 | -0.346 |
| sep_oe_v2_targeted | short_shuttle | 26 | 0.319 | 0.317 | 0.214 | 0.293 | 0.191 | 0.350 | 0.521 |  | 0.289 |
| sep_oe_v2_targeted | f40_peak_accel | 61 | -0.089 | -0.074 | -0.054 | 0.682 | -0.178 | 0.170 | 0.003 | -0.148 | -0.181 |
| sep_oe_v2_targeted | vertical | 59 | -0.131 | -0.178 | -0.154 | 0.245 | -0.166 | 0.209 | -0.043 | -0.113 | -0.102 |
| sep_oe_v2_targeted | release_1s_dist_z | 67 | -0.199 | -0.136 | -0.180 | 0.145 | -0.157 | 0.203 | -0.087 | -0.147 | -0.390 |
| sep_oe_v2_targeted | apex_ac_z | 67 | -0.065 | -0.033 | -0.130 | 0.294 | -0.151 | 0.222 | -0.118 | -0.330 | 0.320 |
| sep_oe_v2_targeted | stem_peak_accel_z | 67 | 0.141 | 0.236 | 0.113 | 0.363 | 0.137 | 0.268 | 0.281 | 0.042 | 0.065 |
| sep_oe_v2_targeted | stem_entry_speed_z | 67 | 0.162 | 0.161 | 0.100 | 0.423 | 0.121 | 0.328 | 0.181 | 0.217 | 0.139 |
| sep_oe_v2_targeted | log_draft_pick | 67 | 0.180 | 0.177 | 0.131 | 0.291 | 0.117 | 0.344 | 0.100 | 0.217 | 0.195 |
| sep_oe_v2_targeted | exit_peak_accel_z | 67 | -0.123 | -0.027 | -0.118 | 0.342 | -0.112 | 0.365 | 0.084 | -0.380 | -0.091 |
| sep_oe_v2_targeted | exit_1s_dist_z | 67 | 0.169 | 0.080 | 0.124 | 0.316 | 0.110 | 0.377 | -0.020 | 0.280 | 0.292 |
| sep_oe_v2_targeted | apex_ac | 67 | -0.045 | -0.044 | -0.086 | 0.487 | -0.105 | 0.396 | -0.114 | -0.275 | 0.330 |

**Untargeted Plays Only:**
| outcome | feature | n | pearson_r | spearman_r | partial_wh_r | partial_wh_p | partial_full_r | partial_full_p | r_2023 | r_2024 | r_2025 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sep_oe_v2_untargeted | apex_bend_power | 73 | -0.208 | -0.260 | -0.305 | 0.009 | -0.431 | 0.000 | -0.461 | -0.167 | -0.047 |
| sep_oe_v2_untargeted | min_break_speed | 73 | -0.156 | -0.210 | -0.209 | 0.075 | -0.306 | 0.008 | -0.417 | 0.019 | -0.096 |
| sep_oe_v2_untargeted | apex_bend_power_z | 73 | -0.135 | -0.167 | -0.301 | 0.010 | -0.300 | 0.010 | -0.432 | -0.044 | 0.342 |
| sep_oe_v2_untargeted | stem_entry_speed_z | 73 | -0.153 | -0.157 | -0.293 | 0.012 | -0.294 | 0.011 | -0.275 | -0.268 | 0.266 |
| sep_oe_v2_untargeted | vertical | 65 | 0.197 | 0.168 | 0.226 | 0.071 | 0.244 | 0.051 | 0.253 | 0.020 | 0.383 |
| sep_oe_v2_untargeted | three_cone | 24 | -0.247 | -0.310 | -0.167 | 0.437 | -0.215 | 0.313 | 0.057 | -0.355 |  |
| sep_oe_v2_untargeted | min_break_speed_z | 73 | -0.087 | -0.121 | -0.203 | 0.085 | -0.209 | 0.076 | -0.525 | 0.112 | 0.265 |
| sep_oe_v2_untargeted | exit_recovery_ratio_z | 73 | 0.125 | 0.131 | 0.149 | 0.209 | 0.168 | 0.155 | 0.010 | 0.205 | 0.215 |
| sep_oe_v2_untargeted | apex_ac | 73 | -0.048 | -0.095 | -0.140 | 0.237 | -0.168 | 0.156 | -0.134 | -0.385 | 0.448 |
| sep_oe_v2_untargeted | apex_turn_radius | 73 | -0.152 | -0.175 | -0.160 | 0.177 | -0.167 | 0.159 | -0.292 | 0.079 | -0.221 |
| sep_oe_v2_untargeted | peak_decel | 73 | 0.104 | 0.059 | 0.116 | 0.329 | 0.164 | 0.165 | 0.346 | -0.290 | 0.160 |
| sep_oe_v2_untargeted | f40_peak_speed | 65 | 0.273 | 0.192 | 0.165 | 0.188 | 0.155 | 0.218 | 0.276 | 0.255 | 0.268 |

### Confounder Stress Test vs. `tprr_oe`
| outcome | feature | n | pearson_r | spearman_r | partial_wh_r | partial_wh_p | partial_full_r | partial_full_p | r_2023 | r_2024 | r_2025 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tprr_oe | three_cone | 24 | -0.399 | -0.388 | -0.431 | 0.036 | -0.518 | 0.009 | -0.620 | -0.337 |  |
| tprr_oe | log_draft_pick | 73 | -0.410 | -0.401 | -0.400 | 0.000 | -0.409 | 0.000 | -0.416 | -0.454 | -0.300 |
| tprr_oe | ngs_final_score | 73 | 0.291 | 0.346 | 0.290 | 0.013 | 0.300 | 0.010 | 0.201 | 0.451 | 0.336 |
| tprr_oe | turn_angle_deg_z | 73 | 0.213 | 0.188 | 0.200 | 0.090 | 0.203 | 0.085 | 0.313 | 0.174 | 0.123 |
| tprr_oe | apex_ac | 73 | 0.188 | 0.136 | 0.197 | 0.094 | 0.182 | 0.124 | 0.373 | -0.064 | 0.148 |
| tprr_oe | apex_ac_z | 73 | 0.211 | 0.167 | 0.214 | 0.069 | 0.181 | 0.125 | 0.417 | -0.070 | 0.113 |
| tprr_oe | short_shuttle | 29 | -0.111 | -0.000 | -0.142 | 0.464 | -0.176 | 0.362 | -0.420 | -0.105 | 0.414 |
| tprr_oe | broad_jump | 66 | 0.115 | 0.073 | 0.123 | 0.326 | 0.151 | 0.227 | -0.159 | 0.457 | 0.182 |
| tprr_oe | cut_crispness_ratio | 73 | 0.140 | 0.213 | 0.143 | 0.228 | 0.145 | 0.221 | 0.223 | 0.292 | -0.017 |
| tprr_oe | apex_turn_radius_z | 73 | -0.170 | -0.210 | -0.150 | 0.204 | -0.141 | 0.233 | -0.103 | -0.135 | -0.399 |
| tprr_oe | apex_turn_radius | 73 | -0.126 | -0.129 | -0.126 | 0.287 | -0.140 | 0.238 | -0.103 | -0.146 | -0.206 |
| tprr_oe | vertical | 65 | 0.200 | 0.242 | 0.187 | 0.137 | 0.139 | 0.269 | 0.083 | 0.296 | 0.227 |
| tprr_oe | apex_kappa_z | 73 | 0.106 | 0.144 | 0.093 | 0.436 | 0.133 | 0.263 | 0.001 | 0.137 | 0.279 |
| tprr_oe | release_1s_dist_z | 73 | 0.068 | 0.174 | 0.074 | 0.536 | 0.120 | 0.312 | -0.114 | 0.400 | -0.073 |
| tprr_oe | apex_jerk_z | 73 | 0.102 | 0.154 | 0.127 | 0.283 | 0.106 | 0.373 | 0.288 | -0.265 | 0.301 |
| tprr_oe | cut_crispness_ratio_z | 73 | 0.085 | 0.121 | 0.079 | 0.508 | 0.097 | 0.412 | 0.049 | 0.127 | 0.102 |
| tprr_oe | f40_time_to_90pct_vmax | 65 | -0.032 | 0.009 | -0.019 | 0.881 | 0.096 | 0.449 | -0.086 | 0.012 | 0.078 |
| tprr_oe | forty | 67 | -0.083 | -0.042 | -0.134 | 0.281 | -0.094 | 0.449 | 0.032 | -0.288 | 0.165 |

### Confounder Stress Test vs. `yprr`
| outcome | feature | n | pearson_r | spearman_r | partial_wh_r | partial_wh_p | partial_full_r | partial_full_p | r_2023 | r_2024 | r_2025 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| yprr | three_cone | 24 | -0.448 | -0.315 | -0.476 | 0.019 | -0.576 | 0.003 | -0.660 | -0.481 |  |
| yprr | log_draft_pick | 73 | -0.380 | -0.402 | -0.391 | 0.001 | -0.421 | 0.000 | -0.410 | -0.304 | -0.531 |
| yprr | ngs_final_score | 73 | 0.320 | 0.352 | 0.336 | 0.004 | 0.375 | 0.001 | 0.243 | 0.357 | 0.533 |
| yprr | short_shuttle | 29 | -0.120 | -0.019 | -0.245 | 0.200 | -0.240 | 0.209 | -0.313 | 0.018 | 0.278 |
| yprr | broad_jump | 66 | 0.090 | 0.086 | 0.107 | 0.391 | 0.167 | 0.181 | -0.071 | 0.304 | 0.258 |
| yprr | forty | 67 | -0.151 | -0.117 | -0.161 | 0.194 | -0.139 | 0.263 | -0.096 | -0.429 | 0.108 |
| yprr | apex_bend_power_z | 73 | 0.155 | 0.115 | 0.134 | 0.259 | 0.126 | 0.290 | 0.341 | -0.012 | -0.073 |
| yprr | peak_decel_z | 73 | -0.109 | 0.001 | -0.092 | 0.436 | -0.120 | 0.313 | -0.100 | 0.074 | -0.346 |
| yprr | apex_jerk_z | 73 | 0.143 | 0.186 | 0.141 | 0.234 | 0.116 | 0.327 | 0.312 | -0.113 | 0.155 |
| yprr | f40_time_to_90pct_vmax | 65 | -0.041 | 0.086 | -0.056 | 0.658 | 0.116 | 0.357 | -0.143 | -0.065 | 0.243 |
| yprr | speed_drop_pct_z | 73 | -0.074 | 0.020 | -0.069 | 0.564 | -0.111 | 0.352 | -0.134 | 0.070 | -0.185 |
| yprr | min_break_speed_z | 73 | 0.091 | 0.046 | 0.089 | 0.455 | 0.103 | 0.388 | 0.215 | 0.044 | -0.062 |
| yprr | cut_crispness_ratio | 73 | 0.084 | 0.156 | 0.086 | 0.472 | 0.098 | 0.412 | 0.213 | 0.207 | -0.010 |
| yprr | vertical | 65 | 0.164 | 0.187 | 0.151 | 0.229 | 0.096 | 0.445 | -0.033 | 0.316 | 0.451 |
| yprr | f40_peak_speed | 65 | 0.047 | 0.029 | 0.030 | 0.812 | 0.082 | 0.518 | 0.010 | 0.305 | -0.122 |
| yprr | apex_ac | 73 | 0.146 | 0.149 | 0.129 | 0.275 | 0.081 | 0.495 | 0.288 | -0.051 | 0.046 |
| yprr | apex_turn_radius | 73 | -0.060 | -0.121 | -0.054 | 0.648 | -0.081 | 0.496 | -0.047 | -0.055 | -0.153 |
| yprr | cut_crispness_ratio_z | 73 | -0.094 | -0.060 | -0.094 | 0.428 | -0.075 | 0.528 | -0.035 | -0.168 | -0.091 |

### Confounder Stress Test vs. `yac_oe_mean`
| outcome | feature | n | pearson_r | spearman_r | partial_wh_r | partial_wh_p | partial_full_r | partial_full_p | r_2023 | r_2024 | r_2025 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| yac_oe_mean | f40_peak_speed | 65 | -0.268 | -0.274 | -0.242 | 0.052 | -0.236 | 0.059 | -0.190 | -0.019 | -0.464 |
| yac_oe_mean | ten_yd_split | 67 | 0.245 | 0.260 | 0.225 | 0.067 | 0.226 | 0.066 | 0.182 | 0.240 | 0.411 |
| yac_oe_mean | apex_bend_power_z | 73 | 0.145 | 0.163 | 0.213 | 0.070 | 0.213 | 0.070 | 0.267 | -0.087 | 0.453 |
| yac_oe_mean | min_break_speed_z | 73 | 0.158 | 0.183 | 0.206 | 0.080 | 0.206 | 0.080 | 0.277 | -0.012 | 0.320 |
| yac_oe_mean | log_draft_pick | 73 | -0.218 | -0.261 | -0.186 | 0.115 | -0.195 | 0.098 | -0.328 | -0.090 | -0.434 |
| yac_oe_mean | f40_first_1s_dist | 65 | -0.197 | -0.137 | -0.203 | 0.105 | -0.163 | 0.194 | -0.006 | -0.183 | -0.246 |
| yac_oe_mean | three_cone | 24 | 0.189 | 0.270 | 0.187 | 0.380 | 0.157 | 0.463 | -0.086 | 0.678 |  |
| yac_oe_mean | peak_decel_z | 73 | -0.143 | -0.159 | -0.158 | 0.181 | -0.155 | 0.191 | -0.241 | 0.153 | -0.469 |
| yac_oe_mean | speed_drop_pct_z | 73 | -0.107 | -0.096 | -0.150 | 0.205 | -0.147 | 0.214 | -0.202 | 0.123 | -0.429 |
| yac_oe_mean | ngs_final_score | 73 | 0.153 | 0.198 | 0.129 | 0.278 | 0.147 | 0.215 | 0.196 | 0.201 | 0.134 |
| yac_oe_mean | broad_jump | 66 | -0.121 | -0.067 | -0.137 | 0.272 | -0.144 | 0.248 | 0.154 | -0.116 | -0.626 |
| yac_oe_mean | apex_bend_power | 73 | 0.089 | 0.158 | 0.118 | 0.319 | 0.141 | 0.234 | 0.237 | -0.167 | 0.352 |
| yac_oe_mean | ngs_athleticism_score | 73 | -0.073 | -0.082 | -0.140 | 0.238 | -0.133 | 0.263 | -0.127 | 0.082 | -0.163 |
| yac_oe_mean | mean_decel_z | 73 | -0.109 | -0.086 | -0.132 | 0.264 | -0.131 | 0.269 | -0.168 | 0.056 | -0.324 |
| yac_oe_mean | exit_1s_dist_z | 73 | 0.101 | 0.089 | 0.132 | 0.266 | 0.128 | 0.282 | 0.192 | -0.220 | 0.464 |

## 4. Drill-by-Drill Breakdown (Within-Year Z-Scored Features vs. `sep_oe_v2` & `tprr_oe`)
| outcome | feature | n | pearson_r | spearman_r | partial_wh_r | partial_wh_p | partial_full_r | partial_full_p | r_2023 | r_2024 | r_2025 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sep_oe_v2 | comeback_apex_bend_power_z | 65 | -0.299 | -0.325 | -0.355 | 0.004 | -0.346 | 0.005 | -0.379 | -0.052 | -0.576 |
| sep_oe_v2 | curl_apex_turn_radius_z | 69 | 0.294 | 0.212 | 0.295 | 0.014 | 0.296 | 0.013 | 0.215 | 0.482 | 0.151 |
| sep_oe_v2 | comeback_apex_ac_z | 65 | -0.135 | -0.096 | -0.255 | 0.040 | -0.251 | 0.044 | -0.034 | -0.205 | -0.322 |
| sep_oe_v2 | slant_min_break_speed_z | 73 | -0.164 | -0.090 | -0.248 | 0.034 | -0.246 | 0.036 | -0.226 | -0.090 | -0.132 |
| sep_oe_v2 | slant_apex_bend_power_z | 73 | -0.114 | -0.091 | -0.227 | 0.053 | -0.240 | 0.041 | -0.192 | -0.220 | 0.145 |
| sep_oe_v2 | slant_apex_ac_z | 73 | -0.088 | -0.066 | -0.183 | 0.121 | -0.205 | 0.082 | -0.149 | -0.240 | 0.210 |
| sep_oe_v2 | dagger_apex_turn_radius_z | 73 | -0.096 | -0.052 | -0.174 | 0.142 | -0.185 | 0.118 | -0.042 | -0.053 | -0.218 |
| sep_oe_v2 | speed_drop_pct | 73 | 0.074 | 0.071 | 0.101 | 0.394 | 0.170 | 0.150 | 0.265 | -0.206 | 0.125 |
| sep_oe_v2 | dagger_min_break_speed_z | 73 | -0.078 | -0.036 | -0.148 | 0.210 | -0.149 | 0.207 | -0.127 | 0.011 | -0.095 |
| sep_oe_v2 | slant_apex_turn_radius_z | 73 | -0.112 | -0.085 | -0.158 | 0.181 | -0.148 | 0.212 | -0.089 | 0.024 | -0.279 |
| sep_oe_v2 | speed_apex_ac_z | 73 | -0.089 | -0.004 | -0.148 | 0.212 | -0.148 | 0.213 | -0.198 | -0.034 | 0.013 |
| sep_oe_v2 | dagger_apex_bend_power_z | 73 | -0.047 | -0.015 | -0.158 | 0.183 | -0.144 | 0.224 | -0.183 | 0.041 | 0.104 |
| sep_oe_v2 | comeback_min_break_speed_z | 65 | -0.072 | -0.107 | -0.146 | 0.247 | -0.137 | 0.275 | -0.454 | 0.069 | 0.439 |
| sep_oe_v2 | curl_min_break_speed_z | 69 | 0.109 | 0.093 | 0.134 | 0.273 | 0.123 | 0.313 | 0.290 | 0.073 | 0.058 |
| sep_oe_v2 | curl_peak_decel_z | 69 | -0.060 | -0.057 | -0.130 | 0.288 | -0.121 | 0.324 | -0.225 | -0.101 | 0.098 |
| sep_oe_v2 | speed_apex_turn_radius_z | 73 | 0.135 | 0.039 | 0.078 | 0.510 | 0.091 | 0.442 | 0.132 | 0.170 | 0.111 |
| sep_oe_v2 | slant_peak_decel_z | 73 | -0.068 | -0.084 | -0.090 | 0.451 | -0.089 | 0.452 | 0.000 | -0.216 | -0.018 |
| sep_oe_v2 | curl_apex_ac_z | 69 | -0.048 | -0.154 | -0.069 | 0.573 | -0.083 | 0.499 | 0.002 | -0.300 | 0.233 |
| sep_oe_v2 | speed_peak_decel_z | 73 | -0.068 | -0.028 | -0.042 | 0.723 | -0.061 | 0.608 | 0.008 | -0.161 | -0.067 |
| sep_oe_v2 | speed_apex_bend_power_z | 73 | 0.040 | 0.057 | -0.065 | 0.583 | -0.058 | 0.623 | -0.146 | 0.199 | 0.102 |
| sep_oe_v2 | curl_apex_bend_power_z | 69 | 0.058 | 0.033 | 0.062 | 0.613 | 0.050 | 0.681 | 0.263 | -0.110 | 0.098 |
| sep_oe_v2 | dagger_peak_decel_z | 73 | -0.016 | -0.067 | 0.046 | 0.700 | 0.041 | 0.728 | 0.119 | -0.234 | -0.004 |
| sep_oe_v2 | speed_drop_pct_z | 73 | -0.068 | -0.004 | 0.021 | 0.857 | 0.034 | 0.773 | 0.346 | -0.298 | -0.406 |
| sep_oe_v2 | speed_min_break_speed_z | 73 | 0.096 | 0.094 | 0.015 | 0.898 | 0.033 | 0.784 | -0.080 | 0.286 | 0.092 |
| sep_oe_v2 | dagger_apex_ac_z | 73 | 0.032 | 0.010 | 0.005 | 0.964 | 0.030 | 0.801 | -0.141 | 0.071 | 0.300 |
| sep_oe_v2 | comeback_apex_turn_radius_z | 65 | -0.068 | -0.134 | -0.028 | 0.823 | -0.015 | 0.904 | -0.297 | 0.088 | 0.176 |
| sep_oe_v2 | comeback_peak_decel_z | 65 | 0.061 | 0.067 | -0.004 | 0.975 | 0.007 | 0.955 | 0.434 | -0.057 | -0.258 |
| tprr_oe | comeback_apex_ac_z | 65 | 0.293 | 0.224 | 0.338 | 0.006 | 0.331 | 0.007 | 0.545 | -0.018 | 0.202 |
| tprr_oe | curl_min_break_speed_z | 69 | -0.216 | -0.223 | -0.246 | 0.042 | -0.217 | 0.074 | -0.224 | -0.260 | -0.292 |
| tprr_oe | slant_min_break_speed_z | 73 | -0.209 | -0.206 | -0.190 | 0.108 | -0.212 | 0.071 | -0.151 | -0.201 | -0.396 |
| tprr_oe | curl_apex_bend_power_z | 69 | -0.180 | -0.134 | -0.199 | 0.101 | -0.173 | 0.155 | -0.102 | -0.149 | -0.450 |
| tprr_oe | comeback_apex_turn_radius_z | 65 | -0.089 | -0.103 | -0.112 | 0.373 | -0.150 | 0.232 | 0.062 | -0.120 | -0.552 |
| tprr_oe | slant_apex_turn_radius_z | 73 | -0.139 | -0.120 | -0.115 | 0.333 | -0.149 | 0.210 | -0.106 | 0.010 | -0.459 |
| tprr_oe | comeback_apex_bend_power_z | 65 | 0.166 | 0.100 | 0.170 | 0.176 | 0.148 | 0.240 | 0.463 | -0.185 | 0.085 |
| tprr_oe | curl_apex_turn_radius_z | 69 | -0.159 | -0.161 | -0.152 | 0.212 | -0.142 | 0.245 | -0.054 | -0.243 | -0.249 |
| tprr_oe | slant_apex_bend_power_z | 73 | -0.151 | -0.139 | -0.148 | 0.212 | -0.137 | 0.246 | -0.116 | -0.256 | -0.099 |
| tprr_oe | speed_peak_decel_z | 73 | 0.049 | 0.100 | 0.040 | 0.737 | 0.115 | 0.333 | -0.205 | 0.318 | 0.151 |
| tprr_oe | curl_peak_decel_z | 69 | 0.083 | 0.155 | 0.132 | 0.280 | 0.102 | 0.404 | 0.206 | 0.150 | -0.081 |
| tprr_oe | slant_peak_decel_z | 73 | 0.095 | -0.019 | 0.087 | 0.466 | 0.086 | 0.468 | 0.043 | 0.079 | 0.279 |
| tprr_oe | comeback_peak_decel_z | 65 | -0.075 | -0.073 | -0.046 | 0.719 | -0.075 | 0.550 | -0.113 | 0.092 | -0.345 |
| tprr_oe | comeback_min_break_speed_z | 65 | 0.059 | 0.036 | 0.085 | 0.499 | 0.069 | 0.584 | 0.267 | -0.197 | 0.112 |
| tprr_oe | curl_apex_ac_z | 69 | -0.103 | -0.117 | -0.094 | 0.445 | -0.069 | 0.574 | -0.068 | 0.127 | -0.646 |
| tprr_oe | dagger_apex_ac_z | 73 | 0.108 | 0.107 | 0.110 | 0.355 | 0.057 | 0.631 | 0.304 | 0.028 | -0.245 |
| tprr_oe | dagger_min_break_speed_z | 73 | 0.048 | 0.010 | 0.049 | 0.679 | 0.055 | 0.644 | 0.392 | -0.364 | -0.188 |
| tprr_oe | speed_apex_ac_z | 73 | 0.079 | 0.057 | 0.060 | 0.617 | 0.053 | 0.658 | 0.159 | -0.143 | 0.386 |
| tprr_oe | speed_apex_bend_power_z | 73 | 0.092 | 0.084 | 0.108 | 0.363 | 0.050 | 0.673 | 0.289 | -0.047 | -0.101 |
| tprr_oe | slant_apex_ac_z | 73 | -0.074 | -0.068 | -0.084 | 0.482 | -0.043 | 0.715 | -0.063 | -0.282 | 0.265 |
| tprr_oe | speed_drop_pct | 73 | 0.063 | 0.115 | 0.052 | 0.661 | 0.040 | 0.737 | 0.067 | 0.264 | -0.017 |
| tprr_oe | dagger_apex_turn_radius_z | 73 | -0.068 | -0.096 | -0.061 | 0.605 | -0.030 | 0.801 | 0.094 | -0.323 | -0.035 |
| tprr_oe | speed_drop_pct_z | 73 | 0.064 | 0.139 | 0.048 | 0.684 | 0.025 | 0.833 | -0.110 | 0.256 | 0.070 |
| tprr_oe | dagger_peak_decel_z | 73 | -0.036 | 0.041 | -0.039 | 0.743 | -0.024 | 0.842 | -0.320 | 0.427 | -0.056 |
| tprr_oe | speed_min_break_speed_z | 73 | 0.066 | -0.002 | 0.094 | 0.431 | 0.020 | 0.866 | 0.303 | -0.093 | -0.132 |
| tprr_oe | dagger_apex_bend_power_z | 73 | 0.006 | -0.030 | 0.015 | 0.899 | -0.020 | 0.869 | 0.462 | -0.488 | -0.339 |
| tprr_oe | speed_apex_turn_radius_z | 73 | 0.007 | -0.014 | 0.044 | 0.714 | -0.004 | 0.972 | 0.113 | -0.009 | -0.206 |

## 5. Combine -> Game 4-Phase Kinematic Translation (Controlling for Weight, Height, Slot Rate, Draft Year)
| combine_feature | game_feature | n | pearson_r | spearman_r | partial_full_r | partial_full_p |
| --- | --- | --- | --- | --- | --- | --- |
| release_1s_dist_z | g_release_1s_dist | 73 | -0.241 | -0.192 | -0.164 | 0.165 |
| stem_entry_speed_z | g_stem_speed | 73 | 0.102 | 0.093 | -0.021 | 0.859 |
| peak_decel_z | g_peak_decel | 73 | -0.074 | -0.112 | -0.043 | 0.718 |
| min_break_speed_z | g_min_break_speed | 73 | 0.016 | -0.022 | -0.050 | 0.672 |
| speed_drop_pct_z | g_speed_drop_pct | 73 | -0.041 | -0.109 | -0.047 | 0.694 |
| apex_ac_z | g_apex_ac | 73 | 0.310 | 0.339 | 0.260 | 0.026 |
| apex_bend_power_z | g_apex_bend_power | 73 | 0.234 | 0.206 | 0.202 | 0.087 |
| apex_turn_radius_z | g_apex_turn_radius | 73 | 0.200 | 0.278 | 0.160 | 0.176 |
| cut_crispness_ratio_z | g_cut_crispness_ratio | 73 | 0.054 | 0.072 | 0.088 | 0.460 |
| exit_1s_dist_z | g_exit_1s_dist | 73 | -0.088 | -0.042 | -0.122 | 0.302 |
| exit_peak_accel_z | g_exit_peak_accel | 73 | -0.062 | -0.042 | -0.093 | 0.436 |
| apex_ac | g_apex_ac | 73 | 0.282 | 0.263 | 0.271 | 0.020 |
| apex_bend_power | g_apex_bend_power | 73 | 0.046 | 0.057 | 0.132 | 0.267 |
| f40_peak_speed | g_stem_speed | 65 | 0.464 | 0.460 | 0.397 | 0.001 |
| forty | g_stem_speed | 67 | -0.405 | -0.379 | -0.350 | 0.004 |

## 6. Real-Player Sanity Audit (`>=50` Routes, Ranked by `apex_bend_power_z`)
**Highest `apex_bend_power_z` (Top 12):**
| display_name | draft_year | draft_overall_pick | combine_height | combine_weight | forty | three_cone | n_routes | slot_rate | apex_bend_power_z | apex_ac_z | peak_decel_z | sep_oe_v2 | tprr_oe | yprr |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Puka Nacua | 2023 | 177.000 | 73.625 | 201 |  |  | 1287 | 0.893 | 0.921 | 1.019 | -0.389 | -0.350 | 0.132 | 3.256 |
| Jacob Cowing | 2024 | 135.000 | 68.375 | 168 | 4.380 | 7.020 | 62 | 0.935 | 0.851 | 0.649 | -0.261 | -0.222 | -0.076 | 1.290 |
| Roman Wilson | 2024 | 84.000 | 70.750 | 185 | 4.390 |  | 149 | 0.644 | 0.836 | -0.262 | -0.241 | 0.218 | -0.052 | 1.114 |
| Ja'Lynn Polk | 2024 | 37.000 | 73.375 | 203 | 4.520 |  | 237 | 0.624 | 0.739 | 0.810 | -0.157 | -0.207 | -0.036 | 0.367 |
| Michael Wilson | 2023 | 94.000 | 73.875 | 213 | 4.580 |  | 1482 | 0.822 | 0.719 | 0.222 | -0.729 | 0.018 | -0.002 | 1.427 |
| Demario Douglas | 2023 | 210.000 | 68.250 | 179 | 4.440 |  | 970 | 0.951 | 0.678 | 0.179 | 0.255 | 0.186 | 0.007 | 1.679 |
| Jamari Thrash | 2024 | 156.000 | 71.750 | 188 | 4.460 | 7.160 | 218 | 0.844 | 0.676 | 0.315 | -0.100 | -0.095 | -0.071 | 0.592 |
| Kyle Williams | 2025 | 69.000 | 70.625 | 190 | 4.400 |  | 171 | 0.535 | 0.672 | -0.073 | -1.069 | 0.194 | -0.041 | 1.222 |
| Tyler Scott | 2023 | 133.000 | 69.875 | 177 | 4.440 |  | 240 | 0.746 | 0.661 | 0.043 | -0.398 | 0.098 | -0.025 | 0.721 |
| Jayden Reed | 2023 | 50.000 | 70.875 | 187 | 4.450 |  | 850 | 0.978 | 0.654 | 0.213 | -0.160 | 0.033 | 0.021 | 2.185 |
| Pat Bryant | 2025 | 74.000 | 74.250 | 204 | 4.610 |  | 282 | 0.890 | 0.645 | 0.649 | -0.083 | -0.000 | -0.006 | 1.340 |
| Tez Johnson | 2025 | 235.000 | 69.875 | 154 | 4.510 | 6.650 | 282 | 0.943 | 0.622 | 0.365 | -0.369 | 0.355 | -0.030 | 1.142 |

**Lowest `apex_bend_power_z` (Bottom 12):**
| display_name | draft_year | draft_overall_pick | combine_height | combine_weight | forty | three_cone | n_routes | slot_rate | apex_bend_power_z | apex_ac_z | peak_decel_z | sep_oe_v2 | tprr_oe | yprr |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Johnny Wilson | 2024 | 185.000 | 78.375 | 231 | 4.520 |  | 138 | 0.681 | -1.417 | 0.407 | 1.371 | -0.324 | -0.061 | 0.275 |
| Jake Bobo | 2023 |  | 76.000 | 206 |  |  | 306 | 0.712 | -1.094 | -0.740 | 0.008 | 0.029 | -0.037 | 1.056 |
| Xavier Hutchinson | 2023 | 205.000 | 73.875 | 203 | 4.530 | 6.910 | 796 | 0.838 | -0.764 | -0.224 | 0.484 | -0.007 | -0.047 | 0.798 |
| Jalin Hyatt | 2023 | 73.000 | 72.125 | 176 | 4.400 |  | 679 | 0.568 | -0.747 | -0.845 | 0.030 | 0.165 | -0.054 | 0.692 |
| Derius Davis | 2023 | 125.000 | 68.375 | 165 | 4.360 |  | 190 | 0.847 | -0.660 | -0.293 | 0.205 | 0.833 | -0.055 | 0.989 |
| Tank Dell | 2023 | 69.000 | 68.375 | 165 | 4.490 |  | 732 | 0.837 | -0.637 | -0.062 | 0.781 | 0.168 | 0.035 | 1.880 |
| Bub Means | 2024 | 170.000 | 73.000 | 212 | 4.430 |  | 89 | 0.955 | -0.535 | -0.684 | 0.101 | -0.005 | 0.004 | 1.326 |
| Luther Burden | 2025 | 39.000 | 72.000 | 206 | 4.410 |  | 233 | 0.939 | -0.519 | 0.084 | 0.001 | 0.008 | 0.048 | 2.798 |
| A.T. Perry | 2023 | 195.000 | 75.500 | 198 | 4.470 |  | 192 | 0.639 | -0.519 | -1.291 | -0.310 | 0.007 | -0.065 | 1.281 |
| Devaughn Vele | 2024 | 235.000 | 76.000 | 203 | 4.470 |  | 511 | 0.898 | -0.508 | 0.076 | 0.426 | 0.217 | 0.012 | 1.503 |
| Konata Mumpfield | 2025 | 242.000 | 71.375 | 186 | 4.590 |  | 168 | 0.863 | -0.488 | -0.021 | 0.733 | -0.175 | -0.032 | 0.548 |
| Mitch Tinsley | 2023 |  | 72.000 | 199 | 4.600 |  | 136 | 0.750 | -0.453 | 0.278 | 0.356 | 0.127 | 0.006 | 0.853 |

## 7. Strict Out-of-Sample Validation (`5x10_RepeatedKFold` & `LODO_CV`)
| cv_scheme | n_players | target | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5x10_RepeatedKFold | 65 | sep_oe_v2 | M0_Anthro_Slot_Yr | 0.0167 | 0.2024 | 0.2090 | 0.0000 |
| 5x10_RepeatedKFold | 65 | sep_oe_v2 | M1_Stopwatch_NGS | -0.0078 | 0.2049 | 0.1530 | 0.0001 |
| 5x10_RepeatedKFold | 65 | sep_oe_v2 | M1b_Tracked_40 | 0.0021 | 0.2039 | 0.1618 | 0.0000 |
| 5x10_RepeatedKFold | 65 | sep_oe_v2 | M2_Add_Draft | -0.0067 | 0.2048 | 0.1493 | 0.0001 |
| 5x10_RepeatedKFold | 65 | sep_oe_v2 | M3_Route_Kinematics_Over_SW | -0.0370 | 0.2079 | 0.1272 | 0.0012 |
| 5x10_RepeatedKFold | 65 | sep_oe_v2 | M4_Route_Kinematics_Over_Draft | -0.0378 | 0.2079 | 0.1178 | 0.0026 |
| LODO_CV | 65 | sep_oe_v2 | M0_Anthro_Slot_Yr | 0.1229 | 0.1912 | 0.3522 | 0.0040 |
| LODO_CV | 65 | sep_oe_v2 | M1_Stopwatch_NGS | 0.0707 | 0.1968 | 0.2675 | 0.0312 |
| LODO_CV | 65 | sep_oe_v2 | M1b_Tracked_40 | 0.0726 | 0.1966 | 0.2730 | 0.0278 |
| LODO_CV | 65 | sep_oe_v2 | M2_Add_Draft | 0.0881 | 0.1949 | 0.3003 | 0.0151 |
| LODO_CV | 65 | sep_oe_v2 | M3_Route_Kinematics_Over_SW | 0.0651 | 0.1974 | 0.2623 | 0.0348 |
| LODO_CV | 65 | sep_oe_v2 | M4_Route_Kinematics_Over_Draft | 0.0739 | 0.1964 | 0.2800 | 0.0239 |
| 5x10_RepeatedKFold | 65 | sep_oe_v2_eb | M0_Anthro_Slot_Yr | 0.0654 | 0.1527 | 0.2901 | 0.0000 |
| 5x10_RepeatedKFold | 65 | sep_oe_v2_eb | M1_Stopwatch_NGS | 0.0367 | 0.1551 | 0.2454 | 0.0000 |
| 5x10_RepeatedKFold | 65 | sep_oe_v2_eb | M1b_Tracked_40 | 0.0449 | 0.1544 | 0.2570 | 0.0000 |
| 5x10_RepeatedKFold | 65 | sep_oe_v2_eb | M2_Add_Draft | 0.0439 | 0.1545 | 0.2520 | 0.0000 |
| 5x10_RepeatedKFold | 65 | sep_oe_v2_eb | M3_Route_Kinematics_Over_SW | 0.0197 | 0.1564 | 0.2334 | 0.0000 |
| 5x10_RepeatedKFold | 65 | sep_oe_v2_eb | M4_Route_Kinematics_Over_Draft | 0.0230 | 0.1562 | 0.2344 | 0.0000 |
| LODO_CV | 65 | sep_oe_v2_eb | M0_Anthro_Slot_Yr | 0.1631 | 0.1445 | 0.4065 | 0.0008 |
| LODO_CV | 65 | sep_oe_v2_eb | M1_Stopwatch_NGS | 0.1319 | 0.1472 | 0.3641 | 0.0029 |
| LODO_CV | 65 | sep_oe_v2_eb | M1b_Tracked_40 | 0.1046 | 0.1495 | 0.3274 | 0.0078 |
| LODO_CV | 65 | sep_oe_v2_eb | M2_Add_Draft | 0.1409 | 0.1464 | 0.3776 | 0.0019 |
| LODO_CV | 65 | sep_oe_v2_eb | M3_Route_Kinematics_Over_SW | 0.1745 | 0.1436 | 0.4255 | 0.0004 |
| LODO_CV | 65 | sep_oe_v2_eb | M4_Route_Kinematics_Over_Draft | 0.1502 | 0.1457 | 0.3969 | 0.0011 |
| 5x10_RepeatedKFold | 65 | tprr_oe | M0_Anthro_Slot_Yr | -0.0722 | 0.0415 | -0.0956 | 0.0147 |
| 5x10_RepeatedKFold | 65 | tprr_oe | M1_Stopwatch_NGS | -0.0628 | 0.0413 | -0.2348 | 0.0000 |
| 5x10_RepeatedKFold | 65 | tprr_oe | M1b_Tracked_40 | -0.0589 | 0.0413 | -0.2666 | 0.0000 |
| 5x10_RepeatedKFold | 65 | tprr_oe | M2_Add_Draft | 0.0821 | 0.0384 | 0.3286 | 0.0000 |
| 5x10_RepeatedKFold | 65 | tprr_oe | M3_Route_Kinematics_Over_SW | -0.0534 | 0.0412 | -0.2490 | 0.0000 |
| 5x10_RepeatedKFold | 65 | tprr_oe | M4_Route_Kinematics_Over_Draft | 0.0238 | 0.0396 | 0.2560 | 0.0000 |
| LODO_CV | 65 | tprr_oe | M0_Anthro_Slot_Yr | -0.1734 | 0.0435 | -0.0992 | 0.4316 |
| LODO_CV | 65 | tprr_oe | M1_Stopwatch_NGS | -0.1804 | 0.0436 | -0.1610 | 0.2001 |
| LODO_CV | 65 | tprr_oe | M1b_Tracked_40 | -0.3601 | 0.0468 | -0.1984 | 0.1131 |
| LODO_CV | 65 | tprr_oe | M2_Add_Draft | 0.0399 | 0.0393 | 0.2603 | 0.0363 |
| LODO_CV | 65 | tprr_oe | M3_Route_Kinematics_Over_SW | -0.0465 | 0.0410 | -0.2041 | 0.1030 |
| LODO_CV | 65 | tprr_oe | M4_Route_Kinematics_Over_Draft | 0.0087 | 0.0399 | 0.2055 | 0.1006 |
| 5x10_RepeatedKFold | 65 | yprr | M0_Anthro_Slot_Yr | 0.0043 | 0.5341 | 0.1567 | 0.0001 |
| 5x10_RepeatedKFold | 65 | yprr | M1_Stopwatch_NGS | -0.0002 | 0.5353 | 0.1365 | 0.0005 |
| 5x10_RepeatedKFold | 65 | yprr | M1b_Tracked_40 | -0.0316 | 0.5436 | 0.0364 | 0.3538 |
| 5x10_RepeatedKFold | 65 | yprr | M2_Add_Draft | 0.1512 | 0.4931 | 0.4024 | 0.0000 |
| 5x10_RepeatedKFold | 65 | yprr | M3_Route_Kinematics_Over_SW | -0.0413 | 0.5462 | -0.0037 | 0.9245 |
| 5x10_RepeatedKFold | 65 | yprr | M4_Route_Kinematics_Over_Draft | 0.0817 | 0.5129 | 0.3180 | 0.0000 |
| LODO_CV | 65 | yprr | M0_Anthro_Slot_Yr | 0.0233 | 0.5290 | 0.2128 | 0.0887 |
| LODO_CV | 65 | yprr | M1_Stopwatch_NGS | 0.0127 | 0.5318 | 0.1909 | 0.1276 |
| LODO_CV | 65 | yprr | M1b_Tracked_40 | -0.0156 | 0.5394 | 0.1141 | 0.3654 |
| LODO_CV | 65 | yprr | M2_Add_Draft | 0.1636 | 0.4895 | 0.4140 | 0.0006 |
| LODO_CV | 65 | yprr | M3_Route_Kinematics_Over_SW | -0.0171 | 0.5398 | 0.0876 | 0.4877 |
| LODO_CV | 65 | yprr | M4_Route_Kinematics_Over_Draft | 0.0685 | 0.5166 | 0.3150 | 0.0106 |
