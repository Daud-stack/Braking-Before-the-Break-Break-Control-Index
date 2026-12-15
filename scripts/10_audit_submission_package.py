"""Phase 5: Automated compliance, formatting, and reproducibility audit for BDB 2027."""

from __future__ import annotations

import json
import re
from pathlib import Path
import nbformat

BASE_DIR = Path(r"c:\Users\daud\Desktop\NFL Big Data Bowl 2027")
WRITEUP_PATH = BASE_DIR / "submission" / "writeup.md"
NB_PATH = BASE_DIR / "notebooks" / "bdb2027_wr_break_control_index.ipynb"
README_PATH = BASE_DIR / "README.md"
LICENSE_PATH = BASE_DIR / "LICENSE"
GITIGNORE_PATH = BASE_DIR / ".gitignore"
REPORT_PATH = BASE_DIR / "reports" / "phase5_submission_audit.md"


def count_markdown_tables(text: str) -> int:
    """Count Markdown tables using separator lines like | :--- | :---: |."""
    return len(re.findall(r"^\|[\s:\-\|]+\|\s*$", text, flags=re.MULTILINE))


def check_no_dashes(text: str) -> tuple[int, int]:
    """Return counts of em-dashes and en-dashes."""
    return text.count("\u2014"), text.count("\u2013")


def main() -> None:
    checks: list[dict[str, str]] = []

    def add_check(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "status": "PASS" if passed else "FAIL", "detail": detail})

    # 1. Writeup checks
    w_text = WRITEUP_PATH.read_text(encoding="utf-8")
    ws_words = len(w_text.split())
    rx_words = len(re.findall(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", w_text))
    add_check("Writeup Word Count (< 2,000)", ws_words < 2000 and rx_words < 2000, f"whitespace={ws_words}, word_tokens={rx_words}")

    fig_refs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", w_text)
    n_figs = len(fig_refs)
    n_tables = count_markdown_tables(w_text)
    total_visuals = n_figs + n_tables
    add_check("Figures + Tables Count (< 10)", total_visuals < 10, f"figures={n_figs}, tables={n_tables}, total={total_visuals}")

    missing_figs = []
    for ref in fig_refs:
        fpath = (WRITEUP_PATH.parent / ref).resolve()
        if not fpath.exists() or fpath.stat().st_size < 10_000:
            missing_figs.append(ref)
    add_check("All Embedded Figure Paths Valid", len(missing_figs) == 0, f"checked={len(fig_refs)}, missing={missing_figs}")

    has_code_blocks = "```" in w_text
    add_check("Zero Inline Code Walls in Writeup", not has_code_blocks, f"backtick_fences_found={has_code_blocks}")

    # 2. Notebook checks
    nb = nbformat.read(str(NB_PATH), as_version=4)
    nbformat.validate(nb)
    nb_src = "\n".join(c.source for c in nb.cells)
    has_kaggle_path = "/kaggle/input/nfl-big-data-bowl-2027" in nb_src
    has_raw_fallback = "extract_game_routes_from_csvs" in nb_src
    n_code_cells = sum(1 for c in nb.cells if c.cell_type == "code")
    add_check("Kaggle Notebook Valid nbformat v4", True, f"total_cells={len(nb.cells)}, code_cells={n_code_cells}")
    add_check("Kaggle Input Auto-Detection & CSV Fallback", has_kaggle_path and has_raw_fallback, f"kaggle_path={has_kaggle_path}, raw_fallback={has_raw_fallback}")

    # 3. License, README, .gitignore
    lic_text = LICENSE_PATH.read_text(encoding="utf-8")
    readme_text = README_PATH.read_text(encoding="utf-8")
    gi_text = GITIGNORE_PATH.read_text(encoding="utf-8") if GITIGNORE_PATH.exists() else ""
    add_check("MIT License Present", "MIT License" in lic_text, str(LICENSE_PATH))
    add_check("Data Directory Excluded in .gitignore", "data/" in gi_text, f"gitignore_has_data={'data/' in gi_text}")

    csv_leaks = [p.name for p in BASE_DIR.glob("*.csv")]
    add_check("No Raw Competition CSVs in Repo Root", len(csv_leaks) == 0, f"root_csvs={csv_leaks}")

    # 4. Zero em/en dash audit across deliverables
    dash_issues = []
    for p in [WRITEUP_PATH, README_PATH, LICENSE_PATH, NB_PATH, BASE_DIR / "scripts" / "09_build_kaggle_notebook.py"]:
        em, en = check_no_dashes(p.read_text(encoding="utf-8"))
        if em > 0 or en > 0:
            dash_issues.append(f"{p.name}(em={em},en={en})")
    add_check("Zero Em/En Dashes Across Deliverables", len(dash_issues) == 0, f"issues={dash_issues}")

    # 5. Canonical stats check
    stats_path = BASE_DIR / "reports" / "final_submission_stats.json"
    stats_ok = stats_path.exists()
    if stats_ok:
        st = json.loads(stats_path.read_text(encoding="utf-8"))
        lodo_bci = [r["oos_r2"] for r in st["lodo_ladder_n64"] if "Break Control" in r["model"]][0]
        stat_detail = f"n={st['cohort_summary']['modeling_cohort_n']}, lodo_r2={lodo_bci}, partial_r={st['bootstrap_cis']['partial_r']:.4f}"
    else:
        stat_detail = "Missing final_submission_stats.json"
    add_check("Verified Statistical Artifacts Present", stats_ok, stat_detail)

    all_pass = all(c["status"] == "PASS" for c in checks)

    lines = [
        "# Phase 5 Submission Compliance Audit Report",
        "",
        f"**Overall Status:** **{'ALL CHECKS PASSED' if all_pass else 'AUDIT FAILED'}**",
        "",
        "| Check | Status | Details |",
        "| :--- | :---: | :--- |",
    ]
    for c in checks:
        lines.append(f"| {c['check']} | {c['status']} | {c['detail']} |".replace("\u2014", "-").replace("\u2013", "-"))

    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    for c in checks:
        print(f"[{c['status']}] {c['check']}: {c['detail']}")
    if not all_pass:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
