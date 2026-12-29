"""Numerical checks for the analytic estimate used for the cap 10/3.

The estimate is Appendix C of rStation paper 181 v1 (u/lyapunov_weaver, 20 Nov
2026): for integers L, u with u >= 2 and Lambda = L ln2 - u ln3 > 0,

    Lambda > u^-9,

proved there by a Salikhov-type rational integral for u >= 2^102 and by a
continued-fraction certificate below that.  The construction goes back to
Salikhov (2007) and Bondareva, Luchin and Salikhov (2018); paper 181 supplies
the explicit constants and the application.  Nothing here is ours but the
checking.

This program checks numerical ingredients of the cited proof in exact arithmetic:
the linear change of variables, the valuation table, the integrality of
the cleared partial fractions, the Cauchy constant, both residual branches, and
the finite continued-fraction certificate.  The proofs of the integral estimates,
valuation bounds for general m, and residual argument remain analytic inputs.

Run with `python3 -I check_appendix_c.py`.
"""
from fractions import Fraction as Q
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from math import gcd
ok = True
def chk(c, m):
    global ok
    print(("  OK  " if c else "  FAIL") + "  " + m)
    ok = ok and c

print("A. reduction Lambda = A ln(4/3) - B ln(9/8), A = 2L-3u, B = 2u-L")

# Columns of the map (L, u) -> (A, B), checked on a basis.
# A ln(4/3) - B ln(9/8) = (2A + 3B) ln2 + (-A - 2B) ln3.
for L, u in ((1, 0), (0, 1)):
    A, B = 2*L-3*u, 2*u-L
    chk((2*A + 3*B, -A-2*B) == (L, -u), f"basis vector {(L,u)}")
# Additional examples in the open range 3/2 < L/u < 2.
# ln(4/3) = 2ln2 - ln3 ; ln(9/8) = 2ln3 - 3ln2
for (L, u) in [(5,3),(8,5),(19,12),(1000,631)]:
    A, B = 2*L-3*u, 2*u-L
    c2 = 2*A + 3*B      # coefficient of ln2
    c3 = -A - 2*B       # coefficient of ln3
    chk((c2, c3) == (L, -u), f"(L,u)=({L},{u}): A ln(4/3) - B ln(9/8) = {c2} ln2 - {-c3} ln3")
    chk(0 < A < u and 0 < B < u, f"   0 < A={A}, B={B} < u={u}")

print("B. valuation table for the three quadratic factors")
def wmin(coeffs, p, lam):
    """min over monomials of v_p(c) + lam*j"""
    best = None
    for j, c in enumerate(coeffs):
        if c == 0: continue
        v = 0; cc = abs(c)
        while cc % p == 0: cc //= p; v += 1
        w = v + lam*j
        best = w if best is None else min(best, w)
    return best
facs = {"t-49": [1176,-70,1], "t-25": [1200,-70,1], "t": [1225,-70,1]}
tab  = {"t-49": (2,0,1,3), "t-25": (0,2,1,4), "t": (2,2,0,0)}
for name, co in facs.items():
    got = (wmin(co,7,1), wmin(co,5,1), wmin(co,3,1), wmin(co,2,3))
    chk(got == tab[name], f"{name}: weights (7,5,3,2) = {got}, paper says {tab[name]}")
s7 = sum(tab[k][0] for k in tab); s5 = sum(tab[k][1] for k in tab)
s3 = sum(tab[k][2] for k in tab); s2 = sum(tab[k][3] for k in tab)
chk((s7,s5,s3,s2) == (4,4,2,7), f"sums per power of m: 7:{s7} 5:{s5} 3:{s3} 2:{s2}"
    " -> v7,v5 >= 2n-j, v3 >= n-j, v2 >= 7m-3j")

print("C. Cauchy constant G and the derived constants")
G = Q(3600*3575*3551, 25**2 * 95**2)
# Recompute independently from the root multiset of N^(1/m), evaluated at x = -25,
# over |70 - x|^2 and the Cauchy factor 25^2.  This is a derivation, not a restatement.
_roots = (28, 30, 35, 35, 40, 42)
_num = 1
for _a in _roots: _num *= abs(-25 - _a)
G_from_roots = Q(_num, (70 - (-25))**2 * 25**2)
chk(G == G_from_roots,
    f"G = {float(G):.3f} equals prod|x-a| / (|70-x|^2 25^2) at x = -25")
