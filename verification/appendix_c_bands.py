"""The finite continued-fraction certificate of Appendix C, as a module.

Extracted so that the guard tests can drive the production code with deliberately
wrong parameters and confirm it rejects them.  `check_appendix_c.py` imports and
uses exactly these functions, so the tests exercise the shipped implementation.
"""
from fractions import Fraction as Q

SEED_CORRECT = (0, 1, 1, 0)      # p0, q0, p1, q1 for the convergents of theta
SEED_RECIPROCAL = (1, 0, 0, 1)   # the transposed convention: convergents of 1/theta
TAIL_CUTOFF = 1 << 102           # where the analytic estimate takes over


def ln_enc(yn, yd, B):
    """lo <= 2^B ln(yn/yd) <= hi, outward rounded.  Guarded like farey.ln_frac."""
    u, w = yn - yd, yn + yd
    if not (isinstance(u, int) and isinstance(w, int) and 0 < 2 * u <= w):
        raise ArithmeticError("ln_enc: need integers with 0 < 2u <= w")
    v = ((1 << B) * u) // w
    S = 0; k = 0; u2 = u * u; w2 = w * w
    while v:
        S += v // (2 * k + 1); v = (v * u2) // w2; k += 1
    return 2 * S, 2 * S + 4 * k + 8


def theta_enclosure(B=256):
    """(lo, hi) with lo <= log_2 3 <= hi."""
    l2lo, l2hi = ln_enc(2, 1, B)
    l3lo, l3hi = ln_enc(3, 1, B)
    return Q(l3lo, l2hi), Q(l3hi, l2lo), l2lo


def convergents(limit, seed=SEED_CORRECT, B=256):
    """Convergents of log_2 3, each partial quotient accepted only when both
    endpoints of the enclosure agree on it."""
    lo, hi, _ = theta_enclosure(B)
    x_lo, x_hi = lo, hi
    p0, q0, p1, q1 = seed
    out = []
    while True:
        a_lo, a_hi = int(x_lo), int(x_hi)
        if a_lo != a_hi:
            raise ArithmeticError("precision exhausted")
        a = a_lo
        p0, q0, p1, q1 = p1, q1, a * p1 + p0, a * q1 + q0
        out.append((p1, q1))
        if q1 > limit:
            return out
        fl, fh = x_lo - a, x_hi - a
        if fl <= 0:
            raise ArithmeticError("rational endpoint")
        x_lo, x_hi = 1 / fh, 1 / fl


def band_certificate(limit=TAIL_CUTOFF, seed=SEED_CORRECT, B=256):
    """Certify the finite range u < limit.  Raises ArithmeticError on any defect.

    Checks, for every consecutive pair of convergents: strict bracketing of
    theta with the correct orientation, a unimodular determinant, that each band
    begins exactly where the previous ended so the coverage has no gap, and the
    two inequalities q^9 > 2q' and |p - q theta| > 2/q^9.  Returns the band count.
    """
    TH_LO, TH_HI, l2lo = theta_enclosure(B)
    if not l2lo > (1 << (B - 1)):
        raise ArithmeticError("ln 2 > 1/2 not established")
    cv = convergents(limit, seed, B)
    bands = 0
    covered_until = 2
    for i in range(len(cv) - 1):
        p, q = cv[i]; pp, qq = cv[i + 1]
        if q < 2:
            continue
        if q > limit:
            break
        left, right = sorted((Q(p, q), Q(pp, qq)))
        if not (q == covered_until and q < qq and abs(p * qq - pp * q) == 1
                and left < TH_LO <= TH_HI < right):
            raise ArithmeticError(
                f"invalid bracket or coverage at q = {q}, q' = {qq}")
        covered_until = qq
        bands += 1
        lo = abs(Q(p) - q * TH_HI); hi = abs(Q(p) - q * TH_LO)
        gap = min(lo, hi) if (Q(p) - q * TH_LO) * (Q(p) - q * TH_HI) > 0 else Q(0)
        if not (q ** 9 > 2 * qq and gap > Q(2, q ** 9)):
            raise ArithmeticError(f"band inequalities fail at q = {q}")
    if covered_until < limit:
        raise ArithmeticError(
            f"coverage stops at {covered_until}, short of {limit}")
    return bands
