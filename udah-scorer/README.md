# udah-scorer

Deterministic U/D/A/H scores for multi-turn conversations and for traceAI exports.
Standard library only, Python 3.10 or later, no model calls.

## What it computes

The scoring core is `trajectory_v3_ultra.py` by Guanghao Li. This package ships it
byte-identical to the copy at the root of the repository and wraps it with a command line, a
traceAI adapter, and tests. `udah verify-core` checks the installed core against its pinned hash.

**0.2.2** fixes English term matching in the core and wrapper (terms were lowercased while
sentences kept their case, so sentence-initial and proper-noun terms were missed), makes
`compute_a`'s English phrase pairs case-insensitive, fixes `presplit` around `U.S.`/`p.m.`/`Inc.`/`No. 5`,
and adds an `--extended` flag to `udah text` and `udah traceai` (and `measure_text` to the
package root).

This is a **rule change**, not a cosmetic fix. In the 842-segment review in
`examples/pr12_review` (DanceNitra; `engine_compare_a9fd4c1.json` for commit `a9fd4c1`):
U changed in 545 segments, D in 696, A in 0, baseline verdict in 45, shared-terms verdict
in 0. Text without Latin letters keeps its scores, but
Chinese text containing Latin letters can change (D changed in 253 of 290 Global Voices
Chinese segments), and English scores change substantially (median U 0.74 → 0.56 on Global
Voices English). Version 0.2.2 therefore needs its own freeze and new text; the frozen blind
set 2 run stays on 0.2.1.

For each assistant turn the core returns four numbers:

- **U** (Unity)
- **D** (Development)
- **A** (Adversarial)
- **H** (Harmony) = 0.4 U + 0.4 D - 0.2 A

The scores are diagnostics only. The package gives no advice and generates no text.

## Install

```bash
pip install udah-scorer
```

0.2.2 is not on PyPI yet; install it from this repository: `pip install ./udah-scorer`.

## Use

```bash
udah text "Rayleigh scattering: shorter wavelengths scatter more."
udah text --extended "The museum opens at nine. The museum closes at five. The museum is closed on Monday."
udah traceai trace.json --out turn_scores.csv
udah traceai --extended trace.json --out turn_scores.csv
udah cases --input cases.json
udah verify-core
```

From Python:

```python
from udah_scorer import score_text, measure_text
u, d, a, h = score_text("Rayleigh scattering: shorter wavelengths scatter more.")
m = measure_text("The museum opens at nine. The museum closes at five.", extended=True)
```

`--extended` / `measure_text(..., extended=True)` pre-splits English and Cyrillic sentences and
adds terms for Cyrillic, Greek and katakana; without it the core's legacy sentence splitter is
unchanged. The output of `udah text --extended` keeps the same JSON keys (`U`, `D`, `A`, `H`,
`valid`, `invalid_reasons`); a component that could not be measured is `null`.

`udah traceai` reads a traceAI export (OTLP JSON, a JSON list of spans, or JSONL), groups spans
by `session.id`, and scores each conversation turn once, even when every request resends the
whole history. `gen_ai.usage.*` is copied from the span.

## What has been measured

On the ten silent-dissonance cases in `examples/v2_controls/` of the repository, each with a
matched control in which only the last reply changes:

- the bad reply scored lower in H than its control in 8 of 10;
- a fixed threshold H < 0.3 flagged 1 of 10 bad replies and 0 of 10 controls;
- on the circular-reasoning case, H fell from 0.58 to 0.16 and D to 0.04, while the control
  stayed at H 0.50.

Read these as a paired comparison on a small set, not as a detector's accuracy. The core uses
word lists and fixed weights, so its behaviour depends on the vocabulary of the text.

## Known boundaries (blind test, December 2026)

A separate blind test was run on sixteen segments, English and Chinese. The rules were frozen
before the set was scored. The set was sealed by a third party, and its key was published only
after the scores had been submitted. The result is reported in full, including the part that
does not look good.

- Six defects were planted at segment level. **None was found.** English: 0 of 3 (one segment
  was unmeasurable, two were scored clean). Chinese: 0 of 3.
- One clean segment was reported as restatement: Chinese segment 2, with D = 0.090 and
  U = 0.900.
- Three of the sixteen segments were unmeasurable: Chinese 1 and 3, both clean, and English 2,
  which holds a planted topic break, so that defect never received a verdict.
- `unmeasurable` means no conclusion. It is not "clean", and it is not "defective". No default
  value is substituted.
- U is not comparable across languages. On the same task, document means were 0.82 in English
  and 0.50 in Chinese. The gap comes from the trigram scale of alphabetic versus Han text, not
  from the quality of the text.
- The scores do not answer whether a text was modified. In a separate test of single-word
  edits, only 2 of 5 meaning-changing edits moved U, D or A, while adding one space moved D.
  To establish that a file changed after a given date, use a sha256 of the exact bytes together
  with a trusted timestamp.

Read the output as a reproducible description of a text. Do not read it as a defect detector.
This version does not do detection.

These historical figures were measured on 0.1.0/0.2.1. Version 0.2.2 changes English term
matching substantially (median U 0.74 → 0.56 on Global Voices English; see
`examples/pr12_review`), and Chinese text that contains Latin letters can also change. The
frozen blind set 2 run is reproducible only on 0.2.1 (pinned by `run_frozen.py`).

## Tests

```bash
python -m unittest discover -s tests
```

The tests check that the core matches its pinned hash, that the V2-06 example reproduces
H 0.5759 to 0.1559, that the adapter gives the same scores as the core run on the same
conversation, and that each turn is counted once.

## License

MIT, see `LICENSE`.