chk(G < 10000, f"G < 10000  ({float(G):.1f})")
chk(32*G < 600**2, f"32G < 600^2  ({float(32*G):.0f} < 360000)")
chk(289*G < 1700**2, f"289G < 1700^2  ({float(289*G):.0f} < 2890000)")
chk(Q(70,45) < 2, "70/45 < 2, so |r| < 2*600^n")
b = Q(12,5)
chk(1700**2 < b**17, f"1700^2 < b^17  (2890000 < {float(b**17):.0f})")
RESIDUAL_COST = 220*1700**4
chk(RESIDUAL_COST < 2**51, f"220*1700^4 < 2^51  ({220*1700**4} < {2**51})")
chk(Q(45,9800) > Q(1,220), "45/9800 > 1/220")

print("D. the analytic-tail threshold")
LIM = 1 << 102
# The analytic proof supplies a strict bound 2^(-51) u^(-17/2).
# Squaring the comparison with u^(-9) gives u^(18-17) >= (2^51)^2.
# Its left side is increasing, so test the transition at both adjacent integers.
power = 2*9 - 17
factor = 1 << 51
chk(power > 0 and (LIM-1)**power < factor**2 <= LIM**power,
    "the first integer where 2^(-51) u^(-17/2) >= u^(-9) is 2^102")
chk(LIM**power > RESIDUAL_COST**2,
    "the bound before rounding the residual cost also suffices at the cut")

print("E. the F bounds on the two integration ranges")
F = lambda t: t*(t-25)*(t-49)/Q(1225-t)**2
chk(abs(Q(625,4)*49/Q(1200)**2) < Q(25,4608), f"|F| <= {float(Q(625,4)*49/Q(1200)**2):.7f} < 25/4608 on 0<=t<=25")
chk(Q(49*144, 1176**2) < Q(25,4608), f"|F| <= {float(Q(49*144,1176**2)):.7f} < 25/4608 on 25<=t<=49")
lowF = 9*(25-Q(625,64))*(49-Q(625,64))/Q(1216)**2
chk(lowF > Q(1,289), f"F >= {float(lowF):.7f} > 1/289 on 9<=t<=625/64")
# The lower bound (1/8) * min F^m * min 1/(1225-t) over 9 <= t <= 625/64 must be at
# least 289^-m/9800.  Tie the constant to the range rather than restating 8*1225.
chk(Q(1,8) / (1225 - Q(625,64)) >= Q(1,9800),
    "the 1/8 interval and 1/(1225-t) on 9 <= t <= 625/64 give at least 1/9800")
print("F. the series bound |E1|+|E2| < (490/1176) b^-n")
coef = Q(70)*(Q(5,1200)+Q(2,1176))
chk(coef < Q(490,1176), f"70*(5/1200+2/1176) = {float(coef):.5f} < 490/1176 = {float(Q(490,1176)):.5f}")
chk(Q(32)*Q(25,4608) == Q(25,144) and Q(25,144) == 1/b**2, "32*(25/4608) = 25/144 = b^-2, so the rate is b^-n")
chk(Q(490,1176) < Q(1,2), "490/1176 < 1/2")
print()
print("\nG. explicit partial fractions for m = 1, 3, 5")
from math import comb
def _polymul(a, b):
    out = [0]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b): out[i+j] += x*y
    return out
def _polypow(a, k):
    r = [1]
    for _ in range(k): r = _polymul(r, a)
    return r
def _lcm_upto(n):
    l = 1
    for i in range(1, n+1): l = l*i//gcd(l, i)
    return l
for m in (1, 3, 5):
    n = 2*m
    base = _polymul(_polymul([1225,-70,1], [1200,-70,1]), [1176,-70,1])
    N = _polypow(base, m)
    ser = [Q(comb(n+k, k), 70**(n+1+k)) for k in range(n+1)]
    a = {}
    for i in range(1, n+2):
        d = n+1-i
        a[i] = sum(Q(N[j])*ser[d-j] for j in range(0, min(d, len(N)-1)+1) if d-j <= n)
    dn = _lcm_upto(n); C = 70 * 2**m * dn
    r = C * a[1]
    chk(dn <= 4**n, f"m={m}: d_n = {dn} <= 4^n")
    chk(r.denominator == 1, f"m={m}: r = C a_1 = {r} is an integer")
    bad = [(i, y) for i in range(2, n+2) for y in (28,30,35,40,42)
           if (C*a[i]/Q((i-1)*y**(i-1))).denominator != 1]
    chk(not bad, f"m={m}: every C a_i/((i-1) y^(i-1)) is an integer for i >= 2")

print("\nH. the finite continued-fraction certificate below 2^102")
from appendix_c_bands import band_certificate, TAIL_CUTOFF
_bands = band_certificate(TAIL_CUTOFF)
chk(_bands == 59, f"{_bands} consecutive bands, each bracketing theta with a unimodular "
                  f"determinant, cover 2 <= q < 2^102")

print()
print("PASS  Numerical checks for Appendix C." if ok else "FAIL")
if not ok: raise SystemExit(1)
