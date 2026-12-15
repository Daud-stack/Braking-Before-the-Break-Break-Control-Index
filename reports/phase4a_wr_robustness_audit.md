# Phase 4A: WR Hard-Stop Break Mechanics Verification & Robustness Audit

## 1. Diagnostic 2023 Trajectory Trace Check (Top-3 vs. Bottom-3 BCI)
| drill_name | group | display_name | bci_equal | sep_oe_v2 | n_frames | onset | t_entry | t_brk | t_min | v_entry | v_brk | v_min | ac_brk | bp_brk | R_brk | turn_angle_deg |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| COMEBACK_ROUTE_RIGHT | High BCI | Jalen Brooks | 1.148 | 0.161 | 65 | 1 | 23 | 35 | 43 | 7.676 | 3.945 | 1.981 | 5.538 | 24.556 | 2.810 | 82.932 |
| COMEBACK_ROUTE_RIGHT | High BCI | Jake Bobo | 0.874 | 0.029 | 57 | 2 | 23 | 36 | 37 | 8.096 | 2.656 | 2.524 | 7.595 | 19.276 | 0.971 | 102.482 |
| COMEBACK_ROUTE_RIGHT | High BCI | Cedric Tillman | 0.655 | -0.148 | 49 | 1 | 20 | 32 | 34 | 7.965 | 3.000 | 2.675 | 7.361 | 20.854 | 1.295 | 95.409 |
| COMEBACK_ROUTE_RIGHT | Low BCI | Rashee Rice | -1.102 | 0.040 | 48 | 1 | 20 | 32 | 34 | 8.298 | 4.165 | 3.919 | 8.598 | 34.365 | 2.102 | 84.594 |
| COMEBACK_ROUTE_RIGHT | Low BCI | Puka Nacua | -1.015 | -0.350 | 52 | 2 | 23 | 34 | 36 | 8.370 | 4.232 | 3.711 | 8.881 | 32.955 | 2.326 | 89.064 |
| COMEBACK_ROUTE_RIGHT | Low BCI | Rakim Jarrett | -0.630 | -0.190 | 52 | 2 | 22 | 35 | 37 | 7.579 | 3.962 | 3.544 | 8.164 | 30.159 | 2.108 | 87.685 |
| CURL_ROUTE_RIGHT | High BCI | Jalen Brooks | 1.148 | 0.161 | 30 | 0 | 21 | 24 | 29 | 7.712 | 7.660 | 7.055 | 4.570 | 33.851 | 14.973 | 32.426 |
| CURL_ROUTE_RIGHT | High BCI | Jake Bobo | 0.874 | 0.029 | 52 | 0 | 15 | 26 | 27 | 6.929 | 2.223 | 2.007 | 7.704 | 15.463 | 0.769 | 105.896 |
| CURL_ROUTE_RIGHT | High BCI | Cedric Tillman | 0.655 | -0.148 | 63 | 1 | 16 | 26 | 28 | 6.504 | 1.959 | 1.630 | 5.677 | 11.308 | 0.770 | 104.868 |
| CURL_ROUTE_RIGHT | Low BCI | Rashee Rice | -1.102 | 0.040 | 59 | 1 | 17 | 25 | 28 | 7.061 | 2.985 | 1.762 | 7.170 | 16.682 | 1.595 | 108.234 |
| CURL_ROUTE_RIGHT | Low BCI | Puka Nacua | -1.015 | -0.350 | 62 | 1 | 17 | 27 | 29 | 7.206 | 2.483 | 1.973 | 7.669 | 19.129 | 0.832 | 128.390 |
| CURL_ROUTE_RIGHT | Low BCI | Rakim Jarrett | -0.630 | -0.190 | 53 | 1 | 17 | 27 | 29 | 6.441 | 2.287 | 1.951 | 7.459 | 14.924 | 0.808 | 108.867 |

## 2. Outlier & Cook's Distance Audit (Top 5 Most Influential Players)
| display_name | draft_year | n_sep_plays | bci_equal | sep_oe_v2 | cooks_d |
| --- | --- | --- | --- | --- | --- |
| Derius Davis | 2023 | 163 | 0.3645 | 0.8330 | 0.2223 |
| Devaughn Vele | 2024 | 441 | -0.4153 | 0.2167 | 0.0967 |
| Elijah Higgins | 2023 | 469 | 0.3986 | 0.1035 | 0.0903 |
| Jacob Cowing | 2024 | 56 | -0.1065 | -0.2223 | 0.0826 |
| Jermaine Burton | 2024 | 85 | 0.0297 | -0.2478 | 0.0628 |

