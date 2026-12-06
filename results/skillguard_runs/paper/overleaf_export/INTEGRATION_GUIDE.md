# Overleaf integration guide

This folder holds everything the manuscript needs from the experiments. Every number is generated from saved results;
nothing here should be edited by hand. Written by hand: this guide. Generated: everything else (see `MANIFEST.json`).

## 1. What to upload

| Upload to Overleaf | From this folder | Notes |
|---|---|---|
| `results_macros.tex` (project root) | `results_macros.tex` | replaces the empty placeholder |
| `tables/*.tex` | `tables/` | 12 tables; each references macros from `results_macros.tex` |
| `figures/*.pdf` | `figures/` | the 14 candidate figures (vector PDF). Upload only the ones you use |

Do **not** upload: `previews/` (PNG previews for reading on GitHub), `macros.json`, `macros.csv`,
`MACRO_REFERENCE.md`, `MANIFEST.json`. They are for the team.

## 2. Preamble

```latex
\usepackage{booktabs}      % the generated tables use \toprule, \midrule, \bottomrule
\input{config}             % defines \toolname (must come before the tables are used)
\input{results_macros}     % generated numbers
```

`results_macros.tex` uses `\newcommand`, so a name clash with an existing command stops compilation with an error
instead of silently redefining it.

## 3. How to write with the macros

- **Percentages are numbers only.** Write the sign yourself: `\FullPrimaryReviewablePct\%` gives 14.5%.
- **Intervals:** `\FullPrimaryReviewableCI` gives `13.9--15.1` (en dash), in the same decimals as the matching `...Pct`.
  `...CILow` and `...CIHigh` give the bounds.
- **Counts** carry thousands separators: `\FullPrimarySkills` gives 1,622,117.
- **Spacing:** a macro followed by a word needs `{}` or `\ `: `\FullPrimarySkills{} skills`.
- **Decimals:** 1 decimal at or above 1%, 2 below 1% (0.83), 3 below 0.1% (0.059). Rounding is half up.
- **Every macro** with its meaning, value, denominator, population and source file is in `MACRO_REFERENCE.md`. Raw
  (unrounded) values are in `macros.csv` and in the comment after each definition in `results_macros.tex`.

### Prefixes: one prefix per population; never mix them in a sentence without saying so

| Prefix | Population |
|---|---|
| `\Dataset…` | the GitSkills 1.0.0 release as published |
| `\Full…` | full-release scan (all 1,877,981 representatives): execution, reproduction, runtime |
| `\FullEligible…` | eligible representatives, research corpus included |
| `\FullPrimary…` | **headline candidate A**: eligible and not research corpus (1,622,117 skills) |
| `\FullNonCorpus…` | **headline candidate B**: all non-corpus skills, frame-excluded included (1,863,746 skills) |
| `\FullCorpus…`, `\FullExcluded…` | research corpus; frame-excluded skills by reason |
| `\FullSens…` | sensitivity variants V0–V11 |
| `\Sample…` | the official 13k sample, frozen-analyzer census |
| `\SampleInFull…` | the 13k sample skills inside the full-release primary population |
| `\Initial…` | first stratified 1,000-skill comparison (main1000): Cisco, prototype V3.1 |
| `\Extended…` | second stratified 1,000-skill comparison (next1000): Cisco, MalSkills, prototypes |
| `\Dev…` | V3.3 development set (750 open skills); tuning data, not an evaluation |
| `\Heldout…` | held-out lockbox, 250 skills |
| `\Explore…` | exploratory review of 78 purposive skills; qualitative, never a prevalence |

Tool names inside macro names: `SkillFathom` = the frozen analyzer V3.3.0; `ProtoVThreeOne`, `ProtoVThreeTwo` = its
prototypes; `Cisco`; `MalSkills`. In text and tables always typeset the analyzer as `\toolname`.

### The undecided headline

Both candidates are generated. To switch in one place, add to `config.tex`:

```latex
\newcommand{\HeadlineReviewablePct}{\FullPrimaryReviewablePct}     % or \FullNonCorpusReviewablePct
\newcommand{\HeadlineSkills}{\FullPrimarySkills}                   % or \FullNonCorpusSkills
```

Note that only candidate A has a bootstrap CI (`\FullPrimaryReviewableCI`). For candidate B no interval was computed,
so `\FullNonCorpusReviewableCI` does not exist; quote B without an interval or compute one first. The difference is
`\FullPrimaryMinusNonCorpusReviewablePP` percentage points.

## 4. Example replacements

The current manuscript still uses the 13k sample numbers. Suggested replacements (adapt the wording; the macro choice is
the point). Sample-based statements that should stay sample-based use the `\Sample…` macros.

