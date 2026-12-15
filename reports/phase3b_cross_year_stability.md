# Phase 3B: Cross-Year Calibration & Stability Comparison (OL vs. WR vs. DB vs. DL)

## 1. Cross-Year Combine Calibration ANOVA (2023 vs. 2024 vs. 2025)
| group | feature | n_total | mean_2023 | mean_2024 | mean_2025 | anova_F | anova_p | severe_drift_p01 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OL | wave_p95_accel | 120 | 5.543 | 5.334 | 4.787 | 39.543 | 0.000 | True |
| OL | wave_mean_speed | 120 | 3.113 | 2.929 | 2.648 | 42.157 | 0.000 | True |
| OL | drop_peak_speed | 120 | 5.749 | 6.012 | 6.059 | 8.745 | 0.000 | True |
| OL | drop_time_to_peak_speed | 120 | 4.167 | 4.323 | 4.201 | 1.957 | 0.146 | False |
| OL | drop_first_1s_dist | 120 | 1.402 | 1.501 | 1.547 | 8.244 | 0.000 | True |
| OL | mirror_p95_ac | 121 | 3.762 | 3.829 | 3.423 | 7.046 | 0.001 | True |
| OL | mirror_mean_speed | 121 | 2.193 | 2.191 | 2.285 | 2.334 | 0.101 | False |
| OL | pull_peak_speed | 119 | 6.923 | 7.058 | 7.132 | 2.407 | 0.095 | False |
| WR | apex_bend_power | 107 | 36.678 | 37.550 | 31.291 | 34.303 | 0.000 | True |
| WR | apex_ac | 107 | 6.750 | 7.023 | 6.447 | 20.237 | 0.000 | True |
| WR | peak_decel | 107 | 2.562 | 2.683 | 3.047 | 6.447 | 0.002 | True |
| WR | apex_turn_radius | 107 | 6.109 | 5.909 | 6.143 | 0.648 | 0.525 | False |
| WR | min_break_speed | 107 | 5.479 | 5.439 | 4.767 | 25.299 | 0.000 | True |
| WR | comeback_apex_bend_power_z | 98 | 0.020 | 0.041 | 0.074 | 0.026 | 0.974 | False |
| WR | curl_apex_turn_radius_z | 103 | -0.142 | 0.007 | 0.000 | 0.332 | 0.718 | False |
| WR | f40_peak_speed | 94 | 11.073 | 11.073 | 11.097 | 0.070 | 0.932 | False |
| DB | db_gaunt_path_drift | 116 | 0.269 | 0.273 | 0.285 | 0.169 | 0.845 | False |
| DB | db_gaunt_speed_cv | 116 | 0.065 | 0.063 | 0.061 | 0.334 | 0.717 | False |
| DB | box_active_duration | 119 | 7.056 | 7.038 | 7.089 | 0.088 | 0.916 | False |
| DB | box_peak_jerk | 119 | 14.085 | 15.245 | 13.602 | 16.948 | 0.000 | True |
| DB | bp45_peak_decel | 119 | 4.153 | 0.144 | 3.743 | 406.176 | 0.000 | True |
| DB | bp45_reaccel | 119 | 2.378 | 1.292 | 2.570 | 14.797 | 0.000 | True |
| DB | bp90_peak_ac | 119 | 5.861 | 5.911 | 5.631 | 2.093 | 0.128 | False |
| DB | w_mean_speed | 118 | 4.021 | 3.997 | 3.976 | 0.442 | 0.644 | False |
| DL | hoop_peak_speed | 109 | 6.400 | 6.276 | 6.194 | 1.781 | 0.173 | False |
| DL | hoop_peak_bend_power | 109 | 23.657 | 24.377 | 23.048 | 1.764 | 0.176 | False |
| DL | hoop_speed_retention_arc | 109 | 0.420 | 0.424 | 0.425 | 0.138 | 0.871 | False |
| DL | hoop_active_duration | 109 | 7.197 | 7.221 | 7.377 | 2.517 | 0.086 | False |
| DL | pr_first_1s_dist | 118 | 2.743 | 2.199 | 1.821 | 50.392 | 0.000 | True |
| DL | pr_peak_ac | 118 | 5.509 | 5.351 | 5.307 | 2.231 | 0.112 | False |
| DL | bag_peak_ac | 112 | 4.434 | 4.329 | 4.320 | 0.688 | 0.505 | False |
| DL | bc_peak_ac | 111 | 5.213 | 6.307 | 5.691 | 25.704 | 0.000 | True |

