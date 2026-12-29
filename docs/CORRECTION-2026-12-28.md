# Correction of 28 December 2026: the withdrawn quadratic seed ceiling

This note records a mathematical error in an earlier revision of this repository, how it
was found, what it invalidated, and what replaced it. It is kept permanently so that the
published record of the exception-free theorems carries its own correction history.

## The claim that was withdrawn

The descent of Section 5 converts a bound `t <= T` on the admissible length into a bound
on the starting integer, by certifying a Farey bracket `a/d < log_3 2 < c/e` with
`cd - ae = 1` and `d + e > T` and then taking

    sigma(T) = floor( 1 / (4 (log 2 - (a/d) log 3)) ).

The earlier manuscript asserted in addition that

> Because the best lower approximation with denominator at most `T` satisfies
> `alpha - p/q >> T^-2`, one has `M = O(T^2)` and hence `b = O(log T)` ... the descent
> contracts whenever `w < 1/2`, that is for every `K < 3*sqrt(3)`.

and an earlier revision of `verification/check_corridors.py` implemented that assertion
directly:

```python
M = min(seed_ceiling(T0), T0 * T0) if T0 < 10 ** 6 else T0 * T0
```

Neither the asymptotic claim nor the code is justified. The quantity `M` must be an
**upper** bound for the starting integer: the block lemma concludes `t <= b + |U_b(K)|`
only when every input before `t` is below `2^b`, which requires `K(M + T/4) < 2^b` for a
genuine ceiling `M`. Replacing a certified ceiling by `min(certified, T^2)` can only make
`M` smaller, hence `b` smaller, hence the premise of the block lemma false.

No cited result supplies a uniform quadratic ceiling. For the lower neighbour with
denominator at most `T`, the gap `log_3 2 - a/d` is bounded below only through the same
linear form that bounds the seed, so Rhin's input gives `O(T^14.3)` and not `O(T^2)`. The
heuristic contraction rate is `T^(R w)`, a contraction precisely when `R w < 1`; at
`R = 14.3` that is the cap `3.2395` of the theorem itself, not the wider `K < 3*sqrt(3)`.

## The counterexample

At `T = 380994`, with `K = 37/10`:

| quantity | value |
| --- | --- |
| `T^2` | 145156428036 |
| certified lower neighbour `a/d` | 190537/301994 |
| certified upper neighbour `c/e` | 111202/176251 |
| `d + e` | 478245 (> `T`) |
| certified ceiling `sigma(T)` | 1170383238475 |
| `sigma(T) / T^2` | 8.06 |
| least `b` with `K(T^2 + T/4) < 2^b` | 39 |
| least `b` with `K(sigma(T) + T/4) < 2^b` | 42 |

The shortcut therefore selects a block length three bits too small at a bound the descent
actually visits, and the step it certifies is not valid. The value was already visible in
material under review before this correction: a memo table listed `489672 -> <= 1170383238475`,
whose ceiling likewise exceeds `489672^2 = 239778667584`, by a factor of 4.9.

## How it was found

The objection was raised by ChatGPT (OpenAI), which inspected the committed verification
code and the manuscript. It was then reproduced independently, in exact arithmetic and
before the proposed replacement was read, by Claude (Anthropic). Every number ChatGPT
reported was confirmed. The verdict was frozen before the replacement implementation was
opened.

## What replaced it

* `verification/farey.py` is new: adaptive-precision scaled-integer logarithms and a
  certified Farey bracket. The bracket is discovered by the Euclidean algorithm run on
  both endpoints of a rational enclosure of `log_3 2`, accepting a partial quotient only
  when both endpoints agree on it; the pair is then re-verified against the enclosure, so
  the discovery route is never trusted. Precision doubles until every comparison in a step
  is decided.
* `verification/check_corridors.py` certifies nine conditions at every descent step and no
  longer contains any quadratic rule.
* A permanent regression test at `T = 380994` fails under the withdrawn rule and passes
  under the certified one.
* The cutoff exponents of Table 2, previously supplied by hand, are now certified by the
  program from the stated linear form.
* The manuscript paragraph after the Farey ceiling lemma states the finite certified
  descent, records the withdrawal explicitly and gives the counterexample.

Three further errors found in the course of the repair, all in the replacement work and
none in the published statements, are recorded here for completeness: a transposed
convergent recurrence, a semiconvergent batch cap that overshot the first state with
`d + e > T`, and an upper bound in the logarithm enclosure (`2n + 4` units of deficit) too
tight to be certified, since the incremental floor error compounds; the bound is now
`4n + 8`, with the derivation written out in the docstring.

## Effect on the conclusions

None of the stated conclusions changed. Both certificates were regenerated from scratch
with the corrected machinery, from the certified cutoffs `t < 2^110000` and `t < 2^40960`:

| statement | before | after |
| --- | --- | --- |
| unconditional cap | `K = 6479/2000` | unchanged |
| unconditional length / seed bound | `t <= 18`, `m <= 38` | unchanged |
| unconditional replay | 32 descents, 5 earlier exits, 0 failures | unchanged |
| conditional cap (assumes (E)) | `K = 37/10` | unchanged |
| conditional length / seed bound | `t <= 77`, `m <= 1417` | unchanged |
| conditional replay | 1277 descents, 139 earlier exits, 0 failures | unchanged |

The intermediate block schedules changed, since they are now the least admissible lengths
at certified ceilings. They are not unique: any `b` with `K(sigma(T) + T/4) < 2^b`
certifies a step.

The separate supplement `docs/63-20.md` and its checker `verification/check_63_20.py` were
never affected: they hard-code three Farey brackets and verify each one, with no quadratic
rule.
