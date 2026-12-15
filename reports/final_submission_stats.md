# Final Verified Submission Statistics (NFL Big Data Bowl 2027)

## 1. Cohort & Coverage
- Total Combine WRs: **107** | Modeling cohort (`>=30` sep plays, QC-clean): **64** (`+forty` subset: **59**)
- Regular-season WR route plays: **35,427** | Separation plays: **31,035**
- Raw Comeback ANOVA across years: `F = 44.9` | Year-Normalized BCI ANOVA: `F = 0.996, p = 0.375`

## 2. Ghost-Trail Case Study (2024 Matched Pair)
`{'Luke McCaffrey': {'v_entry': 8.04, 'v_min': 2.4, 'bp_max': 20.35, 'forty': 4.46, 'ngs_ath': 78, 'bci': 1.0, 'sep_oe_v2': 0.279}, "Ja'Lynn Polk": {'v_entry': 8.13, 'v_min': 3.5, 'bp_max': 33.08, 'forty': 4.52, 'ngs_ath': 79, 'bci': -1.16, 'sep_oe_v2': -0.207}}`

## 3. LODO-CV Model Ladder (n=64)
| cv_type | n | target | model | oos_r2 | oos_pearson_r | oos_pearson_p |
| --- | --- | --- | --- | --- | --- | --- |
| LODO | 64 | sep_oe_v2 | 1. Anthro + Slot + Draft Year | 0.0600 | 0.2478 | 0.0483 |
| LODO | 64 | sep_oe_v2 | 2. + NGS Athleticism Score | 0.0239 | 0.1781 | 0.1591 |
| LODO | 64 | sep_oe_v2 | 3. + Draft Capital (Overall Pick) | 0.0387 | 0.2100 | 0.0958 |
| LODO | 64 | sep_oe_v2 | 4. + Comeback Anchor (1-Drill) | 0.1044 | 0.3306 | 0.0076 |
| LODO | 64 | sep_oe_v2 | 5. + Break Control Index (2-Drill BCI) | 0.2919 | 0.5428 | 0.0000 |

## 4. LODO-CV Model Ladder (n=59, Including 40-Yd Dash & 10-Yd Split)
| cv_type | n | target | model | oos_r2 | oos_pearson_r | oos_pearson_p |
| --- | --- | --- | --- | --- | --- | --- |
| LODO | 59 | sep_oe_v2 | 1. Anthro + Slot + Draft Year | -0.0370 | 0.0470 | 0.7238 |
| LODO | 59 | sep_oe_v2 | 2. + 40-Yd Dash & NGS Athleticism | -0.0429 | -0.0059 | 0.9648 |
| LODO | 59 | sep_oe_v2 | 3. + Draft Capital (Overall Pick) | -0.0039 | 0.0878 | 0.5084 |
| LODO | 59 | sep_oe_v2 | 4. + Comeback Anchor (1-Drill) | 0.0506 | 0.2382 | 0.0692 |
| LODO | 59 | sep_oe_v2 | 5. + Break Control Index (2-Drill BCI) | 0.2262 | 0.4775 | 0.0001 |

## 5. 5x10 RepeatedKFold Ladder (n=64)
| cv_type | n | target | model | oos_r2 | oos_pearson_r | oos_pearson_p |
| --- | --- | --- | --- | --- | --- | --- |
| RKF | 64 | sep_oe_v2 | 1. Anthro + Slot + Draft Year | 0.0123 | 0.1746 | 0.0000 |
| RKF | 64 | sep_oe_v2 | 2. + NGS Athleticism Score | -0.0034 | 0.1462 | 0.0002 |
| RKF | 64 | sep_oe_v2 | 3. + Draft Capital (Overall Pick) | 0.0101 | 0.1716 | 0.0000 |
| RKF | 64 | sep_oe_v2 | 4. + Comeback Anchor (1-Drill) | 0.0668 | 0.2951 | 0.0000 |
| RKF | 64 | sep_oe_v2 | 5. + Break Control Index (2-Drill BCI) | 0.1711 | 0.4236 | 0.0000 |

## 6. Bootstrap & Permutation Summary
- Partial r: `+0.4699` (95% CI `[0.223, 0.649]`, `p = 0.00009`)
- Slope: `+0.1411` yd per +1 SD of BCI (95% CI `[0.063, 0.233]`)
- 3-Cone Opt-Outs (`n=41`): `r = +0.4486 (p = 0.0033)`
- 1,000x Permutation tests: `perm_p_F = 0.0010`, `perm_p_LODO_R2 = 0.0010`
- Combine-to-Game `apex_ac_z -> g_apex_ac`: `r = +0.2396 (p = 0.0565, n = 64)`