## 2. Gold-Standard 3-Year Sign-Consistent Combine Tracking Signals (`partial_p < 0.10` & Same Sign in 2023, 2024, 2025)
| group | outcome | feature | is_tracking | n | spearman_r | pearson_r | partial_full_r | partial_full_p | partial_over_draft_ngs_r | partial_over_draft_ngs_p | r_2023 | r_2024 | r_2025 | same_sign_all_3_yrs | optout_3cone_n | optout_3cone_r | optout_3cone_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DB | log_def_snaps_per_season | db_gaunt_path_drift_z | True | 75 | -0.249 | -0.361 | -0.397 | 0.000 | -0.506 | 0.000 | -0.628 | -0.117 | -0.455 | True | 58 | -0.486 | 0.000 |
| WR | sep_oe_v2_eb | comeback_apex_bend_power_z | True | 65 | -0.310 | -0.313 | -0.372 | 0.002 | -0.400 | 0.001 | -0.384 | -0.044 | -0.597 | True | 42 | -0.250 | 0.111 |
| DB | def_epa_oe | db_gaunt_path_drift_z | True | 75 | 0.279 | 0.327 | 0.358 | 0.002 | 0.354 | 0.002 | 0.182 | 0.277 | 0.502 | True | 58 | 0.386 | 0.003 |
| WR | sep_oe_v2 | comeback_apex_bend_power_z | True | 65 | -0.325 | -0.299 | -0.346 | 0.005 | -0.368 | 0.003 | -0.379 | -0.052 | -0.576 | True | 42 | -0.237 | 0.130 |
| DL | log_def_snaps_per_season | hoop_active_duration_z | True | 78 | -0.237 | -0.260 | -0.344 | 0.002 | -0.330 | 0.003 | -0.485 | -0.172 | -0.001 | True | 49 | -0.320 | 0.025 |
| OL | log_off_snaps_per_season | mirror_p95_jerk_z | True | 74 | 0.153 | 0.193 | 0.239 | 0.040 | 0.336 | 0.003 | 0.342 | 0.165 | 0.096 | True | 38 | 0.192 | 0.248 |
| DL | get_off_oe | pr_first_1s_dist_z | True | 85 | 0.205 | 0.246 | 0.296 | 0.006 | 0.271 | 0.012 | 0.103 | 0.461 | 0.229 | True | 54 | 0.505 | 0.000 |
| WR | sep_oe_v2 | curl_apex_turn_radius_z | True | 69 | 0.212 | 0.294 | 0.296 | 0.013 | 0.296 | 0.014 | 0.215 | 0.482 | 0.151 | True | 46 | 0.346 | 0.019 |
| OL | peak_prob_oe_eb | wave_p95_accel_z | True | 74 | -0.341 | -0.278 | -0.282 | 0.015 | -0.285 | 0.014 | -0.179 | -0.362 | -0.301 | True | 38 | -0.273 | 0.098 |
| WR | sep_oe_v2_eb | slant_min_break_speed_z | True | 73 | -0.084 | -0.156 | -0.245 | 0.037 | -0.286 | 0.014 | -0.213 | -0.062 | -0.138 | True | 49 | -0.188 | 0.195 |
| OL | pressure_allowed_oe | drop_time_to_peak_speed_z | True | 73 | 0.126 | 0.321 | 0.298 | 0.011 | 0.283 | 0.015 | 0.062 | 0.358 | 0.469 | True | 37 | 0.423 | 0.009 |
| OL | peak_prob_oe | wave_p95_accel_z | True | 74 | -0.338 | -0.271 | -0.276 | 0.017 | -0.276 | 0.017 | -0.162 | -0.334 | -0.321 | True | 38 | -0.250 | 0.130 |
| WR | sep_oe_v2 | slant_min_break_speed_z | True | 73 | -0.090 | -0.164 | -0.246 | 0.036 | -0.277 | 0.018 | -0.226 | -0.090 | -0.132 | True | 49 | -0.199 | 0.170 |
| OL | pressure_allowed_oe | wave_mean_speed_z | True | 74 | -0.308 | -0.270 | -0.322 | 0.005 | -0.269 | 0.020 | -0.084 | -0.401 | -0.280 | True | 38 | -0.202 | 0.224 |
| WR | yprr | comeback_peak_decel_z | True | 65 | -0.116 | -0.168 | -0.216 | 0.085 | -0.284 | 0.022 | -0.128 | -0.048 | -0.429 | True | 42 | -0.462 | 0.002 |
| DB | log_def_snaps_per_season | bp90_peak_decel_z | True | 76 | 0.286 | 0.275 | 0.282 | 0.013 | 0.260 | 0.023 | 0.293 | 0.418 | 0.120 | True | 59 | 0.304 | 0.019 |
| DB | tackle_oe | db_gaunt_path_drift_z | True | 75 | 0.094 | 0.291 | 0.252 | 0.029 | 0.259 | 0.025 | 0.502 | 0.218 | 0.219 | True | 58 | 0.315 | 0.016 |
| DB | tackle_oe | box_mean_speed_z | True | 76 | 0.237 | 0.289 | 0.264 | 0.021 | 0.255 | 0.026 | 0.126 | 0.486 | 0.122 | True | 59 | 0.272 | 0.037 |
| DL | log_def_snaps_per_season | hoop_peak_omega_z | True | 78 | 0.225 | 0.260 | 0.286 | 0.011 | 0.247 | 0.029 | 0.451 | 0.076 | 0.063 | True | 49 | 0.255 | 0.077 |
| WR | tprr_oe | turn_angle_deg_z | True | 73 | 0.188 | 0.213 | 0.203 | 0.085 | 0.253 | 0.031 | 0.313 | 0.174 | 0.123 | True | 49 | 0.255 | 0.078 |
| DB | log_def_snaps_per_season | w_peak_jerk_z | True | 76 | 0.307 | 0.270 | 0.270 | 0.018 | 0.248 | 0.031 | 0.192 | 0.384 | 0.181 | True | 59 | 0.304 | 0.019 |
| OL | log_off_snaps_per_season | drop_p95_accel_z | True | 73 | 0.192 | 0.160 | 0.218 | 0.064 | 0.247 | 0.035 | 0.053 | 0.232 | 0.197 | True | 37 | 0.367 | 0.025 |
| WR | sep_oe_v2_eb | curl_apex_turn_radius_z | True | 69 | 0.193 | 0.242 | 0.250 | 0.038 | 0.250 | 0.038 | 0.225 | 0.404 | 0.129 | True | 46 | 0.272 | 0.067 |
| DL | pressure_oe_eb | hoop_peak_ac_z | True | 78 | 0.155 | 0.197 | 0.250 | 0.027 | 0.233 | 0.040 | 0.423 | 0.159 | 0.001 | True | 49 | 0.263 | 0.067 |
| DL | pressure_oe_eb | hoop_peak_bend_power_z | True | 78 | 0.178 | 0.185 | 0.227 | 0.046 | 0.229 | 0.044 | 0.324 | 0.142 | 0.090 | True | 49 | 0.216 | 0.136 |
| OL | peak_prob_oe | drop_time_to_peak_speed_z | True | 73 | 0.084 | 0.255 | 0.255 | 0.029 | 0.236 | 0.045 | 0.110 | 0.232 | 0.412 | True | 37 | 0.417 | 0.010 |
| OL | pressure_allowed_oe | drop_peak_decel_z | True | 73 | 0.221 | 0.207 | 0.184 | 0.120 | 0.223 | 0.057 | 0.225 | 0.181 | 0.260 | True | 37 | 0.196 | 0.245 |
| OL | pressure_allowed_oe | wave_p95_accel_z | True | 74 | -0.303 | -0.218 | -0.221 | 0.059 | -0.220 | 0.059 | -0.143 | -0.315 | -0.210 | True | 38 | -0.339 | 0.037 |
| DL | pressure_oe_eb | bag_peak_ac_z | True | 81 | -0.099 | -0.106 | -0.205 | 0.067 | -0.208 | 0.062 | -0.011 | -0.117 | -0.394 | True | 50 | -0.381 | 0.006 |
| OL | peak_prob_oe_eb | drop_peak_speed_z | True | 73 | -0.096 | -0.221 | -0.245 | 0.037 | -0.216 | 0.066 | -0.075 | -0.337 | -0.243 | True | 37 | -0.420 | 0.010 |
| OL | peak_prob_oe_eb | drop_time_to_peak_speed_z | True | 73 | 0.062 | 0.241 | 0.238 | 0.043 | 0.216 | 0.066 | 0.105 | 0.220 | 0.409 | True | 37 | 0.397 | 0.015 |
| WR | sep_oe_v2 | dagger_apex_turn_radius_z | True | 73 | -0.052 | -0.096 | -0.185 | 0.118 | -0.215 | 0.068 | -0.042 | -0.053 | -0.218 | True | 49 | -0.122 | 0.404 |
| OL | peak_prob_oe | drop_peak_speed_z | True | 73 | -0.097 | -0.222 | -0.245 | 0.037 | -0.212 | 0.072 | -0.050 | -0.377 | -0.224 | True | 37 | -0.441 | 0.006 |
| WR | sep_oe_v2_eb | comeback_apex_ac_z | True | 65 | -0.067 | -0.125 | -0.255 | 0.040 | -0.220 | 0.078 | -0.064 | -0.134 | -0.329 | True | 42 | -0.363 | 0.018 |
| DB | tackle_oe | box_peak_jerk_z | True | 76 | 0.198 | 0.204 | 0.195 | 0.091 | 0.203 | 0.078 | 0.258 | 0.205 | 0.183 | True | 59 | 0.228 | 0.083 |
| WR | sep_oe_v2 | comeback_apex_ac_z | True | 65 | -0.096 | -0.135 | -0.251 | 0.044 | -0.219 | 0.079 | -0.034 | -0.205 | -0.322 | True | 42 | -0.403 | 0.008 |
| WR | tprr_oe | apex_turn_radius_z | True | 73 | -0.210 | -0.170 | -0.141 | 0.233 | -0.205 | 0.082 | -0.103 | -0.135 | -0.399 | True | 49 | -0.094 | 0.520 |
| WR | tprr_oe | apex_kappa_z | True | 73 | 0.144 | 0.106 | 0.133 | 0.263 | 0.204 | 0.083 | 0.001 | 0.137 | 0.279 | True | 49 | 0.093 | 0.524 |
| DB | tackle_oe | w_peak_jerk_z | True | 76 | -0.100 | -0.179 | -0.205 | 0.076 | -0.197 | 0.088 | -0.202 | -0.242 | -0.093 | True | 59 | -0.250 | 0.056 |
| WR | tprr_oe | slant_min_break_speed_z | True | 73 | -0.206 | -0.209 | -0.212 | 0.071 | -0.201 | 0.088 | -0.151 | -0.201 | -0.396 | True | 49 | -0.133 | 0.362 |
| WR | yprr | curl_apex_ac_z | True | 69 | -0.148 | -0.234 | -0.196 | 0.107 | -0.203 | 0.094 | -0.102 | -0.114 | -0.663 | True | 46 | -0.138 | 0.362 |
| OL | peak_prob_oe_eb | pull_peak_speed_z | True | 73 | -0.192 | -0.237 | -0.223 | 0.058 | -0.197 | 0.094 | -0.153 | -0.478 | -0.039 | True | 37 | -0.145 | 0.393 |
| OL | peak_prob_oe_eb | wave_peak_decel_z | True | 74 | -0.235 | -0.193 | -0.168 | 0.154 | -0.194 | 0.098 | -0.052 | -0.329 | -0.188 | True | 38 | -0.130 | 0.437 |
| WR | yprr | slant_min_break_speed_z | True | 73 | -0.132 | -0.168 | -0.199 | 0.092 | -0.190 | 0.108 | -0.192 | -0.125 | -0.191 | True | 49 | -0.112 | 0.445 |
| OL | peak_prob_oe | pull_peak_speed_z | True | 73 | -0.174 | -0.228 | -0.216 | 0.067 | -0.185 | 0.118 | -0.143 | -0.462 | -0.047 | True | 37 | -0.142 | 0.403 |
| WR | tprr_oe | curl_min_break_speed_z | True | 69 | -0.223 | -0.216 | -0.217 | 0.074 | -0.185 | 0.128 | -0.224 | -0.260 | -0.292 | True | 46 | -0.125 | 0.408 |
| DL | pressure_oe_eb | bag_active_duration_z | True | 81 | -0.223 | -0.173 | -0.200 | 0.074 | -0.166 | 0.140 | -0.187 | -0.104 | -0.483 | True | 50 | -0.117 | 0.418 |
| WR | yprr | slant_apex_bend_power_z | True | 73 | -0.145 | -0.181 | -0.196 | 0.097 | -0.172 | 0.146 | -0.222 | -0.249 | -0.056 | True | 49 | -0.169 | 0.247 |
| OL | pressure_allowed_oe | pull_first_1s_dist_z | True | 73 | -0.240 | -0.177 | -0.200 | 0.089 | -0.169 | 0.154 | -0.283 | -0.265 | -0.043 | True | 37 | -0.173 | 0.305 |
| DB | log_def_snaps_per_season | db_pool_peak_jerk_z | True | 76 | 0.263 | 0.207 | 0.215 | 0.062 | 0.164 | 0.157 | 0.270 | 0.244 | 0.068 | True | 59 | 0.196 | 0.137 |
| DL | log_def_snaps_per_season | pr_peak_speed_z | True | 85 | 0.203 | 0.229 | 0.297 | 0.006 | 0.155 | 0.158 | 0.287 | 0.186 | 0.192 | True | 54 | 0.320 | 0.018 |
| DB | log_def_snaps_per_season | bp90_peak_ac_z | True | 76 | 0.211 | 0.178 | 0.205 | 0.076 | 0.154 | 0.183 | 0.086 | 0.305 | 0.157 | True | 59 | 0.169 | 0.202 |
| DL | pressure_oe_eb | pr_peak_speed_z | True | 85 | 0.137 | 0.175 | 0.233 | 0.032 | 0.123 | 0.262 | 0.187 | 0.216 | 0.059 | True | 54 | 0.203 | 0.140 |
| OL | pressure_allowed_oe | mirror_speed_std_to_mean_z | True | 74 | -0.106 | -0.165 | -0.204 | 0.081 | -0.131 | 0.267 | -0.340 | -0.143 | -0.127 | True | 38 | -0.332 | 0.042 |
| DB | log_def_snaps_per_season | bp90_peak_jerk_z | True | 76 | 0.176 | 0.179 | 0.192 | 0.096 | 0.080 | 0.493 | 0.122 | 0.272 | 0.159 | True | 59 | 0.086 | 0.516 |