**Abstract**

```latex
We analyze all \FullRepresentativeSkills{} distinct skills in GitSkills with \toolname{}.
In the \FullPrimarySkills{} eligible skills, \FullPrimaryReviewablePct\% (95\% CI \FullPrimaryReviewableCI\%)
contain a reviewable security-relevant behavior and \FullPrimaryAgentSpecificPct\% an agent-specific one;
\FullPrimaryEvidenceNotCodePct\% of the evidence lies outside executable code.
On \HeldoutSkills{} held-out skills, \HeldoutSkillFathomRelevantPct\% of \toolname{} alerts were security-relevant, versus
\HeldoutCiscoRelevantPct\% for Cisco and \HeldoutMalSkillsRelevantPct\% for MalSkills.
```

**Methodology (dataset and populations)**

```latex
GitSkills contains \DatasetOccurrences{} SKILL.md occurrences in \DatasetRepositories{} repositories,
which reduce to \DatasetRepresentativeSkills{} distinct contents. \toolname{} \FullAnalyzerVersion{}
(sha256 \texttt{\FullAnalyzerShaShort}) scanned \FullScannedSkills{} of them; \FullFailedScans{} failed with an
analyzer error. We exclude \FullExcludedSkills{} skills whose package composition is unknown
(\FullExcludedTruncatedSkills{} with truncated folder listings) and \FullCorpusEligibleSkills{} eligible skills
from \FullCorpusRepositories{} research-corpus repositories, leaving \FullPrimarySkills{} skills in
\FullPrimaryRepositories{} repositories.
The full scan took \FullScanWallHours{}~h on \FullScanWorkers{} workers (\FullScanMeanMsPerSkill{}~ms per skill),
and reproduced the \SampleSkills{}-skill census exactly (\FullReproDifferingSkills{} differences).
For comparison, we ran Cisco on \InitialSkills{} and \ExtendedSkills{} stratified skills and evaluated all tools on
\HeldoutSkills{} held-out skills (\HeldoutAlertsAssessed{} alerts; recall audit of \HeldoutRecallBehaviors{}
security-relevant behaviors in \HeldoutRecallAuditSkills{} skills). Labels are blind and AI-assisted
(Cohen's $\kappa$ = \HeldoutRaterKappaDetection{} for detection on \HeldoutRaterItems{} double-labelled alerts).
```

**Results**

```latex
Autonomy and oversight (T2) is the largest category (\FullPrimaryCatTTwoPct\%), followed by agent environment
and persistence (T3, \FullPrimaryCatTThreePct\%). \FullPrimaryFlaggedAgentSpecificSharePct\% of flagged skills show an
agent-specific behavior, and only \FullPrimaryFlaggedCodeEvidenceSharePct\% have any code-level evidence.
\FullPrimaryRepoLevelReviewablePct\% of repositories contain a flagged skill.
Flag rates rise from \FullPrimarySkillMdOnlyReviewablePct\% for SKILL.md-only skills to
\FullPrimaryScriptsReviewablePct\% for skills with scripts.
Across the population variants the rate stays within
\FullSensPopulationVariantsMinReviewablePct--\FullSensPopulationVariantsMaxReviewablePct\%
(repository-weighted: \FullPrimaryReviewableRepoWeightedPct\%).
The 13k sample gives \SampleReviewablePct\% (\SampleReviewableCI\%),
\FullMinusSampleReviewablePP{} points below the full release.
On the held-out set, \toolname{} alerts were correct in \HeldoutSkillFathomCorrectPct\%
(\HeldoutSkillFathomCorrectCI\%) of cases; recall was \HeldoutSkillFathomRecallCount/\HeldoutRecallBehaviors{}
for \toolname, \HeldoutCiscoRecallCount/\HeldoutRecallBehaviors{} for Cisco and
\HeldoutMalSkillsRecallCount/\HeldoutRecallBehaviors{} for MalSkills.
When Cisco sees only SKILL.md it flags \InitialCiscoSkillMdDefaultPct\% of skills, and \InitialCiscoFullFolderDefaultPct\%
with the full folder (same configuration).
```

**Conclusion**

```latex
At full scale, roughly one in seven eligible skills (\FullPrimaryReviewablePct\%) carries a reviewable behavior,
\FullPrimaryEvidenceNotCodePct\% of it outside code: scanners that read code alone see little of it.
```

**Exploratory review** (always label it qualitative):

```latex
A read-only review of \ExploreSkills{} purposively selected skills found \ExploreDetectionGapDiscoveries{} kinds of
behavior the analyzer misses or only partly sees; in the random unflagged stratum, \ExploreUnflaggedMissed{} of
\ExploreStratumESkills{} skills had a reviewable behavior that was not reported.
```

