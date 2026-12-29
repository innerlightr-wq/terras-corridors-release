"""Exception-free narrow corridors: certified finite descent.

Python 3.9+, exact arithmetic. Logarithm and Farey routines are in farey.py.

Every descent step certifies, independently:
  (1) strict rational endpoints bracketing log_3 2,
  (2) positive denominators,
  (3) unimodular determinant cd - ae = 1,
  (4) denominator sum d + e > T,
  (5) a rigorous positive lower enclosure of log 2 - (a/d) log 3,
  (6) the resulting integer seed ceiling M,
  (7) K(M + T/4) < 2^b for the chosen block length b,
  (8) the exact admissible block count |U_b(K)|,
  (9) strict decrease of the length bound.

There is NO quadratic shortcut: the seed ceiling is always the certified Farey
ceiling.  Precision is raised adaptively until every comparison is decided.

The analytic reduction and the external lower bounds are inputs, not outputs.
"""
from fractions import Fraction as Q
from functools import lru_cache
import argparse, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from farey import (ln_scaled, ln_frac, alpha_enclosure, lower_neighbour,
                   gap_lower_num_den)


def need(c, label):
    if not c:
        raise ArithmeticError(label)


# ------------------------------------------------- eligibility, integer only
def eligibility(b, K):
    p, q = K.numerator, K.denominator
    pos = [False] * (b + 1); neg = [False] * (b + 1)
    P = 1; pw = 1
    for j in range(1, b + 1):
        pw <<= 1
        while P * 3 <= pw: P *= 3
        need(P < pw < 3 * P, "baseline bracket")
        pos[j] = q * 9 * P <= p * pw
        neg[j] = q * 3 * pw <= p * P
    out = [False] * (2 * b + 1)
    for j in range(-b, b + 1):
        out[j + b] = True if j == 0 else (pos[j] if j > 0 else neg[-j])
    return out


def block_count(b, K):
    e = eligibility(b, K)
    pre = [0] * (2 * b + 2)
    for k in range(2 * b + 1):
        pre[k + 1] = pre[k] + (1 if e[k] else 0)
    return sum(1 << (pre[2 * b - i + 1] - pre[b - i] - 1) for i in range(b + 1))


def brute(b, K):
    p, q = K.numerator, K.denominator; cnt = 0
    for mask in range(1 << b):
        d = 0; cs = [(0, 0)]
        for r in range(b):
            if (mask >> r) & 1: d += 1
            cs.append((d, r + 1))
        lo = hi = cs[0]
        for (dd, ii) in cs:
            if 3 ** dd * (1 << lo[1]) < 3 ** lo[0] * (1 << ii): lo = (dd, ii)
            if 3 ** dd * (1 << hi[1]) > 3 ** hi[0] * (1 << ii): hi = (dd, ii)
        if q * 3 ** hi[0] * (1 << lo[1]) <= p * 3 ** lo[0] * (1 << hi[1]): cnt += 1
    return cnt


# --------------------------------------------------------- certified ceiling
@lru_cache(maxsize=None)
def certified_ceiling(T):
    """M and the full certificate, with all nine conditions checked."""
    a, d, c, e, B = lower_neighbour(T)
    need(d > 0 and e > 0, "(2) positive denominators")
    need(c * d - a * e == 1, "(3) unimodular determinant")
    need(d + e > T, "(4) denominator sum exceeds T")
    ln_, ld, hn, hd = alpha_enclosure(B)
    need(a * ld < ln_ * d, "(1) lower endpoint strictly below alpha")
    need(hn * e < c * hd, "(1) upper endpoint strictly above alpha")
    N, D = gap_lower_num_den(a, d, B)
    need(N > 0, "(5) positive logarithmic gap")
    M = D // (4 * N)
    need(M >= 1, "(6) seed ceiling")
    return M, (a, d, c, e, B)