## 7. Route-Family & Coverage Specificity
| label | metric | n | partial_r | partial_p | ci_lo | ci_hi |
| --- | --- | --- | --- | --- | --- | --- |
| Hard-Stop Routes (Hitch/Out/In) | BCI (2-Drill) | 60 | 0.2723 | 0.0353 | 0.0021 | 0.5054 |
| Hard-Stop Routes (Hitch/Out/In) | Comeback Anchor (1-Drill) | 60 | 0.2418 | 0.0627 | -0.0305 | 0.4807 |
| Sharp Cuts (Slant/Cross/Post/Corner) | BCI (2-Drill) | 60 | 0.2866 | 0.0264 | 0.0176 | 0.5168 |
| Sharp Cuts (Slant/Cross/Post/Corner) | Comeback Anchor (1-Drill) | 60 | 0.3962 | 0.0017 | 0.1411 | 0.6021 |
| Man Coverage Snaps | BCI (2-Drill) | 59 | 0.2990 | 0.0214 | 0.0284 | 0.5287 |
| Man Coverage Snaps | Comeback Anchor (1-Drill) | 59 | 0.2386 | 0.0688 | -0.0367 | 0.4802 |
| Zone Coverage Snaps | BCI (2-Drill) | 64 | 0.4311 | 0.0004 | 0.1921 | 0.6218 |
| Zone Coverage Snaps | Comeback Anchor (1-Drill) | 64 | 0.3340 | 0.0070 | 0.0804 | 0.5469 |
| GO Routes (Negative Control) | BCI (2-Drill) | 61 | 0.1465 | 0.2599 | -0.1262 | 0.3986 |
| GO Routes (Negative Control) | Comeback Anchor (1-Drill) | 61 | -0.0894 | 0.4932 | -0.3488 | 0.1827 |

## 8. 8-Variant Statistical Robustness Matrix
| variant | n | partial_r | partial_p | ci_lo | ci_hi |
| --- | --- | --- | --- | --- | --- |
| 1. Baseline (>=30 Sep Plays) | 64 | 0.4699 | 0.0001 | 0.2386 | 0.6508 |
| 2. Drop Top-2 Cook's Outliers | 62 | 0.4847 | 0.0001 | 0.2518 | 0.6645 |
| 3. Winsorized Outcome (5%/95%) | 64 | 0.4518 | 0.0002 | 0.2168 | 0.6373 |
| 4. Rank-Normal Outcome | 64 | 0.4879 | 0.0000 | 0.2604 | 0.6640 |
| 5. Snap-Weighted WLS | 64 | 0.3729 | 0.0024 | 0.1244 | 0.5774 |
| 6. EB-Shrunk Outcome (k=50) | 64 | 0.4490 | 0.0002 | 0.2134 | 0.6353 |
| 7. Starter Volume (>=100 Plays) | 55 | 0.4446 | 0.0007 | 0.1837 | 0.6470 |
| 8. High Volume (>=150 Plays) | 51 | 0.4218 | 0.0021 | 0.1428 | 0.6387 |

## 9. Scouting Archetype Quadrant Summary
| archetype | n | mean_sep_oe | mean_yprr | mean_bci |
| --- | --- | --- | --- | --- |
| Complete Separators | 17 | 0.125 | 1.423 | 0.357 |
| Craft-First Hidden Gems | 15 | 0.069 | 0.966 | 0.484 |
| Track-Speed / Drift Risk | 16 | -0.039 | 1.249 | -0.483 |
| Contested / Physical Specialists | 16 | -0.029 | 1.320 | -0.433 |