## 3. Robustness Matrix Across 10 Stress Variants
| variant | n | bci_partial_r | bci_partial_p | bci_slope_per_sd | bci_delta_r2_ols | bci_F_inc | bci_p_inc | bci_lodo_r2_base | bci_lodo_r2_full | bci_lodo_delta_r2 | twofeat_F_inc | twofeat_p_inc | twofeat_lodo_r2_full | twofeat_lodo_delta_r2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1. Baseline (>=30 sep plays) | 65 | 0.5048 | 0.0000 | 0.1633 | 0.1906 | 19.1480 | 0.0001 | 0.0542 | 0.2988 | 0.2447 | 9.4100 | 0.0003 | 0.2679 | 0.2137 |
| 2. Drop Top-2 Cook's Outliers | 63 | 0.5447 | 0.0000 | 0.1585 | 0.2365 | 22.7810 | 0.0000 | 0.0354 | 0.3176 | 0.2822 | 11.5140 | 0.0001 | 0.2816 | 0.2462 |
| 3. Winsorized sep_oe_v2 (5%/95%) | 65 | 0.5099 | 0.0000 | 0.1427 | 0.2054 | 19.6730 | 0.0000 | 0.0416 | 0.2943 | 0.2527 | 9.9640 | 0.0002 | 0.2758 | 0.2343 |
| 4. Rank-Normal sep_oe_v2 | 65 | 0.5214 | 0.0000 | 0.8208 | 0.2098 | 20.9120 | 0.0000 | 0.0357 | 0.3037 | 0.2681 | 10.3650 | 0.0001 | 0.2687 | 0.2330 |
| 5. Snap-Weighted WLS (>=30) | 65 | 0.4083 | 0.0007 | 0.1118 | 0.1049 | 11.2780 | 0.0014 | 0.1365 | 0.2475 | 0.1110 | 5.5720 | 0.0063 | 0.2396 | 0.1032 |
| 6. EB-Shrunk sep_oe_v2_eb (k=50) | 65 | 0.4974 | 0.0000 | 0.1218 | 0.1763 | 18.4080 | 0.0001 | 0.0870 | 0.2842 | 0.1972 | 9.1370 | 0.0004 | 0.2749 | 0.1878 |
| 7a. Threshold >=50 sep plays | 61 | 0.4727 | 0.0001 | 0.1476 | 0.1583 | 14.9660 | 0.0003 | 0.0674 | 0.2674 | 0.1999 | 7.3410 | 0.0016 | 0.2304 | 0.1629 |
| 7b. Threshold >=100 sep plays | 56 | 0.4972 | 0.0001 | 0.1517 | 0.1596 | 15.4340 | 0.0003 | 0.2241 | 0.4063 | 0.1822 | 7.7980 | 0.0012 | 0.3975 | 0.1734 |
| 7c. Threshold >=150 sep plays | 52 | 0.4896 | 0.0002 | 0.1418 | 0.1386 | 13.5610 | 0.0006 | 0.2098 | 0.3933 | 0.1835 | 7.6670 | 0.0014 | 0.3608 | 0.1510 |
| 7d. Threshold >=200 sep plays | 41 | 0.4090 | 0.0079 | 0.0920 | 0.0950 | 6.4290 | 0.0163 | 0.1876 | 0.2568 | 0.0692 | 3.1830 | 0.0553 | 0.2626 | 0.0750 |

## 4. Route-Family & Coverage Specificity Test (Causal Mechanism Check)
| route_or_cov_family | n | feature | partial_r | partial_p |
| --- | --- | --- | --- | --- |
| sep_oe_stop | 61 | bci_equal | 0.3515 | 0.0055 |
| sep_oe_stop | 61 | comeback_apex_bend_power_z | -0.2427 | 0.0595 |
| sep_oe_stop | 61 | curl_apex_turn_radius_z | 0.2836 | 0.0267 |
| sep_oe_cross_slant | 61 | bci_equal | 0.2769 | 0.0307 |
| sep_oe_cross_slant | 61 | comeback_apex_bend_power_z | -0.3959 | 0.0016 |
| sep_oe_cross_slant | 61 | curl_apex_turn_radius_z | -0.0992 | 0.4467 |
| sep_oe_go | 62 | bci_equal | 0.1115 | 0.3884 |
| sep_oe_go | 62 | comeback_apex_bend_power_z | 0.1032 | 0.4248 |
| sep_oe_go | 62 | curl_apex_turn_radius_z | 0.2941 | 0.0203 |
| sep_oe_man | 60 | bci_equal | 0.3869 | 0.0023 |
| sep_oe_man | 60 | comeback_apex_bend_power_z | -0.2331 | 0.0730 |
| sep_oe_man | 60 | curl_apex_turn_radius_z | 0.2640 | 0.0415 |
| sep_oe_zone | 65 | bci_equal | 0.4421 | 0.0002 |
| sep_oe_zone | 65 | comeback_apex_bend_power_z | -0.3313 | 0.0070 |
| sep_oe_zone | 65 | curl_apex_turn_radius_z | 0.2360 | 0.0585 |