## 3. Top 8 Z-Scored Combine Tracking Signals per Position Group
| group | outcome | feature | is_tracking | n | spearman_r | pearson_r | partial_full_r | partial_full_p | partial_over_draft_ngs_r | partial_over_draft_ngs_p | r_2023 | r_2024 | r_2025 | same_sign_all_3_yrs | optout_3cone_n | optout_3cone_r | optout_3cone_p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DB | log_def_snaps_per_season | db_gaunt_path_drift_z | True | 75 | -0.249 | -0.361 | -0.397 | 0.000 | -0.506 | 0.000 | -0.628 | -0.117 | -0.455 | True | 58 | -0.486 | 0.000 |
| DB | def_epa_oe | db_gaunt_path_drift_z | True | 75 | 0.279 | 0.327 | 0.358 | 0.002 | 0.354 | 0.002 | 0.182 | 0.277 | 0.502 | True | 58 | 0.386 | 0.003 |
| DB | log_def_snaps_per_season | bp90_peak_decel_z | True | 76 | 0.286 | 0.275 | 0.282 | 0.013 | 0.260 | 0.023 | 0.293 | 0.418 | 0.120 | True | 59 | 0.304 | 0.019 |
| DB | log_def_snaps_per_season | w_peak_jerk_z | True | 76 | 0.307 | 0.270 | 0.270 | 0.018 | 0.248 | 0.031 | 0.192 | 0.384 | 0.181 | True | 59 | 0.304 | 0.019 |
| DB | tackle_oe | box_mean_speed_z | True | 76 | 0.237 | 0.289 | 0.264 | 0.021 | 0.255 | 0.026 | 0.126 | 0.486 | 0.122 | True | 59 | 0.272 | 0.037 |
| DB | log_def_snaps_per_season | bp90_active_duration_z | True | 76 | 0.186 | 0.234 | 0.258 | 0.025 | 0.233 | 0.043 | 0.378 | 0.340 | -0.017 | False | 59 | 0.181 | 0.169 |
| DB | tackle_oe | db_gaunt_path_drift_z | True | 75 | 0.094 | 0.291 | 0.252 | 0.029 | 0.259 | 0.025 | 0.502 | 0.218 | 0.219 | True | 58 | 0.315 | 0.016 |
| DB | tackle_oe | box_active_duration_z | True | 76 | 0.118 | 0.198 | 0.245 | 0.033 | 0.232 | 0.043 | -0.126 | 0.411 | 0.137 | False | 59 | 0.149 | 0.261 |
| DL | log_def_snaps_per_season | hoop_active_duration_z | True | 78 | -0.237 | -0.260 | -0.344 | 0.002 | -0.330 | 0.003 | -0.485 | -0.172 | -0.001 | True | 49 | -0.320 | 0.025 |
| DL | log_def_snaps_per_season | pr_peak_speed_z | True | 85 | 0.203 | 0.229 | 0.297 | 0.006 | 0.155 | 0.158 | 0.287 | 0.186 | 0.192 | True | 54 | 0.320 | 0.018 |
| DL | get_off_oe | pr_first_1s_dist_z | True | 85 | 0.205 | 0.246 | 0.296 | 0.006 | 0.271 | 0.012 | 0.103 | 0.461 | 0.229 | True | 54 | 0.505 | 0.000 |
| DL | pressure_oe_eb | hoop_active_duration_z | True | 78 | -0.163 | -0.169 | -0.294 | 0.009 | -0.254 | 0.025 | -0.529 | -0.127 | 0.212 | False | 49 | -0.280 | 0.052 |
| DL | log_def_snaps_per_season | hoop_peak_omega_z | True | 78 | 0.225 | 0.260 | 0.286 | 0.011 | 0.247 | 0.029 | 0.451 | 0.076 | 0.063 | True | 49 | 0.255 | 0.077 |
| DL | pressure_oe_eb | hoop_peak_ac_z | True | 78 | 0.155 | 0.197 | 0.250 | 0.027 | 0.233 | 0.040 | 0.423 | 0.159 | 0.001 | True | 49 | 0.263 | 0.067 |
| DL | pressure_oe_eb | pr_peak_speed_z | True | 85 | 0.137 | 0.175 | 0.233 | 0.032 | 0.123 | 0.262 | 0.187 | 0.216 | 0.059 | True | 54 | 0.203 | 0.140 |
| DL | pressure_oe_eb | hoop_peak_bend_power_z | True | 78 | 0.178 | 0.185 | 0.227 | 0.046 | 0.229 | 0.044 | 0.324 | 0.142 | 0.090 | True | 49 | 0.216 | 0.136 |
| OL | pressure_allowed_oe | wave_mean_speed_z | True | 74 | -0.308 | -0.270 | -0.322 | 0.005 | -0.269 | 0.020 | -0.084 | -0.401 | -0.280 | True | 38 | -0.202 | 0.224 |
| OL | pressure_allowed_oe | drop_time_to_peak_speed_z | True | 73 | 0.126 | 0.321 | 0.298 | 0.011 | 0.283 | 0.015 | 0.062 | 0.358 | 0.469 | True | 37 | 0.423 | 0.009 |
| OL | peak_prob_oe_eb | wave_p95_accel_z | True | 74 | -0.341 | -0.278 | -0.282 | 0.015 | -0.285 | 0.014 | -0.179 | -0.362 | -0.301 | True | 38 | -0.273 | 0.098 |
| OL | peak_prob_oe | wave_p95_accel_z | True | 74 | -0.338 | -0.271 | -0.276 | 0.017 | -0.276 | 0.017 | -0.162 | -0.334 | -0.321 | True | 38 | -0.250 | 0.130 |
| OL | pressure_allowed_oe | drop_peak_speed_z | True | 73 | -0.090 | -0.251 | -0.271 | 0.020 | -0.256 | 0.029 | 0.015 | -0.294 | -0.430 | False | 37 | -0.527 | 0.001 |
| OL | peak_prob_oe | drop_time_to_peak_speed_z | True | 73 | 0.084 | 0.255 | 0.255 | 0.029 | 0.236 | 0.045 | 0.110 | 0.232 | 0.412 | True | 37 | 0.417 | 0.010 |
| OL | peak_prob_oe | drop_peak_speed_z | True | 73 | -0.097 | -0.222 | -0.245 | 0.037 | -0.212 | 0.072 | -0.050 | -0.377 | -0.224 | True | 37 | -0.441 | 0.006 |
| OL | peak_prob_oe_eb | drop_peak_speed_z | True | 73 | -0.096 | -0.221 | -0.245 | 0.037 | -0.216 | 0.066 | -0.075 | -0.337 | -0.243 | True | 37 | -0.420 | 0.010 |
| WR | sep_oe_v2_eb | comeback_apex_bend_power_z | True | 65 | -0.310 | -0.313 | -0.372 | 0.002 | -0.400 | 0.001 | -0.384 | -0.044 | -0.597 | True | 42 | -0.250 | 0.111 |
| WR | sep_oe_v2 | comeback_apex_bend_power_z | True | 65 | -0.325 | -0.299 | -0.346 | 0.005 | -0.368 | 0.003 | -0.379 | -0.052 | -0.576 | True | 42 | -0.237 | 0.130 |
| WR | tprr_oe | comeback_apex_ac_z | True | 65 | 0.224 | 0.293 | 0.331 | 0.007 | 0.265 | 0.033 | 0.545 | -0.018 | 0.202 | False | 42 | 0.367 | 0.017 |
| WR | sep_oe_v2_eb | apex_bend_power_z | True | 73 | -0.125 | -0.120 | -0.306 | 0.008 | -0.284 | 0.015 | -0.363 | -0.016 | 0.254 | False | 49 | -0.303 | 0.034 |
| WR | sep_oe_v2 | apex_bend_power_z | True | 73 | -0.138 | -0.122 | -0.297 | 0.011 | -0.278 | 0.017 | -0.373 | -0.021 | 0.255 | False | 49 | -0.265 | 0.066 |
| WR | sep_oe_v2 | curl_apex_turn_radius_z | True | 69 | 0.212 | 0.294 | 0.296 | 0.013 | 0.296 | 0.014 | 0.215 | 0.482 | 0.151 | True | 46 | 0.346 | 0.019 |
| WR | sep_oe_v2_eb | comeback_apex_ac_z | True | 65 | -0.067 | -0.125 | -0.255 | 0.040 | -0.220 | 0.078 | -0.064 | -0.134 | -0.329 | True | 42 | -0.363 | 0.018 |
| WR | sep_oe_v2 | comeback_apex_ac_z | True | 65 | -0.096 | -0.135 | -0.251 | 0.044 | -0.219 | 0.079 | -0.034 | -0.205 | -0.322 | True | 42 | -0.403 | 0.008 |

