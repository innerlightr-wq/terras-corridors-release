# Proof dependencies and limits

| Manuscript statement | Inputs | Role of the scripts |
| --- | --- | --- |
| Theorem 2, finiteness criterion | Lemma 4, the uniform block growth rate in Section 3, and an upper bound $M$ with $Mh(K)<1$ | The implication is analytic. Its classical applications do not use (A). |
| Lemma 4, segment bound | The shifted products for $y_i=4n_i+1$ and the earlier of the first crossing and first repeat | Test the affine identities and short segments. |
| Lemma 5, parity count | Two lifts, disjoint pairs when present, phase cells and convexity | Compare phase boundaries and interiors against direct enumeration. |
| Exact count and rate in Section 3 | Isolated lifts when $3\le K<9/2$, the forced initial pair for $9/2\le K<6$, uniform rotation estimates | Check small-cap counts through length 60 and paired counts by enumeration and recurrence. |
| Proposition 6, two explicit seed bounds | Lemmas 4 and 5, a rotation grid and rational logarithm enclosures | Certify inequalities for both examples. |
| Proposition 7, range of the cap | Invert the two positive slopes of $h$ above $3$. Use inclusion below $3$. | Enclose each strict threshold and check the example caps. |
| Theorem 14, partial map | Image disjointness, entropy, dyadic summation and (A) | Check the numerical exponents and finite branch words. The occupation bound alone is independent of (A). |
| Proposition 15, escape criterion | Distinctness, word counting and summability | Bound numerical constants independently of (A). |

## Inputs for the exponent ladder

For $\alpha=\log 2/\log 3$, a lower bound on $|q\log 2-p\log 3|$ with exponent $\rho$ gives a bound with exponent $\rho+1$ on $|\alpha-p/q|$ after dividing by $q\log 3$.

