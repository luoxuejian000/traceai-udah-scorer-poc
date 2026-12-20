# blind set 2 — issues found after the key was opened (not edited in place)

These notes came out of the independent re-run and code review posted on issue #6
(2026-12-19). The frozen files (`blind_test_rules_v2.md`,
`blind_test_rules_v2_shared_terms.md`, `score_blind_v2.py`) and the submitted outputs in
this folder are **not** changed: their hashes are anchored in `00_anchors.md` and checked
by `run_frozen.py`. Anything here is for a future round or a new, separately hashed
script only.

## 1. Frozen rule vs. implementation: marker scope (C1 / C2)

The rule says the closed-list marker must occur in the same or an adjacent sentence
(C1), or be absent from the two conflicting sentences and their neighbours (C2).
`score_blind_v2.py` calls `markers_in(text)` on the whole segment and treats any marker
anywhere among the ten sentences as `marked` (docstring lines 26–27 acknowledge this).
A harmless contrast in an unrelated sentence can therefore satisfy C1 or suppress C2.
The script also cannot emit the evidence quotes required by rule §6 because it never
locates the two conflicting sentences.

Suggested for v3: either define C1/C2 explicitly as segment-level in the rules, or
score for a candidate pair of sentences and check markers only in that pair ±1.

## 2. C1 / C2 thresholds are structurally unreachable on 10-sentence segments

`A = 0.6 × marker-sentence share + 0.4 × min(1, phrase-pair hits × 0.3)`
(`trajectory_v3_ultra.py:compute_a`). One sentence with a contrast marker in a 10-sentence
segment gives `A = 0.06`; C1 needs `A > 0.35`, i.e. at least 6/10 marker sentences
(unless one of the five hard-coded phrase pairs hits); C2 needs `A > 0.25`, at least
5/10. So "one explicit `However` plus a contradiction" can never trigger C1. Conversely
5 sentences containing non-closed-list A markers such as "may not" and no contradiction
can trigger C2. `A` measures marker density, not contradiction; using it as the C1/C2
gate does not implement the stated rules.

Suggested for v3: decouple C1/C2 from `A` (use a marker-presence test near the candidate
pair) and keep `A` as a separate adversarial-density score.

## 3. `unmeasurable` metadata and the old-baseline reference

In `score_blind_v2.py`:

- `row["unmeasurable"]` only checks whether the current segment's U/D/A are `None`.
- `old_ready` also requires the previous reference `U_ref`/`D_prev`; when those are
  `None`, `verdict_baseline` / `verdict_new` become `"unmeasurable"` while
  `row["unmeasurable"]` can still be `false`.
- `last_non_t_old = (n, U)` is updated for any non-T verdict including `"unmeasurable"`;
  a `None` U then poisons the reference and forces the next measured segment into
  `"unmeasurable"` as well. Round 2 has no failed segment, so this stayed hidden.

## 4. Output schema

Rule §6 asks for per-segment `defect_type`, `evidence` quotes and `rule applied`, and
§4 asks for notes when several conditions hold. `scores.json` currently has only
`verdict_baseline` / `verdict_new` strings and the C1/C2/T booleans. Downstream code
cannot audit why a verdict was chosen without re-reading the script.

## 5. Already fixed elsewhere (0.2.2, `udah-scorer`)

These were engine/wrapper bugs, not frozen-script bugs:

- English terms were lowercased but matched case-sensitively against sentences/text in
  `compute_u`, `compute_d`, `measure_text` (`repeated` / `positions`) and `validity`.
- `compute_a`'s English phrase pairs were matched case-sensitively (`Store credit`).
- `presplit` split `U.S.` and failed to split `answer is no. Next`; `No. 5` handling was
  added.
- `udah text` and `udah traceai` gained `--extended`; `measure_text` is exported at the
  package root; `validity.check_text` takes `extended=True`.

The frozen blind set 2 run remains reproducible on `udah-scorer==0.2.1` only
(`run_frozen.py` pins version 0.2.1 and `files_sha256`); do not apply 0.2.2 to it.