## 5. 1,000-Iteration Within-Year Permutation Tests
| target | spec | obs_F_inc | perm_p_F_inc | obs_lodo_r2 | perm_p_lodo_r2 |
| --- | --- | --- | --- | --- | --- |
| sep_oe_v2 | bci_equal (1-feat zero-tuning) | 19.1480 | 0.0010 | 0.2988 | 0.0010 |
| sep_oe_v2 | comeback_bend_z + curl_radius_z | 9.4100 | 0.0010 | 0.2679 | 0.0010 |
| sep_oe_v2_eb | bci_equal (1-feat zero-tuning) | 18.4080 | 0.0010 | 0.2842 | 0.0020 |
| sep_oe_v2_eb | comeback_bend_z + curl_radius_z | 9.1370 | 0.0010 | 0.2749 | 0.0040 |

## 6. 2,000-Iteration Bootstrap 95% Confidence Intervals (`bci_equal`)
| target | partial_r_mean | partial_r_ci95 | delta_r2_ci95 | slope_yd_per_sd_mean | slope_ci95 |
| --- | --- | --- | --- | --- | --- |
| sep_oe_v2 | 0.4996 | [0.304, 0.667] | [0.055, 0.326] | 0.1609 | [0.092, 0.232] |
| sep_oe_v2_eb | 0.4927 | [0.280, 0.669] | [0.046, 0.311] | 0.1215 | [0.064, 0.178] |

## 7. Real-Player Leaderboard (`>=100` Sep Plays, Ranked by Zero-Tuning `bci_equal`)
**Top 12 High Break-Control WRs:**
| display_name | draft_year | draft_overall_pick | forty | three_cone | ngs_athleticism_score | n_sep_plays | comeback_apex_bend_power_z | curl_apex_turn_radius_z | bci_equal | sep_oe_v2 | sep_oe_stop |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Jalen Brooks | 2023 | 244.000 | 4.690 | 7.150 | 59 | 280 | -0.721 | 1.575 | 1.148 | 0.161 | 0.306 |
| Luke McCaffrey | 2024 | 100.000 | 4.460 | 6.700 | 78 | 262 | -1.001 | 0.993 | 0.997 | 0.279 | 0.050 |
| Jake Bobo | 2023 |  |  |  | 51 | 279 | -2.149 | -0.401 | 0.874 | 0.029 | -0.108 |
| Ladd McConkey | 2024 | 34.000 | 4.390 |  | 82 | 855 | -1.200 | 0.301 | 0.750 | -0.044 | -0.111 |
| Pat Bryant | 2025 | 74.000 | 4.610 |  | 65 | 258 | -0.996 | 0.427 | 0.711 | -0.000 | 0.143 |
| Cedric Tillman | 2023 | 74.000 | 4.540 |  | 72 | 798 | -1.711 | -0.401 | 0.655 | -0.148 | -0.267 |
| Jaylin Lane | 2025 | 128.000 | 4.340 | 6.750 | 95 | 156 | -0.711 | 0.249 | 0.480 | 0.201 | 0.191 |
| Tyler Scott | 2023 | 133.000 | 4.440 |  | 76 | 206 | -1.332 | -0.430 | 0.451 | 0.098 | 0.058 |
| Jason Brownlee | 2023 |  | 4.590 |  | 71 | 166 | -0.241 | 0.572 | 0.407 | 0.177 | 0.368 |
| Elijah Higgins | 2023 | 197.000 | 4.540 | 7.010 | 77 | 469 | -1.098 | -0.301 | 0.399 | 0.104 | -0.198 |
| Derius Davis | 2023 | 125.000 | 4.360 |  | 78 | 163 | -0.967 | -0.238 | 0.364 | 0.833 | 0.798 |
| Marvin Mims | 2023 | 63.000 | 4.380 | 6.900 | 79 | 604 | -1.231 | -0.518 | 0.356 | 0.237 | 0.234 |