## 10. Top 10 & Bottom 10 WRs (`>=100` Sep Plays)
**Top 10 High BCI:**
| display_name | draft_year | draft_overall_pick | forty | three_cone | ngs_athleticism_score | n_sep_plays | comeback_bci | curl_radius_z | bci | bci_pct | sep_oe_v2 | yprr | archetype |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Jayden Reed | 2023 | 50.000 | 4.450 |  | 69 | 773 | -0.237 | 4.887 | 2.325 | 100.000 | 0.033 | 2.185 | Craft-First Hidden Gems |
| Luke McCaffrey | 2024 | 100.000 | 4.460 | 6.700 | 78 | 262 | 1.001 | 0.993 | 0.997 | 95.312 | 0.279 | 1.149 | Complete Separators |
| Jake Bobo | 2023 |  |  |  | 51 | 279 | 2.149 | -0.363 | 0.893 | 93.750 | 0.029 | 1.056 | Craft-First Hidden Gems |
| Derius Davis | 2023 | 125.000 | 4.360 |  | 78 | 163 | 0.967 | 0.758 | 0.862 | 92.188 | 0.833 | 0.989 | Complete Separators |
| Ladd McConkey | 2024 | 34.000 | 4.390 |  | 82 | 855 | 1.200 | 0.301 | 0.750 | 90.625 | -0.044 | 1.929 | Complete Separators |
| Pat Bryant | 2025 | 74.000 | 4.610 |  | 65 | 258 | 0.996 | 0.427 | 0.711 | 89.062 | -0.000 | 1.340 | Craft-First Hidden Gems |
| Elijah Higgins | 2023 | 197.000 | 4.540 | 7.010 | 77 | 469 | 1.098 | 0.323 | 0.711 | 87.500 | 0.104 | 1.182 | Complete Separators |
| Tank Dell | 2023 | 69.000 | 4.490 |  | 64 | 637 | 0.258 | 1.145 | 0.702 | 85.938 | 0.168 | 1.880 | Craft-First Hidden Gems |
| Cedric Tillman | 2023 | 74.000 | 4.540 |  | 72 | 798 | 1.711 | -0.359 | 0.676 | 84.375 | -0.148 | 0.921 | Craft-First Hidden Gems |
| Jaylin Lane | 2025 | 128.000 | 4.340 | 6.750 | 95 | 156 | 0.711 | 0.249 | 0.480 | 81.250 | 0.201 | 1.210 | Complete Separators |

**Bottom 10 Low BCI:**
| display_name | draft_year | draft_overall_pick | forty | three_cone | ngs_athleticism_score | n_sep_plays | comeback_bci | curl_radius_z | bci | bci_pct | sep_oe_v2 | yprr | archetype |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Chimere Dike | 2025 | 103.000 | 4.340 | 6.820 | 90 | 339 | -1.732 | -0.793 | -1.262 | 1.562 | -0.079 | 1.099 | Track-Speed / Drift Risk |
| Ja'Lynn Polk | 2024 | 37.000 | 4.520 |  | 79 | 195 | -1.463 | -0.850 | -1.156 | 3.125 | -0.207 | 0.367 | Track-Speed / Drift Risk |
| Puka Nacua | 2023 | 177.000 |  |  | 56 | 1200 | -1.647 | -0.239 | -0.943 | 4.688 | -0.350 | 3.256 | Contested / Physical Specialists |
| Isaiah Williams | 2024 |  | 4.630 | 6.750 | 61 | 180 | -1.633 | 0.235 | -0.699 | 6.250 | -0.176 | 0.917 | Contested / Physical Specialists |
| Roman Wilson | 2024 | 84.000 | 4.390 |  | 78 | 138 | -2.410 | 1.027 | -0.692 | 7.812 | 0.218 | 1.114 | Track-Speed / Drift Risk |
| Ryan Flournoy | 2024 | 216.000 | 4.440 |  | 84 | 323 | -0.967 | -0.401 | -0.684 | 9.375 | -0.068 | 1.644 | Track-Speed / Drift Risk |
| Trey Palmer | 2023 | 191.000 | 4.330 |  | 76 | 534 | -0.659 | -0.611 | -0.635 | 10.938 | 0.079 | 0.927 | Contested / Physical Specialists |
| Rakim Jarrett | 2023 |  | 4.440 |  | 77 | 120 | -0.871 | -0.286 | -0.578 | 12.500 | -0.190 | 1.314 | Track-Speed / Drift Risk |
| Jack Bech | 2025 | 58.000 |  | 6.840 | 75 | 155 | -0.167 | -0.981 | -0.574 | 14.062 | -0.187 | 1.224 | Contested / Physical Specialists |
| Quentin Johnston | 2023 | 21.000 |  |  | 73 | 1122 | -0.827 | -0.297 | -0.562 | 15.625 | -0.058 | 1.426 | Contested / Physical Specialists |