## 4. Exact Nested OLS F-Tests (Incremental Value Over Draft Capital + NGS + Weight/Height/Year [+ Forty])
| group | spec | outcome | n | r2_reduced | r2_full | delta_r2 | adj_r2_reduced | adj_r2_full | F_inc | p_inc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OL | wave_p95_accel_z + drop_peak_speed_z (all w/o forty) | peak_prob_oe | 73 | 0.2382 | 0.3264 | 0.0882 | 0.1562 | 0.2302 | 4.1230 | 0.0208 |
| OL | wave_p95_accel_z + drop_peak_speed_z (+forty) | peak_prob_oe | 59 | 0.2458 | 0.3278 | 0.0820 | 0.1251 | 0.1877 | 2.9270 | 0.0632 |
| OL | wave_p95_accel_z alone (all w/o forty) | peak_prob_oe | 74 | 0.2033 | 0.2639 | 0.0606 | 0.1188 | 0.1733 | 5.3490 | 0.0239 |
| OL | wave_p95_accel_z alone (+forty) | peak_prob_oe | 60 | 0.1876 | 0.2774 | 0.0898 | 0.0602 | 0.1473 | 6.2150 | 0.0160 |
| OL | wave_p95_accel_z + drop_peak_speed_z (all w/o forty) | pressure_allowed_oe | 73 | 0.2739 | 0.3564 | 0.0825 | 0.1957 | 0.2645 | 4.0390 | 0.0224 |
| OL | wave_p95_accel_z + drop_peak_speed_z (+forty) | pressure_allowed_oe | 59 | 0.2899 | 0.3701 | 0.0803 | 0.1762 | 0.2389 | 3.0590 | 0.0562 |
| WR | comeback_bend_z + curl_radius_z (all w/o forty) | sep_oe_v2 | 65 | 0.2519 | 0.4427 | 0.1907 | 0.1601 | 0.3515 | 9.4100 | 0.0003 |
| WR | comeback_bend_z + curl_radius_z (+forty) | sep_oe_v2 | 60 | 0.2197 | 0.4017 | 0.1821 | 0.0973 | 0.2796 | 7.4550 | 0.0015 |
| WR | comeback_bend_z + curl_radius_z (all w/o forty) | sep_oe_v2_eb | 65 | 0.2873 | 0.4651 | 0.1777 | 0.1998 | 0.3775 | 9.1370 | 0.0004 |
| WR | comeback_bend_z + curl_radius_z (+forty) | sep_oe_v2_eb | 60 | 0.2692 | 0.4267 | 0.1575 | 0.1545 | 0.3097 | 6.7310 | 0.0026 |
| WR | comeback_apex_ac_z alone (all w/o forty) | tprr_oe | 65 | 0.2325 | 0.2863 | 0.0538 | 0.1382 | 0.1844 | 4.2250 | 0.0445 |
| WR | comeback_apex_ac_z alone (+forty) | tprr_oe | 60 | 0.2715 | 0.2969 | 0.0254 | 0.1573 | 0.1704 | 1.8040 | 0.1852 |
| DB | db_gaunt_drift_z + box_dur_z (all w/o forty) | log_def_snaps_per_season | 75 | 0.4027 | 0.5645 | 0.1618 | 0.3403 | 0.5042 | 12.0750 | 0.0000 |
| DB | db_gaunt_drift_z + box_dur_z (+forty) | log_def_snaps_per_season | 65 | 0.4172 | 0.5985 | 0.1813 | 0.3340 | 0.5242 | 12.1950 | 0.0000 |
| DB | db_gaunt_drift_z alone (all w/o forty) | def_epa_oe | 75 | 0.0839 | 0.1984 | 0.1146 | -0.0118 | 0.1013 | 9.4340 | 0.0031 |
| DB | db_gaunt_drift_z alone (+forty) | def_epa_oe | 65 | 0.1464 | 0.2748 | 0.1283 | 0.0245 | 0.1561 | 9.7330 | 0.0029 |
| DL | hoop_peak_speed_z + hoop_dur_z (all w/o forty) | pressure_oe_eb | 78 | 0.2688 | 0.3175 | 0.0487 | 0.1957 | 0.2272 | 2.4270 | 0.0959 |
| DL | hoop_peak_speed_z + hoop_dur_z (+forty) | pressure_oe_eb | 63 | 0.3226 | 0.3831 | 0.0605 | 0.2222 | 0.2645 | 2.5520 | 0.0876 |
| DL | hoop_peak_speed_z + hoop_dur_z (all w/o forty) | get_off_oe | 78 | 0.1008 | 0.1080 | 0.0071 | 0.0109 | -0.0101 | 0.2710 | 0.7631 |
| DL | hoop_peak_speed_z + hoop_dur_z (+forty) | get_off_oe | 63 | 0.1027 | 0.1101 | 0.0074 | -0.0302 | -0.0611 | 0.2150 | 0.8073 |

