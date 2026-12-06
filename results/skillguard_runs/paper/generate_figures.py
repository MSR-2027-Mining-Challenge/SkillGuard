"""Manuscript figures, drawn from the same verified values as results_macros.tex.

Every plotted number comes from the macro registry (macro_specs.build) or, for the evidence-location shares that have
no macro, from the committed table with the same formatting rules. Every printed value label is the macro's formatted
string, so a figure can never disagree with the text. Each figure writes a data CSV listing, per plotted value, the
macro name, raw value and printed label.

Selected manuscript figures (FIGURES.md "Yes" set, refined, plus one new figure):
  fig_categories            RQ1  categories T1-T10, 95% CIs; agent-specific / general / chains coloured separately
  fig_evidence_location     RQ1  evidence location per category incl. T8 and an all-findings row
  fig_composition           RQ3  flag and high-priority rates by package composition
  fig_skillmd_vs_folder     RQ2  SKILL.md-only vs full-folder flag rates (same-configuration Cisco rows)
  fig_heldout_comparison    RQ2  held-out alert correctness and relevance with CIs, recall as counts
  fig_headline_populations  RQ1  new: headline rates in the 13k sample, the primary population and all non-corpus
                                 skills (the two undecided headline candidates side by side)
The complete exploratory and supplementary collection (14 figures from fulldataset_v33/figures_full.py) is exported
separately by build_paper_package.py.

Figures are images and cannot use \\toolname: the analyzer's display name is TOOL_LABEL below (one place to change).

Usage (repository root): .venv/bin/python -I results/skillguard_runs/paper/generate_figures.py [--out DIR]
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

import macro_specs  # noqa: E402
from macro_specs import CATEGORY_ORDER, EVIDENCE_CODES, STRATA  # noqa: E402
from paperlib import HERE, MacroError, Registry, Sources, as_int, fmt_count, fmt_pct  # noqa: E402

TOOL_LABEL = "SkillFathom"          # display name of the analyzer in figures (\toolname in LaTeX)
DEFAULT_OUT = HERE / "overleaf_export"
MANUSCRIPT = ["fig_categories", "fig_evidence_location", "fig_composition", "fig_skillmd_vs_folder",
              "fig_heldout_comparison", "fig_headline_populations"]

# Validated categorical palette (fixed slot order) and inks, shared with fulldataset_v33/figures_full.py.
PAL = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
INK, INK2, GRID = "#191919", "#666666", "#e4e3df"
W1 = 3.5                                 # IEEE single column (in)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7, "pdf.fonttype": 42, "ps.fonttype": 42,
                     "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "svg.hashsalt": "paper", "path.simplify": False})


class Values:
    """Read plotted values from the registry and log every one for the figure's data CSV."""

    def __init__(self, reg: Registry):
        self.by = {m.name: m for m in reg.macros}
        self.rows: list[dict] = []

    def get(self, name: str, what: str = "") -> tuple[float, str]:
        if name not in self.by:
            raise MacroError(f"figure uses undefined macro \\{name}")
        m = self.by[name]
        label = m.formatted.replace("{,}", ",")
        self.rows.append({"element": what or name, "macro": "\\" + name, "raw": m.raw, "label": label})
        return m.raw, label

    def ci(self, base: str, what: str = "") -> tuple[float, float]:
        lo, _ = self.get(base + "CILow", (what + " CI low") if what else "")
        hi, _ = self.get(base + "CIHigh", (what + " CI high") if what else "")
        return lo, hi

    def computed(self, what: str, raw: float, label: str, source: str) -> None:
        self.rows.append({"element": what, "macro": "", "raw": raw, "label": label, "source": source})


