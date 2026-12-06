# Unresolved issues and follow-ups

Ordered by importance for the paper.

## Needs a decision by the team

1. **Rename.** The paper calls the analyzer SkillFathom. Code, artifacts and this folder keep "SkillGuard" as
   instructed. The rename of the repository and code is open.
2. **Scope of the taxonomy:** privacy-impact behaviors (people search, D12) and commercial dark patterns (cost
   concealment, referral mandates). Include, or state as out of scope (PROPOSED_RULES.md, PR-12).
3. **Which population is primary.** We kept the census definition (notebook-03 eligibility) for continuity. A case
   exists for "all non-corpus skills" (V1, 13.7%), because the eligibility rule removes most of a few aggregators.
   Both are in `stats.json`.
4. **Paper figures:** the selection is suggested in FIGURES.md. Macros: `stats.json` and `population_stats.json` are
   ready for a generator. Overleaf was not touched.

## Validity work not done

5. **No human validation of full-dataset alerts.** Precision and recall come from the held-out evaluation on the
   sampled sets. A small random sample of full-release alerts (stratified by category, especially rare behaviors)
   would confirm that precision carries over.
6. **Research-corpus filter** relies on names, descriptions and paths, with a post-scan review threshold chosen after
   seeing the data. A neutral-named malicious collection would be missed; the effect is mainly on high-priority, T10
   and rare-behavior statistics.
7. **Exploratory review**: the selection is purposive; reviewer group 3 viewed scanner output before the source for 6
   G_fp skills (anchoring possible). No second rater. False-positive patterns D18/D19 rest on 4 and 2 instances.
8. **The 13k "official" sample design** is not documented well enough to reweight it; the 0.8 pp sample–full
   difference is explained descriptively, not tested.
9. **Temporal analysis** uses the 23% of skills with commit history (not random); cohort trends are confounded by
   length and composition.

## Technical

10. **Analyzer bug:** `IndexError` at `src/skillguard/engine.py:1108` for 2 skills (empty argument list). Not patched
    (frozen). Fix in the next version (PR-20).
11. **Copies:** folders of copies were never listed. Occurrence weighting assumes identical folders, which is valid for
    SKILL.md evidence (64.6% of flagged skills have only SKILL.md evidence).
12. **Canonical SQLite md5** not verified locally (the HF mirror was used). Equivalence rests on row counts, the
    mirror's export script and the exact 13k subset match.
13. The table `by_first_commit_month_std_locations.csv` is named after standard locations but contains every skill
    with history. Rename it in the next analysis revision (no effect on values).
14. Orphan sibling rows (3,040 with text, belonging to non-representative occurrences) are not scanned.

## Follow-ups that would strengthen the paper

15. Implement and evaluate PR-1, PR-2, PR-7, PR-8 and PR-13 in a V3.4 candidate on the development set. Report them
    only after a fresh held-out evaluation, never on top of the frozen results.
16. Check how many of the 165 `notebooklm` and 163 `continuous-learning-v2` contents carry the patterns of CS-1 and
    CS-2 (read-only text query).
17. Run Cisco on a random subset of full-release skills that SkillFathom flags only from prose, to test the "beyond
    code" claim with a second tool (only if the team wants new Cisco runs; not done here as instructed).
