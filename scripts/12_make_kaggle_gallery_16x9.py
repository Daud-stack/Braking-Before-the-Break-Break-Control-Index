"""Generate 1920 x 1080 (16:9) crop-safe Media Gallery figures for Kaggle."""

from __future__ import annotations

from pathlib import Path
from PIL import Image

BASE_DIR = Path(r"c:\Users\daud\Desktop\NFL Big Data Bowl 2027")
FIG_DIR = BASE_DIR / "figures"
OUT_DIR = FIG_DIR / "kaggle_gallery"

CANVAS_W, CANVAS_H = 1920, 1080
SAFE_W, SAFE_H = 1780, 980
BG_RGB = (250, 251, 253)  # Matches #FAFBFD broadcast figure background

FIGURES = [
    ("fig1_combine_blindspot_and_drift.png", "fig1_combine_blindspot_and_drift_16x9.png"),
    ("fig2_stopwatch_blindspot_ghost_trails.png", "fig2_stopwatch_blindspot_ghost_trails_16x9.png"),
    ("fig3_lodo_cv_and_translation.png", "fig3_lodo_cv_and_translation_16x9.png"),
    ("fig4_causal_mechanism_and_robustness.png", "fig4_causal_mechanism_and_robustness_16x9.png"),
    ("fig5_scouting_archetype_quadrant.png", "fig5_scouting_archetype_quadrant_16x9.png"),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for src_name, dst_name in FIGURES:
        src_path = FIG_DIR / src_name
        dst_path = OUT_DIR / dst_name
        with Image.open(src_path) as im:
            rgb_im = im.convert("RGBA")
            w, h = rgb_im.size
            scale = min(SAFE_W / w, SAFE_H / h)
            new_w = max(1, int(round(w * scale)))
            new_h = max(1, int(round(h * scale)))
            resized = rgb_im.resize((new_w, new_h), Image.Resampling.LANCZOS)

            canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), BG_RGB + (255,))
            off_x = (CANVAS_W - new_w) // 2
            off_y = (CANVAS_H - new_h) // 2
            canvas.paste(resized, (off_x, off_y), resized)
            canvas.convert("RGB").save(dst_path, format="PNG", optimize=True)
            print(f"{dst_name}: src=({w}x{h}) -> placed=({new_w}x{new_h}) at ({off_x},{off_y}) on ({CANVAS_W}x{CANVAS_H})")


if __name__ == "__main__":
    main()
