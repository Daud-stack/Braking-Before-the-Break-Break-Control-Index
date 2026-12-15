# Phase 4A-bis: Truncated-Rep QC Audit & Clean WR Break-Physics Verification

## 1. Physical Completeness QC Audit (All 7 WR Breaking Drills)
- **HARD_STOP rules**: `n_frames >= 40` (>= 4.0s), `total_turn_deg >= 75.0`, `v_entry >= 4.0 yd/s`
- **SPEED_CUT rules**: `n_frames >= 28` (>= 2.8s), `total_turn_deg >= 25.0`, `v_entry >= 4.0 yd/s`

| drill_name | family | total_reps | failed_qc_reps | passed_qc_reps | wrs_retained | failed_examples |
| --- | --- | --- | --- | --- | --- | --- |
| COMEBACK_ROUTE_RIGHT | HARD_STOP | 110 | 0 | 110 | 98 | None |
| CURL_ROUTE_RIGHT | HARD_STOP | 110 | 6 | 104 | 102 | Demario Douglas(2023: short_n(31);low_turn(51.7)) / Grant DuBose(2023: short_n(30);low_turn(45.9)) / Bryce Ford-Wheaton(2023: short_n(32);low_turn(42.3)) |
| DAGGER_ROUTE_LEFT | SPEED_CUT | 115 | 0 | 115 | 107 | None |
| SLANT_ROUTE_LEFT | SPEED_CUT | 110 | 12 | 98 | 95 | Elijhah Badger(2025: short_n(26)) / Ja'Corey Brooks(2025: short_n(21)) / Pat Bryant(2025: short_n(27)) |
| SLOT_SAIL_ROUTE_RIGHT | SPEED_CUT | 106 | 1 | 105 | 97 | Isaac TeSlaa(2025: short_n(25)) |
| SLOT_STRIKE_ROUTE_LEFT | HARD_STOP | 102 | 2 | 100 | 99 | Javon Baker(2024: short_n(34);low_turn(56.4)) / Ronnie Bell(2023: low_speed(4.0)) |
| SPEED_OUT_ROUTE_LEFT | SPEED_CUT | 124 | 0 | 124 | 107 | None |