def style(ax, grid="x"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(labelsize=6.5, length=2)
    if grid:
        getattr(ax, f"{grid}axis").grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


def save(fig, out: Path, name: str, V: Values) -> None:
    (out / "figures").mkdir(parents=True, exist_ok=True)
    (out / "previews").mkdir(parents=True, exist_ok=True)
    (out / "figure_data").mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "figures" / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02,
                metadata={"CreationDate": None, "Producer": None, "Creator": None})
    fig.savefig(out / "previews" / f"{name}.png", dpi=300, bbox_inches="tight", pad_inches=0.02,
                metadata={"Software": None})
    plt.close(fig)
    fields = ["element", "macro", "raw", "label", "source"]
    with (out / "figure_data" / f"{name}.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for r in V.rows:
            w.writerow({k: (repr(r.get(k)) if isinstance(r.get(k), float) else r.get(k, "")) for k in fields})


# ------------------------------------------------------------------------------------------------ figures
def fig_categories(reg, S, out):
    V = Values(reg)
    rows = []
    for c in CATEGORY_ORDER:
        b = "FullPrimaryCat" + macro_specs.camel(c)
        pct, label = V.get(b + "Pct", f"{c} %")
        lo, hi = V.ci(b, c)
        name, _ = V.get(b + "Label", f"{c} name")
        kind = "agent" if c in ("T1", "T2", "T3") else "chain" if c == "T8" else "general"
        rows.append((c, name, pct, lo, hi, label, kind))
    rows.sort(key=lambda r: -r[2])
    color = {"agent": PAL[0], "general": PAL[1], "chain": PAL[2]}
    fig, ax = plt.subplots(figsize=(W1, 2.45))
    y = np.arange(len(rows))
    ax.barh(y, [r[2] for r in rows], color=[color[r[6]] for r in rows], height=0.62, edgecolor="white", linewidth=1)
    ax.errorbar([r[2] for r in rows], y, xerr=[[r[2] - r[3] for r in rows], [r[4] - r[2] for r in rows]], fmt="none",
                ecolor=INK2, elinewidth=0.6, capsize=1.2)
    xmax = max(r[4] for r in rows)
    for yi, r in zip(y, rows):
        ax.text(r[4] + xmax * 0.02, yi, r[5] + "%", va="center", fontsize=6.0, color=INK)
    ax.set_yticks(y, [f"{r[0]} {r[1]}" for r in rows], fontsize=6.2, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, xmax * 1.2)
    ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(2))
    ax.set_xlabel("% of skills (95% CI)")
    style(ax)
    ax.legend(handles=[Patch(color=PAL[0], label="Agent-specific (T1–T3)"), Patch(color=PAL[1], label="General"),
                       Patch(color=PAL[2], label="Chains (T8)")], frameon=False, fontsize=6.0, ncol=3,
              loc="upper center", bbox_to_anchor=(0.3, -0.2), handlelength=1, columnspacing=1.0)
    save(fig, out, "fig_categories", V)


