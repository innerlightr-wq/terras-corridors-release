# Numerical verification

Run `make check` in the repository root with Python 3.9 or later. The checks use only the Python standard library. They compare the program output with stored transcripts and fail if a program fails or a transcript differs.

## Original arithmetic and example tests

Run these two commands in the verification directory to inspect the original tests separately.

```sh
python3 certify.py
python3 examples.py
```

Both should exit with status zero. A failed check raises an exception even when Python runs with optimization enabled. The following command also compares the combined output against the included transcript on a Unix-like system.

```sh
(python3 certify.py && python3 examples.py) | diff -u expected.txt -
```

## What the numerical certificate covers

`certify.py` uses exact fractions. For a rational argument $x\ge 1$ it sets $z=(x-1)/(x+1)$ and uses

$$
S=2\sum_{j=0}^{39}\frac{z^{2j+1}}{2j+1},\qquad
S\le\log x\le S+\frac{2z^{81}}{81(1-z^2)}.
$$

The upper bound replaces every denominator in the tail by 81 and sums a geometric series. The interval operations retain rational endpoints. Displayed endpoints are rounded outwards to 12 decimal places after each exact comparison.

| Function | Arithmetic verified |
| --- | --- |
| `grid` | Coprimality and error for $31867/50508$ and the frequency tolerance from $N\ge2^{40}$. |
| `row` | Cap bounds, eligibility inequalities, pair savings, the coefficient of $s$ and the additive overhead for each of the two powers. |
| `counting` | At $s_0=262144$ the gap is $9.70016$. Its derivative is positive there. The two comparisons that extend to all larger $s$ use increasing derivatives, as detailed below. |
| `restricted` | The YAH rise threshold, the entropy estimate at $0.7095$, the exponent of the additive correction, the seed exponent and the occupancy exponent $0.999915$. |
| `escape` | Shortcut growth and binary entropy estimates used for summability. |

For the large-length step, $s=\log_2 t$. The functions $2^{s-1}-\beta s-5$ and $0.00014s-\log_2 s-9$ have positive second derivative for $s>0$. The script checks their values and first derivatives at $s_0$. The cell bound uses the remaining linear inequality $4(\beta s+6)\le9s$. For the entropy step, the proof uses that $H_2(p)$ decreases above $1/2$, so an upper bound at $p=0.7095$ suffices for the larger YAH threshold.

## What the finite examples cover

`examples.py` runs separate consistency tests.

* **Shortcut.** Iterate one positive representative of each class modulo $2^{12}$. Check parity uniqueness, the ordinary and shifted products and the affine identity on segments starting at offsets 0, 1 and 6. A repeated state must close a segment with multiplier below one.
* **Phases.** At each length 1 through 12 and for each cap, include every cut and one sample inside each arc. The coordinate $x=3^\theta$ makes these samples rational. Compare direct coefficient paths with paths obtained from lifts, including the initial lift, and check the adjacent-pair count.
* **YAH.** For all $2^{10}$ branch words of length 10, solve the affine endpoint congruence and replay two representatives from their actual residues. Check the shortcut coordinate $6n+1$, product, additive term and normalized state. The prefixes above one are checked for distinctness.

The examples are independent of the numerical certificate. Neither script proves the analytic argument, verifies an external irrationality-exponent theorem or bounds the denominators of its exceptional approximations. The counting threshold $t=2^{262144}$ is the start of an estimate. The programs do not enumerate trajectories to that length.

## Word count and threshold scripts

`verify_word_count.py` tests the exact count of Section 3 against direct enumeration. At six rational caps in the paired range it compares the closed form with every binary word through depth 16, and with a recursion on the actual coefficient through depth 4096. It also covers the exact changes of the eligibility and pair thresholds by a finite partition through depth 64.

`certify_threshold.py` certifies decimal brackets for $w^\star$, $K^\star$, $h(23/4)$ and $1/h(23/4)$ using rational enclosures.

```sh
python3 verification/verify_word_count.py
python3 verification/certify_threshold.py
(python3 verification/verify_word_count.py && python3 verification/certify_threshold.py) \
  | diff -u verification/word_count_expected.txt -
```

These are finite consistency checks. The proof of the exact count and of its limiting rate is in the manuscript, and neither script establishes the limit.

## Irrationality exponent thresholds and smaller caps