## 5. Tables

`\input{tables/<name>}` (no extension). All use `\toolname`; none hard-codes an analyzer name.

| File | Label | Content |
|---|---|---|
| `tab_heldout_final.tex` | `tab:heldout` | **final comparison**: \toolname vs Cisco vs MalSkills on the lockbox |
| `tab_heldout_final_ci.tex` | `tab:heldout-ci` | the same alert-quality rates with 95% CIs |
| `tab_heldout_prototypes.tex` | `tab:heldout-prototypes` | **historical**: \toolname V3.1, V3.2, V3.3 on the lockbox (kept separate from the final comparison) |
| `tab_experiments.tex` | `tab:experiments` | experiments, sizes, tools, label status (`table*`) |
| `tab_dataset_flow.tex` | `tab:dataset-flow` | release to primary population, with exclusion reasons |
| `tab_category_prevalence_full.tex` | `tab:categories-full` | T1–T10 with CIs and weightings (`table*`) |
| `tab_composition_full.tex` | `tab:composition-full` | flag rates by package composition |
| `tab_evidence_location_full.tex` | `tab:evidence-full` | evidence location by category, T8 included |
| `tab_chains_full.tex` | `tab:chains-full` | chain rules |
| `tab_sample_vs_full.tex` | `tab:sample-vs-full` | 13k census vs full release, side by side |
| `tab_sensitivity_full.tex` | `tab:sensitivity-full` | V0–V11 (`table*`) |
| `tab_skillmd_vs_full_folder.tex` | `tab:skillmd-vs-folder` | SKILL.md-only vs full folder per tool |

The existing Overleaf held-out table (built from `heldout_v33/tables/tool_comparison.tex`) hard-codes
"SkillGuard V3.x" and mixes final and prototype rows; replace it with `tab_heldout_final` (and, if wanted,
`tab_heldout_prototypes` in the appendix or discussion).

## 6. Figures

All 14 candidates are in `figures/` (PDF) and `previews/` (PNG). `results/skillguard_runs/fulldataset_v33/FIGURES.md`
says which are suggested for the paper. Figures are images and cannot use `\toolname`. Two of them print the name
"SkillFathom": `fig_heldout_scanner_comparison` and `fig_skillmd_vs_full_folder`. If the name changes, edit the label
strings in `results/skillguard_runs/fulldataset_v33/figures_full.py` and rebuild with `--regenerate-figures`.

```latex
\begin{figure}[t]
  \centering
  \includegraphics[width=\linewidth]{figures/fig_category_prevalence_full}
  \caption{Behavior categories in \FullPrimarySkills{} skills (\%, 95\% CI).}
  \label{fig:categories}
\end{figure}
```

## 7. Regenerating

From the repository root, with the project's Python 3.14 virtual environment:

```bash
.venv/bin/python -I results/skillguard_runs/paper/build_paper_package.py
```

This verifies the saved statistics, then writes macros, tables, figure copies and `MANIFEST.json` here. It reruns no
scan, Cisco or MalSkills. Add `--regenerate-figures` to redraw the 14 figures from the committed tables first.
Then upload the changed files (compare `MANIFEST.json` hashes) to Overleaf.

```bash
.venv/bin/python -m unittest tests.test_paper_results -v
```

The tests check formatting, uniqueness, determinism, missing-input failures, population prefixes, that the tables
use only defined macros and `\toolname`, and that this export matches a fresh build.

If verification fails, the build stops and writes nothing; read `results/skillguard_runs/paper/VERIFICATION_REPORT.md`.
If an experiment output changes on purpose, rerun the build and commit the new export together with the data.

## 8. Cautions for the text

- Full-release and sample rates are **detector-observed**, not true prevalence. Precision comes from the held-out
  evaluation.
- Held-out, development and exploratory labels are **AI-assisted** (blind, second rater on 40 held-out alerts), not
  independently human-validated.
- Cisco and MalSkills were **not** run on the full release. Do not state that they miss anything there.
- Cisco/MalSkills held-out precision is weighted (sampled alerts); main1000/next1000 rates are design-weighted, so
  `...Flagged` counts divided by `...N` are not the reported percentages.
- `\SampleRepoLevelReviewablePct` (16.4%) and `\FullPrimaryRepoLevelReviewablePct` (31.0%) measure different things;
  do not compare them.
- The documented discrepancies and the corrections made on 2026-12-06 are listed in
  `results/skillguard_runs/paper/VERIFICATION_REPORT.md` (section K).