**Bottom 12 Low Break-Control WRs:**
| display_name | draft_year | draft_overall_pick | forty | three_cone | ngs_athleticism_score | n_sep_plays | comeback_apex_bend_power_z | curl_apex_turn_radius_z | bci_equal | sep_oe_v2 | sep_oe_stop |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Chimere Dike | 2025 | 103.000 | 4.340 | 6.820 | 90 | 339 | 1.732 | -0.793 | -1.262 | -0.079 | -0.192 |
| Ja'Lynn Polk | 2024 | 37.000 | 4.520 |  | 79 | 195 | 1.463 | -0.850 | -1.156 | -0.207 | 0.079 |
| Rashee Rice | 2023 | 55.000 | 4.510 |  | 79 | 621 | 2.038 | -0.166 | -1.102 | 0.040 | 0.171 |
| Puka Nacua | 2023 | 177.000 |  |  | 56 | 1200 | 1.647 | -0.383 | -1.015 | -0.350 | -0.202 |
| Isaiah Williams | 2024 |  | 4.630 | 6.750 | 61 | 180 | 1.633 | 0.235 | -0.699 | -0.176 | -0.221 |
| Roman Wilson | 2024 | 84.000 | 4.390 |  | 78 | 138 | 2.410 | 1.027 | -0.692 | 0.218 | 0.330 |
| Ryan Flournoy | 2024 | 216.000 | 4.440 |  | 84 | 323 | 0.967 | -0.401 | -0.684 | -0.068 | -0.134 |
| Rakim Jarrett | 2023 |  | 4.440 |  | 77 | 120 | 0.871 | -0.390 | -0.630 | -0.190 | -0.187 |
| Quentin Johnston | 2023 | 21.000 |  |  | 73 | 1122 | 0.827 | -0.392 | -0.609 | -0.058 | 0.020 |
| Jack Bech | 2025 | 58.000 |  | 6.840 | 75 | 155 | 0.167 | -0.981 | -0.574 | -0.187 | -0.404 |
| Jalen McMillan | 2024 | 92.000 | 4.470 | 6.940 | 76 | 369 | 0.869 | -0.242 | -0.556 | 0.145 | 0.007 |
| Elic Ayomanor | 2025 | 136.000 | 4.440 |  | 83 | 401 | 0.056 | -1.045 | -0.551 | -0.035 | -0.235 |

## 8. Identical-Stopwatch / Divergent-Mechanics Matched Pairs
| high_bci_player | high_yr | high_forty | high_ath | high_bci | high_sep_oe | low_bci_player | low_yr | low_forty | low_ath | low_bci | low_sep_oe | sep_gap | bci_gap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Luke McCaffrey | 2024 | 4.460 | 78 | 0.997 | 0.279 | Jonathan Mingo | 2023 | 4.460 | 83 | -0.470 | -0.233 | 0.513 | 1.467 |
| Arian Smith | 2025 | 4.360 | 86 | 0.295 | 0.434 | Chimere Dike | 2025 | 4.340 | 90 | -1.262 | -0.079 | 0.512 | 1.558 |
| Malik Washington | 2024 | 4.470 | 77 | 0.337 | 0.247 | Jonathan Mingo | 2023 | 4.460 | 83 | -0.470 | -0.233 | 0.480 | 0.807 |
| Luke McCaffrey | 2024 | 4.460 | 78 | 0.997 | 0.279 | Rakim Jarrett | 2023 | 4.440 | 77 | -0.630 | -0.190 | 0.469 | 1.628 |
| Malik Washington | 2024 | 4.470 | 77 | 0.337 | 0.247 | Rakim Jarrett | 2023 | 4.440 | 77 | -0.630 | -0.190 | 0.436 | 0.967 |
| Demario Douglas | 2023 | 4.440 | 72 | 0.126 | 0.186 | Rakim Jarrett | 2023 | 4.440 | 77 | -0.630 | -0.190 | 0.376 | 0.756 |
| Luke McCaffrey | 2024 | 4.460 | 78 | 0.997 | 0.279 | Ryan Flournoy | 2024 | 4.440 | 84 | -0.684 | -0.068 | 0.347 | 1.681 |
| Tyler Scott | 2023 | 4.440 | 76 | 0.451 | 0.098 | Jonathan Mingo | 2023 | 4.460 | 83 | -0.470 | -0.233 | 0.331 | 0.921 |
