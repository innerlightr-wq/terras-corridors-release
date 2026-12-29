"""Adaptive-precision certified Farey machinery for alpha = log_3 2.

Logarithms are scaled integers computed with a running term.  Continued-fraction
partial quotients are produced by the Euclidean algorithm run simultaneously on
BOTH endpoints of a rational enclosure of alpha, and a quotient is accepted only
when both endpoints agree on it.  Precision doubles until every step is decided.
All arithmetic is exact integer arithmetic.
"""

def ln_frac(u, w, B):
    """(lo, hi): integers with lo <= 2^B * ln((w+u)/(w-u)) <= hi, for 0 < 2u <= w.

    With z = u/w <= 1/2 the identity is ln((1+z)/(1-z)) = 2*sum_j z^(2j+1)/(2j+1).
    The running term v_j is a floor of 2^B z^(2j+1).  Its deficit obeys
    D_j <= D_{j-1} z^2 + 1, hence D_j < 1/(1 - z^2) <= 4/3 for every j.  The sum
    S accumulates floor(v_j / (2j+1)), losing at most 1 + D_j/(2j+1) per term,
    and the result is doubled.  The loop stops at the first n with v_n = 0, where
    the true scaled power 2^B z^(2n+1) is itself below D_n <= 4/3, so the omitted
    tail 2*sum_{j>=n} 2^B z^(2j+1)/(2j+1) is below (2/(2n+1))*(4/3)/(1 - z^2),
    that is below 32/(9(2n+1)).  The total deficit is therefore at most

        2n + (8/3) * sum_{j=0}^{n-1} 1/(2j+1) + 32/(9(2n+1)),

    and since that inner sum is at most 1 + (n-1)/3 for n >= 1 the whole bound is
    below 4n + 8.  For n = 0 the quantity is 32/9 < 8.  The returned hi therefore
    exceeds the true value, and lo never does because every operation floors.
    """
    if not (isinstance(u, int) and isinstance(w, int) and 0 < 2 * u <= w):
        raise ArithmeticError("ln_frac: need integers with 0 < 2u <= w")
    v = ((1 << B) * u) // w             # running floor of 2^B * z^(2j+1)
    S = 0; n = 0; u2 = u * u; w2 = w * w
    while v:
        S += v // (2 * n + 1)
        v = (v * u2) // w2
        n += 1
    return 2 * S, 2 * S + 4 * n + 8

def ln_scaled(x, B):
    """(lo, hi): integers with lo <= 2^B * ln x <= hi, for x in {2, 3}."""
    if x not in (2, 3):
        raise ArithmeticError("ln_scaled: argument must be 2 or 3")
    return ln_frac(1, 3, B) if x == 2 else ln_frac(1, 2, B)

def alpha_enclosure(B):
    """(ln, ld, hn, hd): ln/ld <= log_3 2 <= hn/hd, as integer pairs."""
    l2lo, l2hi = ln_scaled(2, B)
    l3lo, l3hi = ln_scaled(3, B)
    return l2lo, l3hi, l2hi, l3lo

def _less(n1, d1, n2, d2):
    return n1 * d2 < n2 * d1


def _sb_bracket(ln_, ld, hn, hd, T):
    """Adjacent pair (a/d, c/e) with d + e > T, discovered by the Euclidean
    algorithm run on BOTH endpoints of the enclosure.  A partial quotient is
    accepted only when the two endpoints produce the same one; otherwise the
    enclosure is too wide and None asks for more precision.  Discovery is never
    trusted: lower_neighbour re-verifies the pair against the enclosure.
    """
    x0, y0, x1, y1 = ln_, ld, hn, hd          # lower and upper endpoint
    p0, q0, p1, q1 = 0, 1, 1, 0
    while True:
        if y0 <= 0 or y1 <= 0:
            return None                        # an endpoint terminated
        a0, r0 = divmod(x0, y0)
        a1, r1 = divmod(x1, y1)
        if a0 != a1:
            return None                        # undecided partial quotient
        if q0 + a0 * q1 > T:
            break                              # this quotient overshoots T
        p0, q0, p1, q1 = p1, q1, p0 + a0 * p1, q0 + a0 * q1
        x0, y0, x1, y1 = y0, r0, y1, r1
    if q1 == 0:
        return None                            # T too small for any step
    k = (T - q0) // q1                         # largest admissible semiconvergent
    a, d, c, e = p0 + k * p1, q0 + k * q1, p1, q1
    if a * e > c * d:
        a, d, c, e = c, e, a, d
    return a, d, c, e

def lower_neighbour(T, B=None):
    """a/d < alpha < c/e with cd - ae = 1, d,e > 0, d + e > T, tight."""
    if B is None:
        B = max(256, 4 * T.bit_length() + 128)
    while True:
        ln_, ld, hn, hd = alpha_enclosure(B)
        r = _sb_bracket(ln_, ld, hn, hd, T)
        if r is not None:
            a, d, c, e = r
            if (c * d - a * e == 1 and d > 0 and e > 0 and d + e > T
                    and _less(a, d, ln_, ld) and _less(hn, hd, c, e)):
                return a, d, c, e, B
        B *= 2


def gap_lower_num_den(a, d, B):
    """(N, D) with N/D > 0 and N/D <= log 2 - (a/d) log 3."""
    l2lo, _ = ln_scaled(2, B)
    _, l3hi = ln_scaled(3, B)
    return d * l2lo - a * l3hi, d << B

def seed_ceiling(T):
    """integer M with m <= M for every failure with t <= T, plus its certificate."""
    B = None
    while True:
        a, d, c, e, B = lower_neighbour(T, B)
        N, D = gap_lower_num_den(a, d, B)
        if N > 0:
            return D // (4 * N), (a, d, c, e, B)
        B *= 2