def fig_evidence_location(reg, S, out):
    V = Values(reg)
    ev = S.csv(f"{macro_specs.TAB}/evidence_location_by_category.csv")
    locs = list(EVIDENCE_CODES)
    short = {"Natural-language instruction": "Instruction", "Skill metadata": "Metadata",
             "Documented example": "Documented example", "Instructed command": "Instructed command",
             "Bundled configuration": "Configuration", "Executable code": "Executable code"}
    labels, shares, printed = [], [], []
    for c in CATEGORY_ORDER:
        r = ev.row(category=c)
        n = as_int(r["n"])
        if sum(as_int(r[k]) for k in locs) != n:
            raise MacroError(f"evidence row {c} does not sum to n")
        labels.append(f"{c}{'*' if c == 'T8' else ''} ({fmt_count(n).replace('{,}', ',')})")
        sh = [100 * as_int(r[k]) / n for k in locs]
        for k, x in zip(locs, sh):
            V.computed(f"{c} {k}", x, fmt_pct(x, 1), ev.ref(category=c))
        shares.append(sh)
        printed.append(fmt_pct(sh[locs.index("Executable code")], 1))
    n_all, lab_all = V.get("FullPrimaryReviewableFindings", "all findings n")
    labels.append(f"All findings ({lab_all})")
    all_vals = [V.get(f"FullPrimaryEvidence{EVIDENCE_CODES[k]}Pct", f"all {k}") for k in locs]
    shares.append([raw for raw, _ in all_vals])
    printed.append(all_vals[locs.index("Executable code")][1])
    fig, ax = plt.subplots(figsize=(W1, 2.85))
    y = np.arange(len(labels)) + np.array([0] * len(CATEGORY_ORDER) + [0.5])
    left = np.zeros(len(labels))
    for j, k in enumerate(locs):
        vals = np.array([s[j] for s in shares])
        ax.barh(y, vals, left=left, color=PAL[j], height=0.68, edgecolor="white", linewidth=0.6, label=short[k])
        left += vals
    code = locs.index("Executable code")
    for yi, s, lab in zip(y, shares, printed):
        if s[code] >= 8:
            ax.text(100 - s[code] / 2, yi, lab, ha="center", va="center", fontsize=5.2, color="white")
    ax.set_yticks(y, labels, fontsize=6.0, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("% of findings by evidence location (code share printed when ≥ 8%)")
    style(ax)
    ax.legend(frameon=False, fontsize=5.8, ncol=3, loc="upper center", bbox_to_anchor=(0.38, -0.17), handlelength=1,
              columnspacing=0.9)
    fig.text(0.0, -0.36, "* T8: locations of the member findings of chains", fontsize=5.2, color=INK2,
             transform=ax.transAxes)
    save(fig, out, "fig_evidence_location", V)


def fig_composition(reg, S, out):
    V = Values(reg)
    measures = [("Reviewable", "Any reviewable"), ("AgentSpecific", "Agent-specific"), ("General", "General"),
                ("HighPriority", "High priority")]
    names = {"scripts": "With scripts", "supporting_no_scripts": "Supporting files,\nno scripts",
             "skill_md_only": "SKILL.md only"}
    fig, ax = plt.subplots(figsize=(W1, 2.25))
    h = 0.2
    ticks = []
    for i, (key, code, _) in enumerate(STRATA):
        _, n = V.get(f"FullPrimary{code}Skills", f"{key} n")
        ticks.append(f"{names[key]}\n(n={n})")
        for j, (m, mname) in enumerate(measures):
            v, lab = V.get(f"FullPrimary{code}{m}Pct", f"{key} {mname}")
            yy = i + (j - 1.5) * h
            ax.barh(yy, v, height=h * 0.9, color=PAL[j], edgecolor="white", linewidth=0.5,
                    label=mname if i == 0 else None)
            ax.text(v + 0.3, yy, lab + "%", va="center", fontsize=5.3, color=INK)
    ax.set_yticks(range(len(STRATA)), ticks, fontsize=6.1, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, 31)
    ax.set_xlabel("% of skills in stratum")
    style(ax)
    ax.legend(frameon=False, fontsize=5.8, ncol=4, loc="upper center", bbox_to_anchor=(0.4, -0.2), handlelength=1,
              columnspacing=0.9)
    save(fig, out, "fig_composition", V)


def fig_skillmd_vs_folder(reg, S, out):
    V = Values(reg)
    rows = [("Cisco, initial 1k\ndefault analyzers", "InitialCiscoSkillMdDefaultPct", "InitialCiscoFullFolderDefaultPct"),
            ("Cisco, initial 1k\n+ behavioral analyzer", "InitialCiscoSkillMdBehavioralPct",
             "InitialCiscoFullFolderBehavioralPct"),
            ("Cisco, extended 1k*", "ExtendedCiscoSkillMdDefaultPct", "ExtendedCiscoFullFolderBehavioralPct"),
            (f"{TOOL_LABEL},\nfull release", "FullPrimarySkillMdOnlyFlagPct", "FullPrimaryReviewablePct")]
    fig, ax = plt.subplots(figsize=(W1, 2.05))
    for i, (lab, a, b) in enumerate(rows):
        va, la = V.get(a, lab.replace("\n", " ") + " SKILL.md only")
        vb, lb = V.get(b, lab.replace("\n", " ") + " full folder")
        ax.hlines(i, va, vb, color=GRID, linewidth=2.2)
        ax.scatter([va], [i], color=PAL[1], s=18, zorder=3, edgecolor="white", label="SKILL.md only" if i == 0 else None)
        ax.scatter([vb], [i], color=PAL[0], s=18, zorder=3, edgecolor="white", label="Full folder" if i == 0 else None)
        ax.text(va, i - 0.2, la + "%", fontsize=5.6, color=INK, ha="center", va="bottom")
        ax.text(vb + 0.4, i, lb + "%", fontsize=5.6, color=INK, va="center")
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=6.0, color=INK)
    ax.invert_yaxis()
    ax.set_ylim(len(rows) - 0.5, -0.75)
    ax.set_xlim(0, 18)
    ax.set_xlabel("% of skills flagged")
    style(ax)
    ax.legend(frameon=False, fontsize=5.8, ncol=2, loc="upper center", bbox_to_anchor=(0.35, -0.24))
    fig.text(0.0, -0.56, "* Extended 1k: SKILL.md only with default analyzers,\nfull folder with the behavioral analyzer. "
             "Cisco rows: design-weighted samples.", fontsize=5.0, color=INK2, transform=ax.transAxes)
    save(fig, out, "fig_skillmd_vs_folder", V)