## 5. Parsimonious Out-of-Sample Cross-Validation (`5x10_RepeatedKFold` & `LODO_CV`)
| group | spec | cv_scheme | n_players | outcome | model | oos_r2 | oos_rmse | oos_pearson_r | oos_pearson_p | delta_r2_vs_SW | delta_r2_vs_Draft |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OL | wave_p95_accel_z + drop_peak_speed_z | 5x10_RepeatedKFold | 59 | peak_prob_oe | M1_Base_Anthro_Pos | -0.0814 | 0.0226 | -0.2146 | 0.0000 |  |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | 5x10_RepeatedKFold | 59 | peak_prob_oe | M2_Stopwatch_NGS | -0.0907 | 0.0227 | -0.1165 | 0.0046 |  |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | 5x10_RepeatedKFold | 59 | peak_prob_oe | M3_Draft_NGS | -0.0171 | 0.0219 | 0.1299 | 0.0016 |  |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | 5x10_RepeatedKFold | 59 | peak_prob_oe | M4_Track_Alone | -0.0726 | 0.0225 | -0.0422 | 0.3061 |  |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | 5x10_RepeatedKFold | 59 | peak_prob_oe | M5_SW_Plus_Track | -0.0661 | 0.0224 | -0.0258 | 0.5321 | 0.0246 |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | 5x10_RepeatedKFold | 59 | peak_prob_oe | M6_Draft_Plus_Track | 0.0211 | 0.0215 | 0.2213 | 0.0000 |  | 0.0382 |
| OL | wave_p95_accel_z + drop_peak_speed_z | LODO_CV | 59 | peak_prob_oe | M1_Base_Anthro_Pos | -0.0174 | 0.0219 | -0.0775 | 0.5595 |  |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | LODO_CV | 59 | peak_prob_oe | M2_Stopwatch_NGS | -0.0464 | 0.0222 | 0.0049 | 0.9704 |  |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | LODO_CV | 59 | peak_prob_oe | M3_Draft_NGS | -0.0182 | 0.0219 | 0.1478 | 0.2639 |  |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | LODO_CV | 59 | peak_prob_oe | M4_Track_Alone | -0.1244 | 0.0230 | -0.0099 | 0.9406 |  |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | LODO_CV | 59 | peak_prob_oe | M5_SW_Plus_Track | -0.1187 | 0.0230 | -0.0239 | 0.8575 | -0.0723 |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | LODO_CV | 59 | peak_prob_oe | M6_Draft_Plus_Track | -0.0833 | 0.0226 | 0.1412 | 0.2861 |  | -0.0652 |
| OL | wave_p95_accel_z alone | 5x10_RepeatedKFold | 60 | peak_prob_oe | M1_Base_Anthro_Pos | -0.0511 | 0.0227 | -0.2613 | 0.0000 |  |  |
| OL | wave_p95_accel_z alone | 5x10_RepeatedKFold | 60 | peak_prob_oe | M2_Stopwatch_NGS | -0.0554 | 0.0227 | -0.2448 | 0.0000 |  |  |
| OL | wave_p95_accel_z alone | 5x10_RepeatedKFold | 60 | peak_prob_oe | M3_Draft_NGS | -0.0166 | 0.0223 | 0.0756 | 0.0641 |  |  |
| OL | wave_p95_accel_z alone | 5x10_RepeatedKFold | 60 | peak_prob_oe | M4_Track_Alone | -0.0481 | 0.0226 | 0.0321 | 0.4330 |  |  |
| OL | wave_p95_accel_z alone | 5x10_RepeatedKFold | 60 | peak_prob_oe | M5_SW_Plus_Track | -0.0620 | 0.0228 | -0.0255 | 0.5325 | -0.0066 |  |
| OL | wave_p95_accel_z alone | 5x10_RepeatedKFold | 60 | peak_prob_oe | M6_Draft_Plus_Track | 0.0409 | 0.0217 | 0.2365 | 0.0000 |  | 0.0575 |
| OL | wave_p95_accel_z alone | LODO_CV | 60 | peak_prob_oe | M1_Base_Anthro_Pos | -0.0189 | 0.0223 | -0.0962 | 0.4646 |  |  |
| OL | wave_p95_accel_z alone | LODO_CV | 60 | peak_prob_oe | M2_Stopwatch_NGS | -0.0669 | 0.0228 | -0.1773 | 0.1755 |  |  |
| OL | wave_p95_accel_z alone | LODO_CV | 60 | peak_prob_oe | M3_Draft_NGS | -0.0882 | 0.0231 | 0.0101 | 0.9390 |  |  |
| OL | wave_p95_accel_z alone | LODO_CV | 60 | peak_prob_oe | M4_Track_Alone | -0.0477 | 0.0226 | 0.0505 | 0.7016 |  |  |
| OL | wave_p95_accel_z alone | LODO_CV | 60 | peak_prob_oe | M5_SW_Plus_Track | -0.1473 | 0.0237 | -0.0933 | 0.4783 | -0.0803 |  |
| OL | wave_p95_accel_z alone | LODO_CV | 60 | peak_prob_oe | M6_Draft_Plus_Track | -0.0458 | 0.0226 | 0.1584 | 0.2268 |  | 0.0424 |
| OL | wave_p95_accel_z + drop_peak_speed_z | 5x10_RepeatedKFold | 59 | pressure_allowed_oe | M1_Base_Anthro_Pos | -0.0580 | 0.0227 | -0.2719 | 0.0000 |  |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | 5x10_RepeatedKFold | 59 | pressure_allowed_oe | M2_Stopwatch_NGS | -0.0693 | 0.0228 | -0.2278 | 0.0000 |  |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | 5x10_RepeatedKFold | 59 | pressure_allowed_oe | M3_Draft_NGS | 0.0064 | 0.0220 | 0.1830 | 0.0000 |  |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | 5x10_RepeatedKFold | 59 | pressure_allowed_oe | M4_Track_Alone | -0.0794 | 0.0229 | -0.1889 | 0.0000 |  |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | 5x10_RepeatedKFold | 59 | pressure_allowed_oe | M5_SW_Plus_Track | -0.0777 | 0.0229 | -0.1997 | 0.0000 | -0.0084 |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | 5x10_RepeatedKFold | 59 | pressure_allowed_oe | M6_Draft_Plus_Track | 0.0331 | 0.0217 | 0.2539 | 0.0000 |  | 0.0267 |
| OL | wave_p95_accel_z + drop_peak_speed_z | LODO_CV | 59 | pressure_allowed_oe | M1_Base_Anthro_Pos | -0.0150 | 0.0222 | -0.1130 | 0.3941 |  |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | LODO_CV | 59 | pressure_allowed_oe | M2_Stopwatch_NGS | -0.0323 | 0.0224 | -0.1747 | 0.1857 |  |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | LODO_CV | 59 | pressure_allowed_oe | M3_Draft_NGS | -0.0438 | 0.0225 | 0.1464 | 0.2686 |  |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | LODO_CV | 59 | pressure_allowed_oe | M4_Track_Alone | -0.1384 | 0.0235 | -0.0980 | 0.4602 |  |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | LODO_CV | 59 | pressure_allowed_oe | M5_SW_Plus_Track | -0.1117 | 0.0232 | -0.1305 | 0.3245 | -0.0794 |  |
| OL | wave_p95_accel_z + drop_peak_speed_z | LODO_CV | 59 | pressure_allowed_oe | M6_Draft_Plus_Track | -0.1187 | 0.0233 | 0.1319 | 0.3195 |  | -0.0749 |
| WR | comeback_bend_z + curl_radius_z | 5x10_RepeatedKFold | 60 | sep_oe_v2 | M1_Base_Anthro_Pos | 0.0343 | 0.1938 | 0.2217 | 0.0000 |  |  |
| WR | comeback_bend_z + curl_radius_z | 5x10_RepeatedKFold | 60 | sep_oe_v2 | M2_Stopwatch_NGS | 0.0017 | 0.1971 | 0.1577 | 0.0001 |  |  |
| WR | comeback_bend_z + curl_radius_z | 5x10_RepeatedKFold | 60 | sep_oe_v2 | M3_Draft_NGS | 0.0111 | 0.1962 | 0.1834 | 0.0000 |  |  |
| WR | comeback_bend_z + curl_radius_z | 5x10_RepeatedKFold | 60 | sep_oe_v2 | M4_Track_Alone | 0.1997 | 0.1765 | 0.4527 | 0.0000 |  |  |
| WR | comeback_bend_z + curl_radius_z | 5x10_RepeatedKFold | 60 | sep_oe_v2 | M5_SW_Plus_Track | 0.1661 | 0.1801 | 0.4164 | 0.0000 | 0.1644 |  |
| WR | comeback_bend_z + curl_radius_z | 5x10_RepeatedKFold | 60 | sep_oe_v2 | M6_Draft_Plus_Track | 0.1787 | 0.1788 | 0.4339 | 0.0000 |  | 0.1676 |
| WR | comeback_bend_z + curl_radius_z | LODO_CV | 60 | sep_oe_v2 | M1_Base_Anthro_Pos | 0.0148 | 0.1958 | 0.1577 | 0.2289 |  |  |
| WR | comeback_bend_z + curl_radius_z | LODO_CV | 60 | sep_oe_v2 | M2_Stopwatch_NGS | 0.0028 | 0.1970 | 0.1355 | 0.3018 |  |  |
| WR | comeback_bend_z + curl_radius_z | LODO_CV | 60 | sep_oe_v2 | M3_Draft_NGS | 0.0036 | 0.1969 | 0.1348 | 0.3046 |  |  |
| WR | comeback_bend_z + curl_radius_z | LODO_CV | 60 | sep_oe_v2 | M4_Track_Alone | 0.2051 | 0.1759 | 0.4573 | 0.0002 |  |  |
| WR | comeback_bend_z + curl_radius_z | LODO_CV | 60 | sep_oe_v2 | M5_SW_Plus_Track | 0.1914 | 0.1774 | 0.4410 | 0.0004 | 0.1886 |  |
| WR | comeback_bend_z + curl_radius_z | LODO_CV | 60 | sep_oe_v2 | M6_Draft_Plus_Track | 0.2122 | 0.1751 | 0.4638 | 0.0002 |  | 0.2086 |
| WR | comeback_bend_z + curl_radius_z | 5x10_RepeatedKFold | 60 | sep_oe_v2_eb | M1_Base_Anthro_Pos | 0.0778 | 0.1462 | 0.2983 | 0.0000 |  |  |
| WR | comeback_bend_z + curl_radius_z | 5x10_RepeatedKFold | 60 | sep_oe_v2_eb | M2_Stopwatch_NGS | 0.0413 | 0.1491 | 0.2378 | 0.0000 |  |  |
| WR | comeback_bend_z + curl_radius_z | 5x10_RepeatedKFold | 60 | sep_oe_v2_eb | M3_Draft_NGS | 0.0571 | 0.1479 | 0.2687 | 0.0000 |  |  |
| WR | comeback_bend_z + curl_radius_z | 5x10_RepeatedKFold | 60 | sep_oe_v2_eb | M4_Track_Alone | 0.2250 | 0.1341 | 0.4776 | 0.0000 |  |  |
| WR | comeback_bend_z + curl_radius_z | 5x10_RepeatedKFold | 60 | sep_oe_v2_eb | M5_SW_Plus_Track | 0.1881 | 0.1372 | 0.4393 | 0.0000 | 0.1469 |  |
| WR | comeback_bend_z + curl_radius_z | 5x10_RepeatedKFold | 60 | sep_oe_v2_eb | M6_Draft_Plus_Track | 0.2091 | 0.1354 | 0.4640 | 0.0000 |  | 0.1520 |
| WR | comeback_bend_z + curl_radius_z | LODO_CV | 60 | sep_oe_v2_eb | M1_Base_Anthro_Pos | 0.0875 | 0.1455 | 0.2986 | 0.0205 |  |  |
| WR | comeback_bend_z + curl_radius_z | LODO_CV | 60 | sep_oe_v2_eb | M2_Stopwatch_NGS | 0.0526 | 0.1482 | 0.2487 | 0.0554 |  |  |
| WR | comeback_bend_z + curl_radius_z | LODO_CV | 60 | sep_oe_v2_eb | M3_Draft_NGS | 0.0751 | 0.1465 | 0.2764 | 0.0325 |  |  |
| WR | comeback_bend_z + curl_radius_z | LODO_CV | 60 | sep_oe_v2_eb | M4_Track_Alone | 0.2262 | 0.1340 | 0.4779 | 0.0001 |  |  |
| WR | comeback_bend_z + curl_radius_z | LODO_CV | 60 | sep_oe_v2_eb | M5_SW_Plus_Track | 0.1934 | 0.1368 | 0.4470 | 0.0003 | 0.1409 |  |
| WR | comeback_bend_z + curl_radius_z | LODO_CV | 60 | sep_oe_v2_eb | M6_Draft_Plus_Track | 0.2328 | 0.1334 | 0.4862 | 0.0001 |  | 0.1577 |
| WR | comeback_apex_ac_z alone | 5x10_RepeatedKFold | 60 | tprr_oe | M1_Base_Anthro_Pos | -0.0773 | 0.0432 | -0.1257 | 0.0020 |  |  |
| WR | comeback_apex_ac_z alone | 5x10_RepeatedKFold | 60 | tprr_oe | M2_Stopwatch_NGS | -0.0758 | 0.0431 | -0.1554 | 0.0001 |  |  |
| WR | comeback_apex_ac_z alone | 5x10_RepeatedKFold | 60 | tprr_oe | M3_Draft_NGS | 0.0873 | 0.0397 | 0.3100 | 0.0000 |  |  |
| WR | comeback_apex_ac_z alone | 5x10_RepeatedKFold | 60 | tprr_oe | M4_Track_Alone | -0.0344 | 0.0423 | 0.0381 | 0.3511 |  |  |
| WR | comeback_apex_ac_z alone | 5x10_RepeatedKFold | 60 | tprr_oe | M5_SW_Plus_Track | -0.0643 | 0.0429 | -0.0154 | 0.7065 | 0.0115 |  |
| WR | comeback_apex_ac_z alone | 5x10_RepeatedKFold | 60 | tprr_oe | M6_Draft_Plus_Track | 0.0762 | 0.0400 | 0.2922 | 0.0000 |  | -0.0111 |
| WR | comeback_apex_ac_z alone | LODO_CV | 60 | tprr_oe | M1_Base_Anthro_Pos | -0.3474 | 0.0483 | -0.2295 | 0.0778 |  |  |
| WR | comeback_apex_ac_z alone | LODO_CV | 60 | tprr_oe | M2_Stopwatch_NGS | -0.3608 | 0.0485 | -0.2540 | 0.0502 |  |  |
| WR | comeback_apex_ac_z alone | LODO_CV | 60 | tprr_oe | M3_Draft_NGS | -0.0957 | 0.0435 | 0.0931 | 0.4793 |  |  |
| WR | comeback_apex_ac_z alone | LODO_CV | 60 | tprr_oe | M4_Track_Alone | -0.2555 | 0.0466 | -0.1318 | 0.3155 |  |  |
| WR | comeback_apex_ac_z alone | LODO_CV | 60 | tprr_oe | M5_SW_Plus_Track | -0.2451 | 0.0464 | -0.1431 | 0.2755 | 0.1157 |  |
| WR | comeback_apex_ac_z alone | LODO_CV | 60 | tprr_oe | M6_Draft_Plus_Track | -0.1044 | 0.0437 | 0.1108 | 0.3993 |  | -0.0086 |
| DB | db_gaunt_drift_z + box_dur_z | 5x10_RepeatedKFold | 65 | log_def_snaps_per_season | M1_Base_Anthro_Pos | -0.0298 | 1.0190 | -0.1884 | 0.0000 |  |  |
| DB | db_gaunt_drift_z + box_dur_z | 5x10_RepeatedKFold | 65 | log_def_snaps_per_season | M2_Stopwatch_NGS | -0.0463 | 1.0271 | -0.2039 | 0.0000 |  |  |
| DB | db_gaunt_drift_z + box_dur_z | 5x10_RepeatedKFold | 65 | log_def_snaps_per_season | M3_Draft_NGS | 0.1706 | 0.9144 | 0.4176 | 0.0000 |  |  |
| DB | db_gaunt_drift_z + box_dur_z | 5x10_RepeatedKFold | 65 | log_def_snaps_per_season | M4_Track_Alone | 0.0487 | 0.9793 | 0.2389 | 0.0000 |  |  |
| DB | db_gaunt_drift_z + box_dur_z | 5x10_RepeatedKFold | 65 | log_def_snaps_per_season | M5_SW_Plus_Track | 0.0867 | 0.9596 | 0.3055 | 0.0000 | 0.1330 |  |
| DB | db_gaunt_drift_z + box_dur_z | 5x10_RepeatedKFold | 65 | log_def_snaps_per_season | M6_Draft_Plus_Track | 0.3520 | 0.8083 | 0.5938 | 0.0000 |  | 0.1814 |
| DB | db_gaunt_drift_z + box_dur_z | LODO_CV | 65 | log_def_snaps_per_season | M1_Base_Anthro_Pos | -0.1090 | 1.0574 | -0.2716 | 0.0286 |  |  |
| DB | db_gaunt_drift_z + box_dur_z | LODO_CV | 65 | log_def_snaps_per_season | M2_Stopwatch_NGS | -0.1088 | 1.0573 | -0.2712 | 0.0289 |  |  |
| DB | db_gaunt_drift_z + box_dur_z | LODO_CV | 65 | log_def_snaps_per_season | M3_Draft_NGS | 0.1220 | 0.9408 | 0.3701 | 0.0024 |  |  |
| DB | db_gaunt_drift_z + box_dur_z | LODO_CV | 65 | log_def_snaps_per_season | M4_Track_Alone | -0.1787 | 1.0901 | 0.0040 | 0.9748 |  |  |
| DB | db_gaunt_drift_z + box_dur_z | LODO_CV | 65 | log_def_snaps_per_season | M5_SW_Plus_Track | -0.2014 | 1.1006 | 0.0273 | 0.8293 | -0.0926 |  |
| DB | db_gaunt_drift_z + box_dur_z | LODO_CV | 65 | log_def_snaps_per_season | M6_Draft_Plus_Track | 0.1379 | 0.9323 | 0.4432 | 0.0002 |  | 0.0159 |
| DB | db_gaunt_drift_z alone | 5x10_RepeatedKFold | 65 | def_epa_oe | M1_Base_Anthro_Pos | -0.0341 | 0.1304 | 0.0614 | 0.1180 |  |  |
| DB | db_gaunt_drift_z alone | 5x10_RepeatedKFold | 65 | def_epa_oe | M2_Stopwatch_NGS | -0.0598 | 0.1320 | -0.0119 | 0.7624 |  |  |
| DB | db_gaunt_drift_z alone | 5x10_RepeatedKFold | 65 | def_epa_oe | M3_Draft_NGS | -0.0530 | 0.1316 | 0.0010 | 0.9801 |  |  |
| DB | db_gaunt_drift_z alone | 5x10_RepeatedKFold | 65 | def_epa_oe | M4_Track_Alone | 0.0767 | 0.1232 | 0.3002 | 0.0000 |  |  |
| DB | db_gaunt_drift_z alone | 5x10_RepeatedKFold | 65 | def_epa_oe | M5_SW_Plus_Track | 0.0370 | 0.1258 | 0.2361 | 0.0000 | 0.0968 |  |
| DB | db_gaunt_drift_z alone | 5x10_RepeatedKFold | 65 | def_epa_oe | M6_Draft_Plus_Track | 0.0382 | 0.1257 | 0.2385 | 0.0000 |  | 0.0912 |
| DB | db_gaunt_drift_z alone | LODO_CV | 65 | def_epa_oe | M1_Base_Anthro_Pos | -0.0107 | 0.1289 | 0.1140 | 0.3657 |  |  |
| DB | db_gaunt_drift_z alone | LODO_CV | 65 | def_epa_oe | M2_Stopwatch_NGS | -0.0078 | 0.1287 | 0.0831 | 0.5107 |  |  |
| DB | db_gaunt_drift_z alone | LODO_CV | 65 | def_epa_oe | M3_Draft_NGS | -0.0284 | 0.1300 | 0.0558 | 0.6589 |  |  |
| DB | db_gaunt_drift_z alone | LODO_CV | 65 | def_epa_oe | M4_Track_Alone | 0.0812 | 0.1229 | 0.3146 | 0.0107 |  |  |
| DB | db_gaunt_drift_z alone | LODO_CV | 65 | def_epa_oe | M5_SW_Plus_Track | 0.0755 | 0.1233 | 0.2915 | 0.0185 | 0.0833 |  |
| DB | db_gaunt_drift_z alone | LODO_CV | 65 | def_epa_oe | M6_Draft_Plus_Track | 0.0761 | 0.1232 | 0.2908 | 0.0188 |  | 0.1045 |
| DL | hoop_peak_speed_z + hoop_dur_z | 5x10_RepeatedKFold | 63 | pressure_oe_eb | M1_Base_Anthro_Pos | -0.0318 | 0.0171 | -0.2380 | 0.0000 |  |  |
| DL | hoop_peak_speed_z + hoop_dur_z | 5x10_RepeatedKFold | 63 | pressure_oe_eb | M2_Stopwatch_NGS | -0.0086 | 0.0169 | 0.1029 | 0.0098 |  |  |
| DL | hoop_peak_speed_z + hoop_dur_z | 5x10_RepeatedKFold | 63 | pressure_oe_eb | M3_Draft_NGS | 0.0228 | 0.0166 | 0.1729 | 0.0000 |  |  |
| DL | hoop_peak_speed_z + hoop_dur_z | 5x10_RepeatedKFold | 63 | pressure_oe_eb | M4_Track_Alone | -0.0332 | 0.0171 | -0.2435 | 0.0000 |  |  |
| DL | hoop_peak_speed_z + hoop_dur_z | 5x10_RepeatedKFold | 63 | pressure_oe_eb | M5_SW_Plus_Track | -0.0231 | 0.0170 | 0.0593 | 0.1369 | -0.0145 |  |
| DL | hoop_peak_speed_z + hoop_dur_z | 5x10_RepeatedKFold | 63 | pressure_oe_eb | M6_Draft_Plus_Track | 0.0047 | 0.0168 | 0.1291 | 0.0012 |  | -0.0181 |
| DL | hoop_peak_speed_z + hoop_dur_z | LODO_CV | 63 | pressure_oe_eb | M1_Base_Anthro_Pos | -0.0752 | 0.0174 | -0.2633 | 0.0371 |  |  |
| DL | hoop_peak_speed_z + hoop_dur_z | LODO_CV | 63 | pressure_oe_eb | M2_Stopwatch_NGS | -0.0474 | 0.0172 | 0.0123 | 0.9238 |  |  |
| DL | hoop_peak_speed_z + hoop_dur_z | LODO_CV | 63 | pressure_oe_eb | M3_Draft_NGS | -0.0662 | 0.0174 | -0.0201 | 0.8759 |  |  |
| DL | hoop_peak_speed_z + hoop_dur_z | LODO_CV | 63 | pressure_oe_eb | M4_Track_Alone | -0.1178 | 0.0178 | -0.3557 | 0.0042 |  |  |
| DL | hoop_peak_speed_z + hoop_dur_z | LODO_CV | 63 | pressure_oe_eb | M5_SW_Plus_Track | -0.1420 | 0.0180 | -0.2498 | 0.0484 | -0.0946 |  |
| DL | hoop_peak_speed_z + hoop_dur_z | LODO_CV | 63 | pressure_oe_eb | M6_Draft_Plus_Track | -0.1037 | 0.0177 | -0.1563 | 0.2212 |  | -0.0375 |
| DL | hoop_peak_speed_z + hoop_dur_z | 5x10_RepeatedKFold | 63 | get_off_oe | M1_Base_Anthro_Pos | -0.0762 | 0.0652 | -0.0959 | 0.0161 |  |  |
| DL | hoop_peak_speed_z + hoop_dur_z | 5x10_RepeatedKFold | 63 | get_off_oe | M2_Stopwatch_NGS | -0.0753 | 0.0652 | -0.1238 | 0.0019 |  |  |
| DL | hoop_peak_speed_z + hoop_dur_z | 5x10_RepeatedKFold | 63 | get_off_oe | M3_Draft_NGS | -0.0788 | 0.0653 | -0.1413 | 0.0004 |  |  |
| DL | hoop_peak_speed_z + hoop_dur_z | 5x10_RepeatedKFold | 63 | get_off_oe | M4_Track_Alone | -0.0648 | 0.0649 | -0.1679 | 0.0000 |  |  |
| DL | hoop_peak_speed_z + hoop_dur_z | 5x10_RepeatedKFold | 63 | get_off_oe | M5_SW_Plus_Track | -0.0579 | 0.0646 | -0.1590 | 0.0001 | 0.0175 |  |
| DL | hoop_peak_speed_z + hoop_dur_z | 5x10_RepeatedKFold | 63 | get_off_oe | M6_Draft_Plus_Track | -0.0540 | 0.0645 | -0.1661 | 0.0000 |  | 0.0248 |
| DL | hoop_peak_speed_z + hoop_dur_z | LODO_CV | 63 | get_off_oe | M1_Base_Anthro_Pos | 0.0031 | 0.0628 | 0.0982 | 0.4441 |  |  |
| DL | hoop_peak_speed_z + hoop_dur_z | LODO_CV | 63 | get_off_oe | M2_Stopwatch_NGS | 0.0075 | 0.0626 | 0.0966 | 0.4514 |  |  |
| DL | hoop_peak_speed_z + hoop_dur_z | LODO_CV | 63 | get_off_oe | M3_Draft_NGS | -0.0010 | 0.0629 | 0.0451 | 0.7258 |  |  |
| DL | hoop_peak_speed_z + hoop_dur_z | LODO_CV | 63 | get_off_oe | M4_Track_Alone | -0.0051 | 0.0630 | 0.0461 | 0.7196 |  |  |
| DL | hoop_peak_speed_z + hoop_dur_z | LODO_CV | 63 | get_off_oe | M5_SW_Plus_Track | 0.0014 | 0.0628 | 0.0699 | 0.5860 | -0.0061 |  |
| DL | hoop_peak_speed_z + hoop_dur_z | LODO_CV | 63 | get_off_oe | M6_Draft_Plus_Track | -0.0072 | 0.0631 | 0.0398 | 0.7570 |  | -0.0062 |

