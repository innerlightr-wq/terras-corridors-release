"""Exact rational comparisons for the threshold and reciprocal counting rate.

No prior code is imported. Run with Python 3.9 or later.
"""
from fractions import Fraction as Q


def logarithm(x):
    if x < 1:
        raise ValueError("x >= 1 required")
    z = Q(x-1, x+1)
    s = sum(2*z**j/j for j in range(1,121,2))
    return s, s + 2*z**121 / (121*(1-z*z))


def ratio(u, v):
    if u[0] < 0 or v[0] <= 0:
        raise ValueError("positive bounds required")
    return u[0]/v[1], u[1]/v[0]


def check(condition, label):
    if not condition:
        raise ArithmeticError(label)


def bracket(x, lo, hi, label):
    check(Q(lo) < x[0] <= x[1] < Q(hi), label)
    print(lo, "<", label, "<", hi)


l2, l3 = logarithm(2), logarithm(3)
a = ratio(l2, l3)
inv = ratio(l3, l2)
d = (1-a[1], 1-a[0])
c = (2-inv[1], 2-inv[0])
check(0 < c[0] <= c[1] < 1 and 0 < d[0], "signs")
r = (1-c[1], 1-c[0])
cd = c[0]*d[0], c[1]*d[1]
wstar = ratio((Q(1,2)-cd[1], Q(1,2)-cd[0]), r)
bracket(wstar, "0.5928961385", "0.5928961386", "w_star")


def w(K):
    return ratio(logarithm(Q(K)/3), l3)


lo, hi = "5.7544603800", "5.7544603801"
check(w(lo)[1] < wstar[0] and wstar[1] < w(hi)[0], "strict k bounds")
print(lo, "< K_star <", hi)
w0 = w("5.75")
h = (r[0]*w0[0]+cd[0], r[1]*w0[1]+cd[1])
bracket(h, "0.4995871244", "0.4995871245", "h(23/4)")
bracket(ratio((Q(1),Q(1)), h), "2.0016528671", "2.0016528672", "1/h(23/4)")
print("PASS. Comparisons use rational enclosures.")