## 2. Clean-Rep Head-to-Head Evaluation (QC-Passed Reps Only, Within-Drill-Year Z-Scored)
| metric | n | partial_r | partial_p | eb_r | winsor_r | r_2023 | r_2024 | r_2025 | F_inc | p_inc | lodo_r2_base | lodo_r2_full | delta_lodo_r2 | rkf_r2_full | delta_rkf_r2 | r_ge100 | p_ge100 | optout_r | optout_p | r_stop | p_stop | r_cross_slant | p_cross_slant | r_go_negctrl | p_go_negctrl |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clean_bci_comeback_curl_rad | 64 | 0.4699 | 0.0001 | 0.4490 | 0.4518 | 0.3620 | 0.4650 | 0.4740 | 15.5890 | 0.0002 | 0.0387 | 0.2919 | 0.2532 | 0.1711 | 0.1610 | 0.4446 | 0.0007 | 0.4486 | 0.0033 | 0.2723 | 0.0353 | 0.2866 | 0.0264 | 0.1465 | 0.2599 |
| clean_comeback_bci | 65 | 0.3676 | 0.0026 | 0.4000 | 0.3276 | 0.3790 | 0.0520 | 0.5760 | 8.7500 | 0.0045 | 0.0542 | 0.1082 | 0.0540 | 0.0812 | 0.0886 | 0.4689 | 0.0003 | 0.2705 | 0.0832 | 0.2427 | 0.0595 | 0.3959 | 0.0016 | -0.1032 | 0.4248 |
| clean_allcut_bci | 73 | 0.3116 | 0.0073 | 0.3136 | 0.2653 | 0.3450 | -0.0270 | -0.0600 | 6.8840 | 0.0109 | 0.1414 | 0.1750 | 0.0336 | 0.1311 | 0.0417 | 0.2895 | 0.0214 | 0.2623 | 0.0687 | 0.0359 | 0.7696 | 0.3714 | 0.0017 | 0.0838 | 0.4903 |
| clean_hardstop_bci | 72 | 0.2457 | 0.0375 | 0.2533 | 0.2556 | 0.1920 | 0.0160 | 0.1010 | 4.0480 | 0.0485 | 0.1550 | 0.1926 | 0.0375 | 0.1288 | 0.0388 | 0.2664 | 0.0363 | 0.1555 | 0.2912 | 0.0080 | 0.9482 | 0.3349 | 0.0052 | -0.0912 | 0.4562 |
| clean_curl_turn_radius_z | 68 | 0.2310 | 0.0581 | 0.1784 | 0.2465 | 0.0470 | 0.4820 | 0.1510 | 3.3250 | 0.0733 | 0.0822 | 0.1227 | 0.0405 | 0.0735 | 0.0375 | 0.1093 | 0.4141 | 0.3112 | 0.0375 | 0.0890 | 0.4846 | -0.0927 | 0.4661 | 0.3510 | 0.0041 |
| clean_comeback_curl_bci | 69 | 0.1885 | 0.1208 | 0.2155 | 0.2179 | 0.1220 | 0.1560 | 0.1370 | 2.2120 | 0.1422 | 0.0890 | 0.1189 | 0.0299 | 0.0775 | 0.0241 | 0.2164 | 0.0997 | 0.0651 | 0.6672 | 0.0297 | 0.8142 | 0.3603 | 0.0032 | -0.1929 | 0.1207 |
| clean_comeback_curl_ac | 69 | 0.1776 | 0.1443 | 0.1673 | 0.1584 | -0.0490 | 0.2500 | -0.0410 | 1.9540 | 0.1673 | 0.0890 | 0.1072 | 0.0182 | 0.0446 | -0.0088 | 0.1358 | 0.3050 | 0.2556 | 0.0865 | 0.0610 | 0.6293 | 0.1126 | 0.3719 | 0.0720 | 0.5659 |
| clean_allcut_minv | 73 | 0.1519 | 0.1994 | 0.1548 | 0.1147 | 0.3550 | -0.1810 | -0.2270 | 1.5120 | 0.2233 | 0.1414 | 0.1261 | -0.0153 | 0.0778 | -0.0116 | 0.1219 | 0.3412 | 0.0888 | 0.5441 | -0.1312 | 0.2824 | 0.2399 | 0.0471 | 0.0218 | 0.8579 |
| clean_comeback_minv | 65 | 0.1532 | 0.2231 | 0.1644 | 0.1174 | 0.4540 | -0.0690 | -0.4390 | 1.3460 | 0.2510 | 0.0542 | 0.0197 | -0.0345 | -0.0102 | -0.0028 | 0.1916 | 0.1572 | 0.0981 | 0.5365 | 0.0819 | 0.5305 | 0.1444 | 0.2669 | -0.1120 | 0.3862 |

## 3. 1,000-Iteration Within-Year Permutation Tests (Top 3 Clean Candidates)
| metric | target | n | obs_F_inc | perm_p_F_inc | obs_lodo_r2 | perm_p_lodo_r2 |
| --- | --- | --- | --- | --- | --- | --- |
| clean_bci_comeback_curl_rad | sep_oe_v2 | 64 | 15.5890 | 0.0010 | 0.2919 | 0.0010 |
| clean_bci_comeback_curl_rad | sep_oe_v2_eb | 64 | 13.8880 | 0.0020 | 0.3037 | 0.0020 |
| clean_comeback_bci | sep_oe_v2 | 65 | 8.7500 | 0.0050 | 0.1082 | 0.0529 |
| clean_comeback_bci | sep_oe_v2_eb | 65 | 10.6650 | 0.0010 | 0.1905 | 0.0090 |
| clean_allcut_bci | sep_oe_v2 | 73 | 6.8840 | 0.0120 | 0.1750 | 0.0639 |
| clean_allcut_bci | sep_oe_v2_eb | 73 | 6.9820 | 0.0110 | 0.1766 | 0.1079 |
