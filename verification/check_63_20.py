"""Arithmetic and complete final search for the separate K = 63/20 review note.

Assumptions: the explicit form of Rhin's bound and Lemmas 3 and 4.
See docs/63-20.md for the analytic steps. Uses integer or rational operations only.
"""
from fractions import Fraction as Q
from math import gcd


def require(ok, name):
    if not ok:
        raise ArithmeticError(name)


def log_interval(x):
    # The smaller term count in check_ladder.py suffices for the displayed
    # roots. Here we need extra precision near a large Farey denominator.
    z = Q(x - 1, x + 1)
    require(0 <= z <= Q(1, 2), "log input range")
    lo = 2 * sum(z**i / i for i in range(1, 201, 2))
    return lo, lo + 2*z**201 / (201*(1-z*z))


L2, U2 = log_interval(2)
L3, U3 = log_interval(3)
ALPHA_LO, ALPHA_HI = L2/U3, U2/L3
CAP = Q(63, 20)
W_HI = log_interval(CAP/3)[1] / L3
R = Q("14.3")


def large_lengths():
    u, v = 31867, 50508
    require(L2 > Q(1, 8), "q = 1 excluded")
    require(gcd(u, v) == 1 and
            Q(u*v-1, v*v) < ALPHA_LO < ALPHA_HI < Q(u*v+1, v*v), "grid")
    require(CAP/2 < 2, "all inputs fit in b bits")
    s = 40
    # 2^(s-1) - R*s - 2 is positive and increasing from 40 on.
    require(2**(s-1) > R*s+2 and L2*2**(s-1) > R, "N >= t/2")
    require(4*(R*s+3) <= 58*s and 4*R < 58, "cell count")
    err = Q(3, v) + Q(v, 2**(s-1))
    rate = Q("0.0451")
    require(W_HI < Q("0.045") and err < Q("0.0001"), "frequency bound")
    require(58*s < 2**12 and 12+rate*(R*s+3) < s-1, "log bound at 40")
    require(1/(s*L2)+rate*R < 1, "derivative from 40")
    print("Large-length comparison certified for s >= 40. Hence t < 2^40.")


def descent():
    for j in range(1, 19):
        lo, hi = j*ALPHA_LO, j*ALPHA_HI
        integer = lo // 1
        require(integer+W_HI < lo < hi < integer+1-W_HI, f"spacing at {j}")
    t_max = 2**40
    for a, d, c, e, power, b, next_t in (
        (137528045312, 217976794617, 615582794569, 975675645481, 76, 78, 10190),
        (6291, 9971, 665, 1054, 22, 24, 424),
        (253, 401, 53, 84, 15, None, None),
    ):
        lower = Q(a, d)
        require(c*d - a*e == 1 and d+e > t_max, "Farey gap")
        require(lower < ALPHA_LO < ALPHA_HI < Q(c, e), "Farey bracket")
        require(4*(L2-lower*U3)*2**power > 1, "seed ceiling")
        print(f"t <= {t_max} implies m < 2^{power}.")
        if b is None:
            return 2**power
        require(CAP*(2**power+Q(t_max, 4)) < 2**b, "state ceiling")
        eligible = (b+1+18)//19
        require(b + 4*(b+1)*2**eligible == next_t, "length update")
        t_max = next_t
    raise ArithmeticError("Missing final seed ceiling")


def exhaustive(limit):
    descents = exits = longest = 0
    for m in range(2, limit):
        n, numerator = m, 1
        for i in range(1, 19):
            if n % 2:
                numerator *= 3
                n = 3*n + 1
            n //= 2
            if numerator < 2**i:
                require(n < m, f"failure at seed {m}")
                descents += 1
                break
            if 20*numerator > 63*2**i:
                exits += 1
                break
        else:
            raise ArithmeticError(f"unresolved seed {m}")
        longest = max(longest, i)
    require(descents+exits == limit-2, "incomplete search")
    print(f"Seeds 2..{limit-1}: {descents} descents, {exits} prior exits, "
          f"0 failures, 0 unresolved, maximum {longest} steps.")


if __name__ == "__main__":
    large_lengths()
    exhaustive(descent())