* [Waldschmidt, p. 12-4](https://webusers.imj-prg.fr/~michel.waldschmidt/articles/pdf/LIL.pdf#page=106) quotes Rhin with $B=\max(|b_1|,|b_2|)\ge2$. Use $(b_0,b_1,b_2)=(0,q,-p)$, $0\le p\le q$. The exponent is 13.3 for all $q\ge2$ and 7.616 for sufficiently large $q$.
* [Fan, Queffélec and Queffélec, p. 71, Theorem 2.1](https://ems.press/content/serial-article-files/47663#page=11) state that $\alpha=\log2/\log3$ — the same $\alpha$ used here — is $\tau$-diophantine with $\tau=4.117$, so $\|q\alpha\|\ge Cq^{-4.117}$ and $M=5.117$. They attribute $\tau=4.117$ to [Wu and Wang, *On the irrationality measure of $\log 3$*, J. Number Theory 142 (2014), 264–273](https://doi.org/10.1016/j.jnt.2014.03.007), whose published result is $\mu(\log 3)\le5.1163051$, and the earlier $\tau=7.616$ to Rhin, p. 160. The passage from a measure for $\log 3$ to an exponent for $\alpha$ is not spelled out in either source and is **not verified here**: the two concern different linear forms, $b_0+b_2\log3$ and $b_1\log2+b_2\log3$. We quote the refereed statement as it stands and use this row only in the asymptotic ladder, never in an exception-free statement. The citation does, independently of Waldschmidt and of Hexagon 2612.01142v1, give a third attribution of Rhin's estimate to p. 160.
* [Chudnovsky, Corollary 1.2](https://arxiv.org/html/2611.30820) gives the exponent $2+\varepsilon$ for the homogeneous linear form. The earlier [Theorem 11.1](https://arxiv.org/pdf/2610.28079#page=36) explicitly states $M=3$. [Jha's formal statement](https://github.com/rohitkrjha/log23-measure/blob/main/sources/lean/PaperStatement.lean) concerns $1/\alpha$. Inversion preserves the exponent as explained in Section 2.
* **(A)** means $\mu(\alpha)=2$. See [Huang, Section 4, p. 5, proof of Corollary 1.2 immediately after (4.1)](https://arxiv.org/pdf/2612.29229#page=5) at $(p,q)=(2,3)$. The proof invokes OpenAI's real curve-period theorem. The corollary itself concerns mean gaps. Huang cites revision d8a83e95f278. The [MIT verification record](https://math.mit.edu/~drew/leopoldt/) for CurvePeriodApproximation names 0a7d702ba75d, a different revision of the same development. These are distinct records of the same underlying theorem.

The recent $M=3$ and $M=2$ rows rely on external preprints. None of the local scripts verifies those papers or rebuilds their Lean developments. The classical rows require neither recent input.

## Limits

The threshold $t=2^{262144}$ applies to Proposition 6 only. It starts a counting estimate and supplies no upper bound on exceptions. In Lemma 4, $t$ can be smaller than the first crossing time. No step imports an exclusion range from the author's earlier paper.

## Target for a future formalization

An economical first target is the shifted identity and its telescoping version in Lemma 4. Work over positive integer inputs with the coefficients in the positive rationals. Prove the one-step identity by parity, generalize to an interval starting at any index, and derive a multiplier below one on any loop. Next prove that equal length-$b$ parity words force equal residues modulo $2^b$.

For Theorem 2, assume $\beta>M$ and an eventual seed bound $m>2t^\beta$. Show that unbounded failing seeds would give infinitely many reduced approximations of exponent $\beta$ by Lemma 4. The repository contains no Lean formalisation of these targets.


## Effective linear-form inputs

Rhin's explicit bound is used in the form quoted by Waldschmidt, p. 12-4: for rational integers
$b_0,b_1,b_2$ with $B=\max(|b_1|,|b_2|)\ge2$, $|b_0+b_1\log2+b_2\log3|\ge B^{-13.3}$. Taking
$(b_0,b_1,b_2)=(0,q,-p)$ gives $|q\log2-p\log3|\ge q^{-13.3}$ for $q\ge2$, with constant one and
no excluded range. Waldschmidt also records that 13.3 may be replaced by 7.616 for sufficiently
large $B$; that form is ineffective and is used only in the finiteness ladder, never in an
exception-free statement.

Hypothesis (E) is Theorem 1.2 of Sadeghi, Ma and Pasumarthi, *Effective simultaneous Padé
measures for $1,\ln 2,\ln 3$* (Hexagon 2612.01142v1), stated there for all integers $K\ge2$,
$L\ge1$ as $|(K+L)\ln2-K\ln3|>\exp(-4.235(0.46057+\ln K))$; with $q=K+L$ and $p=K$ this is
exactly the form used here, and $0.46057$ is $\ln\log_2 3=0.460566\ldots$ rounded up, which is
the conservative direction. That paper certifies its finite inequalities with an ancillary
interval-arithmetic script (`verify_pade.py`) rather than a proof assistant. Its companion,
*Mechanized Padé linear-form bounds and verified 2-adic certificates for Collatz $m$-cycles
($m\le100$) in Lean 4* (Hexagon 2612.00599v2), formalises a different and narrower statement
(Theorem 4.1, a terminal regime above $K_{\mathrm{top}}=2{,}438{,}425{,}051{,}595{,}107{,}335{,}801{,}557{,}824\approx2.44\cdot10^{27}$)
and records in Remark 4.2, of the sharp all-$K$ bound quoted here, that "none of those
unformalized contour bounds is used in Theorem 1.1". (E) is therefore an unrefereed and
unformalised input, and every conclusion drawn from it is labelled conditional.

## Exception-free statements: inputs and what was withdrawn

| Manuscript statement | Inputs | Role of the scripts |
| --- | --- | --- |
| Theorem 1 (= Theorem 11), $\mathcal F_{6479/2000}=\varnothing$ | Rhin's explicit bound, the cutoff row of Table 2, the exact block count of Proposition 8, Lemma 9, Lemma 10 | `check_corridors.py` certifies the cutoff row, every descent step and all 37 residual seeds. |
| Theorem 12, cap $10/3$ | **(P)**, assumed: the estimate of rStation 181 v1 Appendix C; otherwise the same ingredients as Theorem 11 | `check_appendix_c.py` checks numerical ingredients of the cited proof; `check_corridors.py --ten-thirds` certifies the row, the eight descent steps and the 37 seeds. |
| Theorem 13, cap $3.70$ | the same, with (E) replacing Rhin | The same program under `--conditional`. Assumes (E); not part of the unconditional proof. |
| Lemma 10, Farey ceiling | the mediant property, classical; used for $\log_2 3$ by Eliahou (1993) | Each bracket is recertified against an enclosure of $\log_3 2$ at every step. |

An earlier revision capped the seed ceiling at $T^2$ inside the descent, and the
manuscript asserted a corresponding $M=O(T^2)$ with contraction for every $K<3\sqrt3$.
No cited result supports a uniform quadratic ceiling: with denominator at most $T$ the
gap $\log_3 2-a/d$ is bounded below only through the same linear form that bounds the
seed, giving $O(T^{14.3})$ under Rhin. The pointwise rule is moreover false at a bound
the descent visits. At $T=380994$ the certified ceiling is $1170383238475$, more than
eight times $T^2=145156428036$, so the rule would allow a block length of 39 where 42 is
required; since the ceiling must be an **upper** bound for the block lemma's premise to
hold, that step was not valid. The ceiling is now always the certified Farey ceiling,
computed at adaptive precision, and `check_corridors.py` carries a permanent regression
test at that $T$ which fails under the withdrawn rule. Both headline conclusions survive
unchanged. Section 5 of the manuscript states the withdrawal and separates the disproved
pointwise rule from the asymptotic bound, which is unproved rather than disproved.

The separate supplement `63-20.md` and its checker `check_63_20.py` were never affected:
they hard-code three Farey brackets and verify each one, with no quadratic rule.

Rhin's 1987 article (Proposition, p. 160) was not consulted directly; Springer's copy
was not accessible. The inequality is quoted from Waldschmidt p. 12-4, whose wording was
checked against the source PDF, and the p. 160 location is corroborated independently by
Hexagon 2612.01142v1, §1. Waldschmidt attributes the underlying numerical computations to
E. Dubois and Ph. Toffin.

## The estimate (P) and its status

Theorem 12 uses one external estimate, stated as (P): for integers `L, u` with `u >= 2`
and `Lambda = L log2 - u log3 > 0`, `Lambda > u^-9`. It is Appendix C of rStation paper
181 v1 (u/lyapunov_weaver, 20 November 2026), proved there by a Salikhov-type rational
integral for `u >= 2^102`, following Salikhov (2007) and Bondareva, Luchin and Salikhov
(2018), together with a continued-fraction certificate below that bound.

`verification/check_appendix_c.py`, with the band certificate in
`verification/appendix_c_bands.py`, checks numerical ingredients of that argument in
exact arithmetic. What it confirms: the reduction to `A ln(4/3) - B ln(9/8)`; all twelve
entries of the valuation table; the valuations of the partial-fraction coefficients; the
integrality of `r = C a_1` and of every cleared higher-pole endpoint term, by explicit
computation at `m = 1, 3, 5`; `|F| <= 25/4608` on both integration ranges and
`F >= 1/289` on the lower-bound range; `|E_1| + |E_2| < (490/1176) b^-n`, where our own
bound is `0.41071 b^-n`; `d_n <= 4^n`; the Cauchy constant `G = 8102.18... < 10000` and
the monotonicity behind it, whose derivative is exactly `(70-a)(625-70a)/50`; both
residual branches; `1700^2 < b^17` and `220*1700^4 < 2^51`; and the **59** consecutive
continued-fraction bands covering `2 <= q < 2^102`, with their orientation, unimodular
determinants and coverage.

What it does **not** confirm: the integral estimates, the valuation bounds for general
`m` (only `m = 1, 3, 5` are computed explicitly) and the residual argument. Those remain
analytic inputs that no program here certifies.

**Status.** (P) is an explicit hypothesis taken from an unrefereed preprint. Its finite
and numerical parts are checked here; its analytic core is not. It has not been refereed
and is not formally verified. Theorem 12 is stated as conditional on it. Theorem 11, the
3.2395
result, uses neither (P) nor (E), and rests on Rhin's estimate as stated in the refereed
Rozier-Terracol, Proposition 6.3 and (22).

**No convergence range.** Neither (P) nor the descent nor the residual replay uses a
verified range of Collatz starting values. The cycle corollary of rStation 181 does use
Bařina's range; the route here does not, which is why Theorem 12 recovers that paper's
cycle constant 10/3 without its computational premise.