## 6. Real-Player Sanity Audit: OL (`ol_burst_score_z` = avg of `wave_p95_accel_z`, `drop_peak_speed_z`)
**Top 10 OL:**
| display_name | nfl_position | draft_year | draft_overall_pick | combine_weight | forty | three_cone | n_snaps | wave_p95_accel_z | drop_peak_speed_z | ol_burst_score_z | peak_prob_oe | pressure_allowed_oe |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Anthony Bradford | G | 2023 | 108.000 | 332 | 5.080 | 7.840 | 1202 | 1.505 | 0.918 | 1.212 | -0.014 | -0.001 |
| Cody Mauch | G | 2023 | 48.000 | 302 | 5.080 | 7.330 | 1312 | 1.305 | 1.051 | 1.178 | -0.004 | 0.003 |
| Christian Haynes | G | 2024 | 81.000 | 317 | 5.030 |  | 105 | 1.415 | 0.853 | 1.134 | -0.023 | -0.034 |
| Troy Fautanu | T | 2024 | 20.000 | 317 | 5.010 |  | 592 | -0.503 | 2.759 | 1.128 | -0.023 | -0.011 |
| Jon Gaines | C | 2023 | 122.000 | 303 | 5.010 | 7.310 | 211 | 0.409 | 1.639 | 1.024 | 0.023 | 0.013 |
| Anton Harrison | T | 2023 | 27.000 | 315 | 4.980 |  | 1714 | 1.624 | 0.407 | 1.016 | -0.013 | -0.021 |
| Josh Conerly | T | 2025 | 29.000 | 311 | 5.050 |  | 541 | 1.605 | 0.187 | 0.896 | -0.025 | -0.013 |
| Matthew Bergeron | G | 2023 | 38.000 | 318 |  |  | 1586 | 0.445 | 1.286 | 0.866 | -0.000 | 0.007 |
| Tanor Bortolini | C | 2024 | 117.000 | 303 | 4.940 | 7.160 | 693 | 1.566 | 0.128 | 0.847 | 0.009 | 0.020 |
| Ozzy Trapilo | T | 2025 | 56.000 | 316 | 5.210 | 7.710 | 248 | 1.915 | -0.233 | 0.841 | -0.033 | -0.036 |