def fig_heldout_comparison(reg, S, out):
    V = Values(reg)
    tools = [("SkillFathom", TOOL_LABEL), ("Cisco", "Cisco\nskill-scanner"), ("MalSkills", "MalSkills")]
    _, nrec = V.get("HeldoutRecallBehaviors", "recall denominator")
    fig, ax = plt.subplots(figsize=(W1, 2.0))
    x = np.arange(len(tools))
    wdt = 0.26
    for j, (m, mname) in enumerate([("Correct", "Alerts correct"), ("Relevant", "Alerts security-relevant"),
                                    ("Recall", f"Recall ({nrec} audited behaviors)")]):
        for i, (code, tname) in enumerate(tools):
            b = f"Heldout{code}{m}"
            v, lab = V.get(b + "Pct", f"{code} {mname}")
            xi = x[i] + (j - 1) * wdt
            ax.bar(xi, v, wdt * 0.92, color=PAL[j], edgecolor="white", label=mname if i == 0 else None)
            if m == "Recall":
                _, k = V.get(f"Heldout{code}RecallCount", f"{code} recall found")
                ax.text(xi, v + 2, f"{k}/{nrec}", ha="center", fontsize=5.2, color=INK)
            else:
                lo, hi = V.ci(b, f"{code} {mname}")
                ax.errorbar(xi, v, yerr=[[v - lo], [hi - v]], fmt="none", ecolor=INK2, elinewidth=0.6, capsize=1.2)
                ax.text(xi, hi + 2, lab, ha="center", fontsize=5.2, color=INK)
    ax.set_xticks(x, [t[1] for t in tools], fontsize=6.2, color=INK)
    ax.set_ylabel("%")
    ax.set_ylim(0, 112)
    style(ax, "y")
    ax.legend(frameon=False, fontsize=5.6, ncol=2, loc="upper center", bbox_to_anchor=(0.45, -0.25), handlelength=1)
    save(fig, out, "fig_heldout_comparison", V)


def fig_headline_populations(reg, S, out):
    V = Values(reg)
    pops = [("Sample", "13k sample (census)", PAL[3], True),
            ("FullPrimary", "Full release: eligible, non-corpus", PAL[0], True),
            ("FullNonCorpus", "Full release: all non-corpus", PAL[1], False)]
    measures = [("Reviewable", "Any reviewable"), ("AgentSpecific", "Agent-specific"), ("General", "General"),
                ("HighPriority", "High priority")]
    fig, ax = plt.subplots(figsize=(W1, 2.15))
    for i, (m, mname) in enumerate(measures):
        for j, (p, pname, col, has_ci) in enumerate(pops):
            v, lab = V.get(f"{p}{m}Pct", f"{pname} {mname}")
            yy = i + (j - 1) * 0.24
            if has_ci:
                lo, hi = V.ci(f"{p}{m}", f"{pname} {mname}")
                ax.hlines(yy, lo, hi, color=col, linewidth=1.0)
            else:
                hi = v
            ax.scatter([v], [yy], color=col, s=14, zorder=3, edgecolor="white", linewidth=0.5,
                       marker="o" if has_ci else "D", label=pname if i == 0 else None)
            ax.text(max(hi, v) + 0.3, yy, lab + "%", fontsize=5.2, color=INK, va="center")
    ax.set_yticks(range(len(measures)), [m[1] for m in measures], fontsize=6.3, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, 17.5)
    ax.set_xlabel("% of skills (95% CI where computed)")
    style(ax)
    ax.legend(frameon=False, fontsize=5.6, ncol=2, loc="upper center", bbox_to_anchor=(0.4, -0.2), handlelength=1,
              columnspacing=0.8)
    fig.text(0.0, -0.42, "◆ no interval computed for the all-non-corpus population", fontsize=5.0, color=INK2,
             transform=ax.transAxes)
    save(fig, out, "fig_headline_populations", V)


FIGURES = {"fig_categories": fig_categories, "fig_evidence_location": fig_evidence_location,
           "fig_composition": fig_composition, "fig_skillmd_vs_folder": fig_skillmd_vs_folder,
           "fig_heldout_comparison": fig_heldout_comparison, "fig_headline_populations": fig_headline_populations}
assert list(FIGURES) == MANUSCRIPT


def generate(reg: Registry, S: Sources, out: Path = DEFAULT_OUT) -> list[str]:
    for name, f in FIGURES.items():
        f(reg, S, out)
    return list(FIGURES)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    a = ap.parse_args()
    S = Sources()
    print(generate(macro_specs.build(S), S, a.out))


if __name__ == "__main__":
    main()
