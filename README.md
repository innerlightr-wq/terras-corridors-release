# Exception-Free First Coefficient Crossings in Bounded Collatz Corridors

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25736489.svg)](https://doi.org/10.5281/zenodo.25736489)
[![Hexagon](https://img.shields.io/badge/Hexagon-2612.11623v1-1f6feb)](https://hexagonmath.org/2612.11623v1)

**Elias De Jesús** · Independent Researcher · [ORCID 0009-0007-0190-9143](https://orcid.org/0009-0007-0190-9143)

Companion repository for the preprint, published on 29 December 2026 at
**<https://doi.org/10.5281/zenodo.25736489>** (Zenodo, the persistent record) and as
**[hexagon:2612.11623v1](https://hexagonmath.org/2612.11623v1)** (Hexagon Mathematics).
Both carry the same manuscript under CC BY 4.0; Hexagon's copy adds its identifier to the
title page. Neither is peer reviewed. This repository holds the manuscript source, the
verification programs and their expected transcripts.

> Both published records carry the manuscript PDF. The verification programs and expected
> transcripts live here, in [`verification/`](verification/), and reproduce every finite
> claim of the paper without network access.

## The question

For the shortcut Collatz map `T(n) = n/2` at even inputs and `T(n) = (3n+1)/2` at odd
inputs, let `d_i` count the odd inputs among the first `i` steps and put
`rho_i = 3^{d_i}/2^i`. Let `tau` be the first positive time at which `rho_tau < 1`.
Terras's coefficient stopping time conjecture asks whether the orbit has then fallen
below its start, that is whether `T^tau(m) < m`. A *failure* is a starting integer
`m >= 2` with `tau` finite and `T^tau(m) >= m`.

This work bounds the *coefficients* along the way. Write

    F_K = { m >= 2 : tau < infinity, T^tau(m) >= m, and 1 <= rho_i <= K for all i < tau }

for the failures whose preceding coefficients stay in the corridor `[1, K]`. The results
below show `F_K` is **empty** — not merely finite — for three caps, with no bound on the
number of odd runs and no bound on the size of `m`.

## Results

| | cap `K` | status | certificate |
| --- | --- | --- | --- |
| **Theorem 11** | `6479/2000 = 3.2395` | **unconditional**, on Rhin's published estimate for `\|q log 2 − p log 3\|` | 10 rows, `t <= 18`, `m <= 38` |
| **Theorem 12** | `10/3` | **conditional on (P)**, an explicit logarithmic estimate from rStation paper 181, Appendix C | 9 rows, `t <= 18`, `m <= 38` |
| **Theorem 13** | `37/10 = 3.70` | **conditional on (E)**, a separate explicit effective estimate stated in the paper | 14 rows, `t <= 77`, `m <= 1417` |

Each certificate ends in a direct replay of the remaining seeds: 32 descents and 5 exits
above the cap for the first two, 1277 and 139 for the third, with no failure in any case.

(P) and (E) are taken from unrefereed preprints and are stated as hypotheses. Theorem 11
uses neither. The three certificates rest on different inputs and are kept apart
throughout the paper.

## How the proof works

Three ingredients, iterated against each other.

1. **A rational approximation from a failure.** A failure forces a reduced `p/q` with
   `q <= t` and `0 < log_3 2 − p/q < 1/(4m log 3)`. A lower bound on `|q log 2 − p log 3|`
   then bounds the starting integer in terms of the admissible length, `m < A t^R`.
2. **An exact count of the admissible parity blocks.** For `3 <= K < 9/2` the binary words
   of length `b` whose prefix coefficients stay within a factor `K`, counted by the
   position of their minimum, number exactly `sum_i 2^(sum_j e(j) − 1)` where `e` marks
   the eligible dates of the rotation by `1 − log_3 2`. This is checked against direct
   enumeration.
3. **A certified Farey descent.** A bracket `a/d < log_3 2 < c/e` with `cd − ae = 1` and
   `d + e > T` converts a bound on the length into a bound on the seed; the block count
   then converts that back into a shorter length. Iterating, with the bracket recertified
   at every step and precision raised until each comparison is decided, drives the
   admissible length down to a small number, after which finitely many seeds are replayed.

A separate asymptotic criterion is recorded: if `mu(log_3 2) <= M` and `M h(K) < 1` for a
fixed `1 <= K < 6`, where `h(K)` is the growth rate of the admissible parity words, then
`F_K` is finite. That criterion locates no exceptions and gives no numerical bound on
them; it explains the shape of the caps above.

## Scope and limitations

* **The Collatz conjecture and Terras's coefficient stopping time conjecture remain
  open.** These results concern failures whose preceding coefficients stay in a bounded
  corridor. They say nothing about orbits with no crossing at all.
* Theorems 12 and 13 are conditional, on estimates from unrefereed preprints that this
  work does not prove. Their status is stated wherever they appear.
* The programs certify the finite statements. The analytic arguments, and the external
  estimates, are not machine-verified. No independent human referee report and no formal
  verification of the manuscript exists.
* The corridor consequence for cycles — every nontrivial positive cycle `C` of the
  shortcut map has `max(C)/min(C) > 3.2395`, and `> 10/3` under (P) — is weaker than, or
  equal to, bounds already reported in the literature. No priority or record is claimed
  for it, nor for the individual ingredients above. See the literature discussion in the
  paper.

## Reproducing the verification

Needs Python 3.9 or later, GNU Make, Bash and `diff`. No network access, no installation:
every program uses only the Python standard library.

```sh
make check-all
```

That runs every check, including all three corridor certificates under both the ordinary
and the optimised interpreter, and exits nonzero if any program fails or any stored
transcript differs. It takes several minutes, most of it in the first steps of the
unconditional descent, which start from `t < 2^110000`.

Individual targets are documented in [`verification/README.md`](verification/README.md),
which states for each one which interpreter it uses and which transcript it compares.

To rebuild the manuscript:

```sh
make paper
```

## Repository layout

```
manuscript/     note.tex, note.pdf   the published manuscript and its source
verification/   the checkers, expected transcripts, README and MIT licence
docs/           mathematical dependencies, the K = 63/20 supplement,
                and the record of a withdrawn assumption
Makefile        check-all, paper, archives
CITATION.cff    citation metadata for both published records
LICENSE         CC BY 4.0, covering the manuscript and documentation
NOTICE.md       which licence covers which part, and third-party attribution
```

## Mathematical dependencies

[`docs/DEPENDENCIES.md`](docs/DEPENDENCIES.md) lists, statement by statement, what each
result rests on and what the programs do and do not establish. In summary:

* **Rhin's estimate** `|b0 + b1 log 2 + b2 log 3| >= B^-13.3` for `B = max(|b1|,|b2|) >= 2`,
  published, quoted here from Waldschmidt and from Rozier–Terracol.
* **(P)**, used only by Theorem 12: an estimate from rStation paper 181, Appendix C. Its
  numerical ingredients and its finite continued-fraction range are checked here; its
  analytic core is external.
* **(E)**, used only by Theorem 13: an estimate from a separate unrefereed preprint, not
  checked here.
* **(A)**, an irrationality-exponent input used only in the asymptotic ladder and the
  partial-map section.

[`docs/CORRECTION-2026-12-28.md`](docs/CORRECTION-2026-12-28.md) records an assumption
used in an earlier revision of this work and withdrawn: a quadratic bound on the seed
ceiling, which no cited result supports and which is false at `T = 380994`. The
conclusions were unaffected; a permanent regression test guards against its return.

## Citing

Cite the Zenodo record, which carries the persistent identifier:

> Elias De Jesús. *Exception-Free First Coefficient Crossings in Bounded Collatz
> Corridors.* Zenodo, 29 December 2026. doi:10.5281/zenodo.25736489.
> Also available as Hexagon preprint hexagon:2612.11623v1.

BibTeX:

```bibtex
@misc{dejesus2026corridors,
  author       = {Elias De Jes\'us},
  title        = {Exception-Free First Coefficient Crossings in Bounded
                  {C}ollatz Corridors},
  year         = {2026},
  month        = dec,
  publisher    = {Zenodo},
  howpublished = {Zenodo, \url{https://doi.org/10.5281/zenodo.25736489}},
  doi          = {10.5281/zenodo.25736489},
  url          = {https://doi.org/10.5281/zenodo.25736489},
  note         = {Also available as Hexagon preprint hexagon:2612.11623v1,
                  \url{https://hexagonmath.org/2612.11623v1}.
                  Preprint; not peer reviewed.}
}
```

Hexagon supplies its own entry, keyed `hexagon:2612.11623v1`, on the record page.

Machine-readable metadata is in [`CITATION.cff`](CITATION.cff).

## Licensing

| Part | Licence |
| --- | --- |
| Manuscript, mathematical exposition and documentation | [CC BY 4.0](LICENSE) |
| Verification software, Python programs and Makefiles | [MIT](verification/LICENSE) |

Copyright (c) 2026 Elias De Jesús. See [NOTICE.md](NOTICE.md) for which licence covers
which part and for the third-party attribution review.