**Bottom 10 OL:**
| display_name | nfl_position | draft_year | draft_overall_pick | combine_weight | forty | three_cone | n_snaps | wave_p95_accel_z | drop_peak_speed_z | ol_burst_score_z | peak_prob_oe | pressure_allowed_oe |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Peter Skoronski | G | 2023 | 11.000 | 313 | 5.160 | 7.800 | 1661 | -1.180 | -1.901 | -1.541 | 0.015 | 0.006 |
| Steve Avila | G | 2023 | 36.000 | 332 | 5.210 | 7.850 | 1350 | -0.083 | -2.658 | -1.370 | 0.012 | 0.011 |
| Juice Scruggs | G | 2023 | 62.000 | 301 | 5.220 | 7.750 | 926 | -2.577 | -0.119 | -1.348 | -0.012 | -0.012 |
| Torricelli Simpkins | G | 2025 |  | 312 | 5.450 |  | 100 | -0.496 | -1.937 | -1.217 | 0.028 | 0.055 |
| Nathan Thomas | T | 2024 | 233.000 | 332 | 5.190 | 8.010 | 198 | -0.612 | -1.717 | -1.165 | 0.048 | 0.049 |
| Tyler Booker | G | 2025 | 12.000 | 321 | 5.380 | 7.960 | 549 | -1.052 | -1.136 | -1.094 | -0.017 | -0.016 |
| Asim Richards | T | 2023 | 169.000 | 309 |  |  | 311 | -1.365 | -0.815 | -1.090 | 0.057 | 0.047 |
| Broderick Jones | T | 2023 | 14.000 | 311 | 4.970 |  | 1223 | -0.496 | -1.420 | -0.958 | -0.003 | 0.015 |
| Blake Fisher | T | 2024 | 59.000 | 310 | 5.200 | 7.760 | 310 | -1.453 | -0.410 | -0.931 | 0.023 | 0.014 |
| O'Cyrus Torrence | G | 2023 | 59.000 | 330 | 5.310 |  | 1663 | -2.250 | 0.422 | -0.914 | -0.004 | -0.013 |