def least_block(K, M, T):
    """The least b with K(M + T/4) < 2^b, verified as such."""
    v = Q(K) * (M + Q(T, 4))
    b = max(1, (v.numerator // v.denominator).bit_length())
    while v >= (1 << b):
        b += 1
    need(v < (1 << b), "(7) K(M + T/4) < 2^b")
    need(b == 1 or v >= (1 << (b - 1)), "(7) b is least")
    return b


def short(x):
    """Exact value when readable, otherwise a certified binary magnitude."""
    return str(x) if x < 10 ** 15 else "<2^" + str(x.bit_length())


def descend(K, T, label, log, steps=None):
    """Iterate the certified step until the length bound stops decreasing.

    If `steps` is a list, each certified step appends the exact integer record
    (T, ceiling, b, |U_b(K)|, next T).  Tests should read that record rather
    than parse the log, which is formatted for human readers.
    """
    lens = []
    record = [] if steps is None else steps
    log.append(f"{label}: descent from t < 2^{T.bit_length() - 1}")
    log.append("    " + f"{'T':>14} {'ceiling':>16} {'b':>8} {'|U_b|':>16} "
               f"{'next T':>16}   bracket d+e")
    while True:
        M, (a, d, c, e, B) = certified_ceiling(T)
        b = least_block(K, M, T)
        Ub = block_count(b, K)                              # (8)
        newT = b + Ub
        record.append((T, M, b, Ub, newT))
        log.append("    " + f"{short(T):>14} {short(M):>16} {b:>8} "
                   f"{short(Ub):>16} {short(newT):>16}   {short(d + e)}")
        if newT >= T:
            log.append(f"    step at T = {T} returns {newT}: no further decrease")
            break
        lens.append(b)
        T = newT
    # (9) strict decrease, verified over the recorded chain rather than inside the
    # loop, where the preceding break would make the condition unreachable.
    need(all(rec[4] < rec[0] for rec in record[:-1]),
         "(9) strict decrease failed somewhere in the chain")
    need(len(record) < 2 or record[-1][0] < record[-2][0],
         "(9) the terminal step is not preceded by a decrease")
    M, _ = certified_ceiling(T)
    log.append(f"{label}: block lengths {lens}")
    log.append(f"{label}: final t bound {T}, certified seed bound {M}")
    return T, M


def replay(K, M, maxsteps, log, label):
    p, q = K.numerator, K.denominator
    desc = ex = 0; worst = 0
    for m in range(2, M + 1):
        n = m; d = 0; i = 0
        while True:
            need(i <= maxsteps, f"unresolved seed {m}")
            if i > 0:
                t3 = 3 ** d; t2 = 1 << i
                if t3 < t2:
                    need(n < m, f"FAILED FIRST CROSSING at seed {m}")
                    desc += 1; worst = max(worst, i); break
                if q * t3 > p * t2:
                    ex += 1; worst = max(worst, i); break
            if n & 1: d += 1; n = (3 * n + 1) >> 1
            else: n >>= 1
            i += 1
    log.append(f"{label}: seeds 2..{M}: {desc} descents, {ex} prior exits, "
               f"0 failures, at most {worst} steps.")


def regression(log):
    """Permanent regression test for the withdrawn quadratic shortcut.

    At T = 380994 the certified Farey ceiling exceeds T^2, so the shortcut
    M = T^2 understates the ceiling and selects a block length that is too
    small.  Any implementation using the shortcut fails this test."""
    T = 380994; K = Q(37, 10)
    M, (a, d, c, e, B) = certified_ceiling(T)
    need(M == 1170383238475, "regression: certified ceiling value")
    need(M > T * T, "regression: the quadratic shortcut must be violated here")

    def least_b(MM):
        b = 1
        while Q(K) * (MM + Q(T, 4)) >= (1 << b): b += 1
        return b
    b_short, b_true = least_b(T * T), least_b(M)
    need(b_short == 39 and b_true == 42, "regression: block lengths")
    need(b_short < b_true, "regression: the shortcut selects too small a block")
    log.append(f"Regression at T = {T}, K = 37/10: certified ceiling {M} "
               f"exceeds T^2 = {T*T} by a factor {M // (T*T)}; the withdrawn "
               f"shortcut gives b = {b_short} where b = {b_true} is required.")


# ------------------------------------------- certified cutoff exponent t<2^S
# Linear-form inputs, as (A, R) with m < A t^R on a failure.
#   Rhin (via Waldschmidt p.12-4):  |b0 + b1 log2 + b2 log3| >= B^(-13.3),
#     B = max(|b1|,|b2|) >= 2, so 4m < q/gap <= t^14.3 and (A, R) = (1/4, 14.3).
#   Hypothesis (E): gap > exp(-4.235(0.46057 + log p)) with p >= 2, q - p >= 1,
#     so 4m < q p^4.235 exp(4.235*0.46057) < 8 t^5.235 and (A, R) = (2, 5.235).
#   Appendix C of rStation 181: Lambda > u^-9 for u >= 2, so a failure has
#     4m < q p^9 < q^10 <= t^10 and (A, R) = (1/4, 10).  Assumption (P).
#     check_appendix_c.py tests numerical parts of the cited argument.
INPUTS = {"rhin": (Q(1, 4), Q(143, 10)), "E": (Q(2), Q(5235, 1000)),
          "appC": (Q(1, 4), Q(10))}

# K, S, J, D, H, u, v, input: the rows of the manuscript's cutoff table.
CUTOFF_ROWS = [
    (Q(16, 5),      100,    1, 58, Q("0.0589"),   31867,    50508,  "rhin"),
    (Q(6479, 2000), 110000, 1, 58, Q("0.069913"), 10590737, 16785921, "rhin"),
    (Q(37, 10),     40960,  4, 22, Q("0.19091"),  190537,   301994, "E"),
    (Q(10, 3),      4096,   1, 58, Q("0.0995"),   665,      1054,   "appC"),
]


def cutoff_exponent(K, S, J, D, H, u, v, src, log):
    """Certify t < 2^S for the corridor cap K from the stated linear form.

    With s = log_2 t and b = ceil(Rs) + J the entropy comparison reads
    s - 1 <= log_2(Ds) + H(Rs + J + 2); each inequality below is checked in
    exact rational arithmetic against enclosures of the logarithms.
    """
    A, R = INPUTS[src]
    B = 256
    l2lo, l2hi = ln_scaled(2, B)
    l3lo, l3hi = ln_scaled(3, B)
    # The reduction needs p/q > 1/2.  A failure has alpha - p/q < 1/(4m log 3)
    # with m >= 2, so it suffices that alpha - 1/2 > 1/(8 log 3), which is
    # exactly 2 log 2 - log 3 > 1/4.  Checking alpha > 1/2 alone is too weak.
    need(2 * l2lo - l3hi > (1 << B) // 4, "cutoff: alpha - 1/2 > 1/(8 log 3)")
    if src == "E":
        # exp(4.235 * 0.46057) < 8, so the constant A = 2 is admissible
        need(Q(4235, 1000) * Q(46057, 100000) * (1 << B) < 3 * l2lo,
             "cutoff: (E) constant below 8")
    # n_i < 2^b for every i < t
    need(K * (A + Q(1, 4)) < (1 << J), "cutoff: K(A + 1/4) < 2^J")
    # N = t - b >= t/2 at s = S, and b stays below Ds/4 for all s >= S
    need((1 << (S - 1)) > R * S + 1 + J, "cutoff: N >= t/2 at s = S")
    # and 2^(s-1) outgrows Rs + 1 + J from s = S on, its derivative
    # 2^(s-1) log 2 already exceeding R there.
    need(l2lo * (1 << (S - 1)) > R * (1 << B), "cutoff: N >= t/2 for all s >= S")
    need(4 * (R * S + J + 2) <= D * S and 4 * R < D, "cutoff: 4(b+1) <= Ds")
    # u/v is a convergent-quality approximation: |alpha - u/v| < v^-2
    from math import gcd
    need(gcd(u, v) == 1, "cutoff: u/v in lowest terms")
    need((u * v - 1) * l3hi < v * v * l2lo and v * v * l2hi < (u * v + 1) * l3lo,
         "cutoff: |alpha - u/v| < v^-2")
    # Eligible fraction.  Summing E_i over the N windows counts each eligible
    # date with multiplicity at most b+1, over the N+b dates the windows span,
    # so (1/N) sum E_i <= (b+1)[(w+3/v)(1+b/N) + v/N] <= (b+1)[w+3/v+(b+v)/N].
    # The correction (b+v)/N, omitted in earlier revisions, is included here.
    num, den = (K / 3).numerator, (K / 3).denominator
    need(num <= 3 * den, "cutoff: K <= 9 for the log series")
    _, wlnhi = ln_frac(num - den, num + den, B)
    w_hi = Q(wlnhi, l3lo)                       # w = log_3(K/3), rounded up
    b_hi = R * S + 1 + J                        # b = ceil(Rs)+J at s = S
    need(w_hi + Q(3, v) + Q(b_hi + v, 1) / (1 << (S - 1)) < H,
         "cutoff: eligible fraction, with the window correction, below H")
    # the entropy comparison contradicts itself at s = S and stays contradictory
    need((D * S).bit_length() + H * (R * S + J + 2) < S - 1, "cutoff: s = S")
    need(Q(1 << B, S * l2lo) + H * R < 1, "cutoff: slope for s > S")
    source = {"rhin": "Rhin", "E": "(E)", "appC": "(P)"}[src]
    log.append(f"  K = {K}: t < 2^{S} certified from {source}"
               f" (R = {R}, A = {A}, J = {J}, D = {D}, H = {H})")
    return S


def start_from(certified, override, label):
    """The exponent to start the descent from.

    A larger exponent is a weaker premise and stays sound, because t < 2^S
    implies t < 2^S' for S' >= S.  A smaller one is not proved and would let
    the program report success over an empty or truncated seed range, so it is
    refused outright.
    """
    if override is None:
        return certified
    need(isinstance(override, int) and override >= certified,
         f"{label}: --start {override} is below the certified cutoff "
         f"{certified}; only values at or above it are sound")
    return override


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--conditional", action="store_true",
                    help="run the K=37/10 case, which assumes hypothesis (E)")
    ap.add_argument("--ten-thirds", action="store_true",
                    help="run the K=10/3 case, which uses the estimate of "
                         "rStation 181 Appendix C, assumed as (P)")
    ap.add_argument("--start", type=int, default=None,
                    help="start the descent from 2^START; refused below the "
                         "certified cutoff of each affected row")
    args = ap.parse_args()
    log = []
    regression(log)
    log.append("Exact block count checked against direct enumeration:")
    for K in (Q(16, 5), Q(63, 20), Q(6479, 2000), Q(10, 3), Q(37, 10)):
        for b in range(1, 13):
            need(block_count(b, K) == brute(b, K), f"count mismatch K={K} b={b}")
        log.append(f"  K = {K}: lengths 1..12 agree, |U_12| = {block_count(12, K)}")
    rows = {K: r for r in CUTOFF_ROWS for K in (r[0],)}
    log.append("Certified cutoff exponents:")
    if args.ten_thirds:
        K = Q(10, 3); lab = "K = 10/3 (assumes (P) from rStation 181 Appendix C)"
        S = start_from(cutoff_exponent(*rows[K], log), args.start, lab)
        T, M = descend(K, 1 << S, lab, log)
        replay(K, M, 25, log, lab)
    elif args.conditional:
        K = Q(37, 10); lab = "K = 37/10 (assumes (E))"
        S = start_from(cutoff_exponent(*rows[K], log), args.start, lab)
        T, M = descend(K, 1 << S, lab, log)
        replay(K, M, 25, log, lab)
    else:
        # 16/5 certifies its own row; 63/20 and 6479/2000 inherit the 6479/2000
        # row, which is the widest cap treated unconditionally.
        S0 = cutoff_exponent(*rows[Q(16, 5)], log)
        S1 = cutoff_exponent(*rows[Q(6479, 2000)], log)
        caps = ((Q(16, 5), "K = 16/5", S0),
                (Q(63, 20), "K = 63/20", S1),
                (Q(6479, 2000), "K = 6479/2000", S1))
        # Validate any override against every affected row before any descent.
        starts = [start_from(S, args.start, lab) for _, lab, S in caps]
        for (K, lab, _), S in zip(caps, starts):
            T, M = descend(K, 1 << S, lab, log)
            replay(K, M, 25, log, lab)
    log.append("All corridor certificates passed.")
    print("\n".join(log))


if __name__ == "__main__":
    main()
