# Kaggle Create Writeup Form - Ready-to-Paste Fields

Copy and paste each exact block below into the Kaggle **NFL Big Data Bowl 2027** Writeup submission UI.

---

## 1. Basic Details

- **Title** (`73 / 80` characters):
```text
Braking Before the Break: 10 Hz Combine Route Control & NFL WR Separation
```

- **Writeup URL Slug** (`kaggle.com/competitions/nfl-big-data-bowl-2027/writeups/<slug>`):
```text
braking-before-the-break-wr-separation
```

- **Subtitle** (`134 / 140` characters):
```text
Closing the 69% 3-cone opt-out gap with an equal-weight Break Control Index that boosts unseen NFL separation R^2 from 0.039 to 0.292.
```

---

## 2. Card and Thumbnail Image (`560 x 280` px, Crop-Safe Margins)

Upload this exact `560 x 280` px PNG with generous outer margins (all text and trajectories kept inside the central safe zone so Kaggle's crop UI never clips edges):
- Primary (1x exact): `figures/kaggle_card_thumbnail_560x280.png`
- Optional 2x Retina (`1120 x 560`, 2:1 ratio): `figures/kaggle_gallery/kaggle_card_thumbnail_1120x560.png`

---

## 3. Submission Track

- **Open Track ($45,000):** Select this unless your entire team consists strictly of currently enrolled undergraduate students.
- **University Track ($45,000):** Select ONLY if all team members are undergraduate students (verification may be required).

---

## 4. Media Gallery (Crop-Safe `1920 x 1080` 16:9 PNGs, Upload 1 to 5)

Upload these 5 seamless `16:9` padded PNGs from `figures/kaggle_gallery/` (every axis label, title, and footer fits comfortably inside Kaggle's gallery crop box):

1. `figures/kaggle_gallery/fig1_combine_blindspot_and_drift_16x9.png`
   - Caption: `3-cone completion across positions vs. 100% 10 Hz WR skill-drill tracking, raw Combine drift (F = 44.9), and within-(drill, year) normalization (F = 1.00).`
2. `figures/kaggle_gallery/fig2_stopwatch_blindspot_ghost_trails_16x9.png`
   - Caption: `2024 Comeback ghost trails: Luke McCaffrey (4.46s, BCI +1.00, Sep OE +0.279 yd) vs. Ja'Lynn Polk (4.52s, BCI -1.16, Sep OE -0.207 yd).`
3. `figures/kaggle_gallery/fig3_lodo_cv_and_translation_16x9.png`
   - Caption: `Out-of-sample LODO-CV R^2 jump (0.0387 -> 0.2919) and orthogonal partial linkage (r = +0.470, p = 0.00023, 1,000x perm_p = 0.0010).`
4. `figures/kaggle_gallery/fig4_causal_mechanism_and_robustness_16x9.png`
   - Caption: `Route-family specificity (breaking routes p <= 0.0486, GO route control p = 0.2905) and 8-variant sensitivity matrix (all p <= 0.0044, df = n - 9).`
5. `figures/kaggle_gallery/fig5_scouting_archetype_quadrant_16x9.png`
   - Caption: `Exploratory WR movement profiles splitting NGS Athleticism Score (median 77.0) against Combine BCI across 64 rookie receivers.`

---

## 5. Project Description

1. Open `submission/writeup.md` (under the `2,000`-word cap; `5` figures + `3` tables = `8` visuals/tables, under the `< 10` limit).
2. Paste its full Markdown content into the **Project Description** editor.
3. Replace `INSERT_PUBLIC_NOTEBOOK_URL` with the actual Public Kaggle Notebook URL after clicking **Save & Run All** on Kaggle.
4. Replace the 5 local Markdown image paths (`![...](../figures/fig1_...png)` through `fig5`) with the 5 Kaggle Media Gallery images uploaded in Step 4.
5. Verify the bottom **Word Counter** in Kaggle reads `< 2,000 Words`.

---

## 6. Attachments (Public Kaggle Notebook & Code)

1. Go to Kaggle Notebooks -> **New Notebook** -> **File -> Import Notebook** and upload:
   - `notebooks/bdb2027_wr_break_control_index.ipynb`
2. Attach the `nfl-big-data-bowl-2027` competition dataset as Input, click **Save & Run All**, verify zero errors, and change Sharing to **Public** (MIT License compatible).
3. In the Writeup **Attachments -> Project links** section, click **Add a link** and paste the URL of your Public Kaggle Notebook.
4. Optionally attach `LICENSE` under **Files** (max 100 MB; do not attach competition CSVs).

---

## 7. DOI Citation & Final Submission Checklist

- Check **Opt in to DOI creation** if you want a permanent citable DOI after judging concludes.
- Confirm **Submission Checklist** reads `5 of 5 complete` (`Title`, `Subtitle`, `Card and Thumbnail Image`, `Submission Tracks`, `Project Description`), plus attached Public Kaggle Notebook, then click **Submit** before **January 6, 2027, 11:59 PM UTC** (`Jan 7 2027 1:59` local UTC+2).