## 7. Real-Player Sanity Audit: DB (`db_gaunt_path_drift_z`, lower = tighter straight-line path)
**Top 10 DB (Tightest Gauntlet Path):**
| display_name | nfl_position | draft_year | draft_overall_pick | combine_weight | forty | three_cone | n_snaps | db_gaunt_path_drift_z | box_active_duration_z | def_epa_oe | tackle_oe | log_def_snaps_per_season |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Josh Newton | CB | 2024 | 149.000 | 190 | 4.510 | 7.010 | 488 | -1.834 | -1.387 | -0.026 | -0.029 | 5.966 |
| Trey Amos | CB | 2025 | 61.000 | 195 | 4.430 |  | 281 | -1.701 | -0.546 | -0.219 | -0.004 | 6.238 |
| Deonte Banks | CB | 2023 | 24.000 | 197 | 4.350 |  | 1158 | -1.478 | 0.055 | -0.051 | 0.002 | 6.548 |
| Renardo Green | CB | 2024 | 64.000 | 186 | 4.490 |  | 839 | -1.441 | -0.299 | -0.093 | 0.005 | 6.613 |
| Kelee Ringo | CB | 2023 | 105.000 | 207 | 4.360 |  | 353 | -1.359 | 0.553 | -0.041 | -0.009 | 5.338 |
| Jordan Battle | SS | 2023 | 95.000 | 209 | 4.550 |  | 1156 | -1.125 | 0.055 | -0.065 | -0.001 | 6.521 |
| Alex Austin | CB | 2023 | 252.000 | 195 | 4.550 |  | 321 | -1.080 | 0.180 | -0.158 | -0.025 | 5.293 |
| Jaylon Jones | CB | 2023 | 221.000 | 200 | 4.570 | 6.880 | 1187 | -1.048 | -0.194 | -0.008 | -0.003 | 6.571 |
| Max Melton | CB | 2024 | 43.000 | 187 | 4.390 |  | 577 | -1.048 | -0.299 | -0.022 | 0.014 | 6.205 |
| Demani Richardson | FS | 2024 |  | 210 | 4.600 |  | 209 | -1.017 | -1.169 | -0.161 | 0.044 | 5.375 |

**Bottom 10 DB (Highest Gauntlet Path Drift):**
| display_name | nfl_position | draft_year | draft_overall_pick | combine_weight | forty | three_cone | n_snaps | db_gaunt_path_drift_z | box_active_duration_z | def_epa_oe | tackle_oe | log_def_snaps_per_season |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Jaylen Reed | SS | 2025 | 187.000 | 211 | 4.490 |  | 48 | 2.501 | -0.834 | 0.460 | 0.094 | 4.304 |
| Jammie Robinson | SS | 2023 | 145.000 | 191 | 4.590 |  | 50 | 2.500 | -0.069 | -0.042 | 0.047 | 3.258 |
| Quinyon Mitchell | CB | 2024 | 22.000 | 195 | 4.330 |  | 1144 | 2.288 | -0.517 | 0.118 | -0.029 | 6.878 |
| Mike Sainristil | CB | 2024 | 50.000 | 182 | 4.470 | 6.990 | 1115 | 1.895 | 0.571 | -0.099 | 0.013 | 6.910 |
| Cam Smith | CB | 2023 | 51.000 | 180 | 4.430 |  | 113 | 1.797 | -0.194 | -0.138 | 0.058 | 3.951 |
| Maxwell Hairston | CB | 2025 | 30.000 | 183 | 4.280 |  | 180 | 1.679 | -0.257 | 0.082 | -0.030 | 5.855 |
| Anthony Johnson | FS | 2023 | 242.000 | 205 | 4.540 |  | 205 | 1.673 | -0.318 | 0.031 | 0.013 | 4.688 |
| Jaylin Simpson | FS | 2024 | 164.000 | 179 | 4.450 |  | 31 | 1.520 | 1.441 | -0.029 | 0.136 | 3.466 |
| Christian Roland-Wallace | CB | 2024 |  | 201 |  |  | 262 | 1.457 | 1.441 | 0.000 | 0.043 | 5.263 |
| Dadrion Taylor-Demerson | FS | 2024 | 104.000 | 197 | 4.410 |  | 448 |  | -0.299 | -0.071 | 0.013 | 5.875 |