Run `make check-ladder` at the repository root. The script `check_ladder.py` brackets each of the five roots of $M h(K)=1$ in an interval of width $10^{-16}$. It evaluates rational bounds for $h$ on either side of each root and checks that the example cap lies below the lower endpoint. It takes the values of $M$ as inputs. The root tests certify neither external theorems nor equality cases.

The same program compares exact counts for $3\le K\le 9/2$ with a recurrence on integer powers of three for all lengths 1 to 60. Its 51 test cases consist of 24 boundaries, 23 midpoints and four example caps. At the join, the initial pair is forced. All 3,060 comparisons use integer or rational arithmetic. The transcript is `ladder_expected.txt`.

## Exception-free narrow corridors

`check_corridors.py` certifies the exception-free statements of the manuscript, with
`farey.py` supplying the certified Farey machinery. Together they are a self-contained
implementation: they import nothing from the other checkers and share no code with the
reference verifier supplied with the external review.

Every quantity is an exact integer or `Fraction`. Failures raise `ArithmeticError`
through a `need()` helper rather than `assert`, so `python3 -O` cannot mask them.
Logarithms are scaled integers, `lo <= 2**B * ln x <= hi`, from the series
`ln((w+u)/(w-u)) = 2*sum_j (u/w)^(2j+1)/(2j+1)`; the precision `B` doubles until every
comparison in a step is decided, so no fixed term count is relied upon.

The program checks, in order:

* **the regression at `T = 380994`** — the certified ceiling is `1170383238475`, which
  exceeds `T*T = 145156428036`; the withdrawn quadratic shortcut would select block
  length 39 where 42 is required. Any implementation that caps the ceiling at `T^2`
  fails this test;
* **the exact minimum-normalised block count** against direct enumeration of all binary
  words at four caps through length 12;
* **the cutoff exponent** of each row of the manuscript's Table 2, from the stated linear
  form: the constant, `K(A + 1/4) < 2^J`, `N >= t/2`, `4(b+1) <= Ds`, the rotation grid
  `|alpha - u/v| < v^-2`, the eligible-fraction bound `w + 3/v + (RS+1+J+v)/2^(S-1) < H`, the
  entropy contradiction at `s = S` and the slope condition that extends it to `s > S`;
* **every descent step**, certifying (1) strict rational endpoints bracketing `log_3 2`,
  (2) positive denominators, (3) the unimodular determinant `cd - ae = 1`, (4) `d + e > T`,
  (5) a positive lower enclosure of `log 2 - (a/d) log 3`, (6) the resulting integer seed
  ceiling, (7) `K(M + T/4) < 2^b` with `b` least, (8) the exact count `|U_b(K)|`, and
  (9) strict decrease of the length bound. The per-step certificate is printed;
* **every residual seed**, replayed with exact integers; a seed unresolved within 25 steps
  aborts the program.

There is no quadratic shortcut anywhere: the ceiling is always the certified Farey
ceiling. The Farey bracket is discovered by the Euclidean algorithm run on both endpoints
of the enclosure, accepting a partial quotient only when the two endpoints agree, and the
pair is then re-verified against the enclosure; the discovery route is never trusted.

`appendix_c_bands.py` holds the finite continued-fraction certificate; `check_appendix_c.py`
imports it, so the guard tests exercise the shipped code. Together they check numerical
ingredients of the cited proof of (P), the
external estimate assumed for the cap 10/3: the reduction, the valuation table, the
integrality of the cleared partial fractions at m = 1, 3, 5, the Cauchy constant, both
residual branches, and the 59 consecutive continued-fraction bands covering
2 <= q < 2^102, with their orientation, determinants and coverage. It does **not** check
the integral estimates, the valuation bounds for general m, or the residual argument;
those are analytic inputs. (P) is a hypothesis, not a result proved here.

```sh
make corridors                 # unconditional: K = 16/5, 63/20, 6479/2000
make corridors-ten-thirds      # K = 10/3, ASSUMING the external estimate (P)
make corridors-conditional     # ASSUMES hypothesis (E); not part of the unconditional proof
make corridors-optimized       # the same two runs under python3 -O
```

Each target checks the interpreter's exit status and then diffs the transcript against
`corridors_expected.txt` or `corridors_conditional_expected.txt`. The unconditional run
takes a few minutes, most of it in the first two descent steps from `t < 2^110000`. The
analytic reduction and the three external lower bounds (Rhin, (P), (E)) are inputs; this program does not
formalise either.
