# How to reproduce every claim in this deposit

Everything below runs from this deposit alone. No repository access, no network, and no
package installation are needed: all programs use only the Python standard library.

**Requirements.** Python 3.9 or later, GNU Make, **Bash**, and `diff`. Bash is required:
the Makefile sets `SHELL := /bin/bash` with `-eo pipefail`, so that a program which fails
while printing the expected text still fails the target. To rebuild the PDF you also need
pdfLaTeX with `amsmath`, `amssymb`, `amsthm`, `geometry`, `booktabs`, `enumitem` and
`hyperref`.

## 1. Check the deposit is intact

```sh
sha256sum -c SHA256SUMS
```

## 2. Run the verification

```sh
unzip Terras-Verification.zip
cd verification
make check-all
```

`make check-all` exits nonzero if any program fails or any stored transcript differs. On
a current laptop it takes several minutes, most of it in the first two steps of the
unconditional descent, which start from `t < 2^110000`.

Individual targets, if you would rather run them one at a time. The last two columns say
exactly which interpreter each target uses and whether it compares a stored transcript.

| target | what it checks | interpreter | transcript |
| --- | --- | --- | --- |
| `make corridors` | the unconditional certificate at `K = 16/5`, `63/20`, `6479/2000`, on Rhin's estimate | `python3 -I` | `corridors_expected.txt` |
| `make corridors-ten-thirds` | the cap `10/3`, **assuming (P)**; first runs `check-appendix-c` | `python3 -I` | `corridors_10_3_expected.txt` |
| `make corridors-conditional` | the cap `3.70`, **assuming (E)**; no part of the unconditional proof | `python3 -I` | `corridors_conditional_expected.txt` |
| `make corridors-optimized` | the same three certificates again | `python3 -I -O` | all three |
| `make check-appendix-c` | numerical ingredients of the cited proof of (P), and the 59 continued-fraction intervals | `python3 -I` | none: direct exact arithmetic |
| `make check-guards` | the regression tests, including the withdrawn quadratic rule, the reciprocal recurrence and the `--start` overrides | `python3 -I` **and** `python3 -I -O` | none: assertions in code |
| `make check-ladder` | the irrationality-exponent thresholds and the word counts | `python3 -I` | `ladder_expected.txt` |
| `make check-63-20` | the separate finite certificate at `K = 63/20` | `python3 -I` | `63_20_expected.txt` |
| `make check` | the remaining arithmetic and the worked examples; depends on `check-ladder` and `check-guards` | `python3 -I` | `expected.txt`, `word_count_expected.txt` |

Only two targets run under the optimised interpreter: `corridors-optimized`, which repeats
all three certificates, and `check-guards`, which runs its tests twice. Everything else
runs under ordinary `python3 -I` once. That is deliberate: `-O` removes `assert`
statements, so the guard tests check that no guard depends on one, and the certificates
are repeated to show the optimised interpreter changes no result.

Each target compares the program's output with a stored transcript **and** checks the
interpreter's exit status, so a program that fails while printing the expected text does
not pass.

## 3. What the programs do and do not establish

`check_corridors.py` certifies, at every step of the descent and in exact integer
arithmetic: the two bracket endpoints and their determinant, a positive lower enclosure of
the logarithmic gap, the integer seed ceiling, the inequality `K(sigma(T) + T/4) < 2^b`
with `b` least, the exact block count, and the strict decrease of the length bound. It
also certifies each row of the manuscript's Table 2 from the stated linear form, and
replays every residual seed. Precision is raised until each comparison is decided, so no
fixed term count is relied upon, and no quadratic shortcut appears anywhere.

The analytic reduction and the three external lower bounds on `|q log 2 - p log 3|` —
Rhin's published estimate, (P) and (E) — are **inputs**. No program in this deposit proves
any of them, and none of them is formally verified.

For (P) specifically, `check_appendix_c.py` reproduces numerical ingredients of the cited
proof — the change of variables, the valuation table, the integrality of the cleared
partial fractions at `m = 1, 3, 5`, the Cauchy constant, both residual branches — and
certifies the finite range by checking 59 consecutive continued-fraction intervals that
cover `2 <= u < 2^102`, with their orientation, unimodular determinants and coverage. It
does **not** establish the integral estimates, the valuation bounds for general `m`, or
the residual argument; those are the analytic core, and they remain external. The same
holds a fortiori for (E) and for the approximation input (A), which no program here
touches at all.

Nothing in this deposit should be read as a machine verification of the complete analytic
proof of (P), (E) or (A).

## 4. Rebuild the manuscript

```sh
unzip Terras-Source.zip
pdflatex note.tex && pdflatex note.tex
```

The bibliography is inline, so no BibTeX run is needed. The result is 15 A4 pages. TeX
versions may change line breaks and PDF metadata.
