"""Rational bounds for the numerical steps of the corridor argument.

Run with Python 3.9 or later. No floating-point arithmetic, files or network.
Each check raises ArithmeticError on failure, including under python -O.
"""

from dataclasses import dataclass
from fractions import Fraction as Q
from math import gcd


def check(condition, label):
    if not condition:
        raise ArithmeticError(label)


@dataclass(frozen=True)
class Interval:
    """Closed interval with rational endpoints. Products allow either sign."""

    lo: Q
    hi: Q

    def __post_init__(self):
        check(isinstance(self.lo, Q) and isinstance(self.hi, Q), "rational endpoints")
        check(self.lo <= self.hi, "interval order")

    def __add__(self, other):
        other = interval(other)
        return Interval(self.lo + other.lo, self.hi + other.hi)

    __radd__ = __add__

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return other + (-self)

    def __mul__(self, other):
        other = interval(other)
        products = [x * y for x in (self.lo, self.hi) for y in (other.lo, other.hi)]
        return Interval(min(products), max(products))

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = interval(other)
        check(other.lo > 0, "strictly positive divisor interval")
        return self * Interval(1 / other.hi, 1 / other.lo)


def interval(x):
    if isinstance(x, Interval):
        return x
    check(isinstance(x, (int, Q)), "exact input required")
    return Interval(Q(x), Q(x))


def log_bound(x):
    """Enclose ln(x) for rational x >= 1 by 40 positive terms and a tail."""
    check(isinstance(x, (int, Q)) and x >= 1, "ln input")
    z = Q(x - 1, x + 1)
    # Each denominator in the omitted terms is at least 81.
    lower = sum(2 * z ** j / j for j in range(1, 81, 2))
    return Interval(lower, lower + 2 * z**81 / (81 * (1 - z*z)))


def show(name, value):
    """Print a coarser enclosing interval. Checks use the unrounded endpoints."""
    def decimal(integer):
        whole, part = divmod(abs(integer), 10**12)
        sign = "-" if integer < 0 else ""
        return f"{sign}{whole}.{part:012d}"

    bounds = interval(value)
    lower = (bounds.lo * 10**12) // 1
    upper = -((-bounds.hi * 10**12) // 1)
    print(f"{name} in [{decimal(lower)}, {decimal(upper)}]")


LN2 = log_bound(2)
LN3 = log_bound(3)
ALPHA = LN2 / LN3
DELTA = 1 - ALPHA
C = 2 - LN3 / LN2
S0 = 2**18
ETA = Q("0.00006")
LIMIT = Q("0.99986")


def binary_entropy(p):
    check(isinstance(p, Q) and 0 < p < 1, "binary entropy domain")
    return (p * log_bound(1 / p) + (1 - p) * log_bound(1 / (1 - p))) / LN2


def grid():
    u, v = 31867, 50508
    check(gcd(u, v) == 1, "reduced grid")
    diff = ALPHA - Q(u, v)
    scaled = diff * v**2
    check(-1 < scaled.lo <= scaled.hi < 1, "grid approximation")
    check(S0 - 1 >= 40, "N >= 2^(s-1) implies N >= 2^40")
    error = Q(3, v) + Q(v, 2**40)
    check(error < ETA, "frequency tolerance")
    show("log_3(2)", ALPHA)
    show("v^2 * (alpha-u/v)", scaled)
    show("3/v + v/2^40", error)


def row(cap, beta, H, upper):
    print(f"Cap {cap}, beta = {beta}")
    check(3 < cap < 9 and beta > 2, "two lifts and superquadratic growth")
    check(cap < 8 * LN3.lo, "constant converting a seed to a slope bound")
    # For i < t and m <= 2 t^beta, x_i <= K(2 t^beta + t/4).
    check(cap * (2 + Q(1, 4)) < 16, "distinct states below 2^b")
    w = log_bound(cap / 3) / LN3
    check(0 < DELTA.lo and DELTA.hi < w.lo, "adjacent eligible phases")
    check(w.hi < min(ALPHA.lo, 2 * DELTA.lo), "no wrap and no triple")
    check(0 < C.lo and C.hi < 1, "pair saving")
    check(w.hi + ETA < 1 and w.lo - DELTA.hi > ETA, "averaging intercept and pair lower bound")
    adjusted = w - C * (w - DELTA) + (1 + C) * ETA
    check(adjusted.hi < upper < H, "coefficient from the phase and pair counts")
    check(beta * H <= LIMIT, "coefficient of s")
    show("  w", w)
    show("  adjusted coefficient", adjusted)
    show("  beta H", beta * H)

    # To bound b <= beta s + 5 by t/2 = 2^(s-1), check the value
    # and derivative at S0. The derivative of the exponential increases.
    check(beta * S0 + 5 < 2**(S0 - 1), "N >= t/2 at S0")
    check(beta < LN2.lo * 2**(S0 - 1), "N >= t/2 thereafter")
    check(4 * beta < 9 and 4 * (beta * S0 + 6) <= 9 * S0, "D <= 9s")
    check((log_bound(9) / LN2).hi + 1 + 5 * H < 8, "additive overhead")


def counting():
    check(S0 == 262144, "threshold in log2 coordinates")
    row(Q(11, 2), Q("2.10"), Q("0.4761"), Q("0.476004"))
    row(Q(23, 4), Q("2.001"), Q("0.49968"), Q("0.499673"))
    # f(s) = (1-LIMIT) s - log2(s) - 9. Its derivative is increasing.
    margin = (1 - LIMIT) * S0 - 18 - 9
    check(margin == Q("9.70016") > Q("9.7"), "strict contradiction at S0")
    check((1 - LIMIT) * S0 * LN2.lo > 1, "increasing gap from S0")
    show("margin at s = 262144", margin)


def restricted():
    theta = log_bound(Q(4, 3)) / log_bound(Q(3, 2))
    p = Q("0.7095")
    check(Q(1, 2) < p < theta.lo <= theta.hi < 1, "YAH rise threshold")
    # H2 is decreasing on (1/2,1), while 2+p is increasing.
    gamma = Q("0.321")
    bound = binary_entropy(p) / (2 + p)
    check(bound.hi < Q("0.3209") < gamma, "YAH entropy exponent")
    correction = log_bound(Q(9, 8)) / LN2 / (2 + theta)
    check(correction.hi < 1, "sublinear YAH additive term")
    check(Q(2, 3) < Q("0.7") < 1, "room for the additive term")
    show("YAH theta", theta)
    show("H2(0.7095)/(2+0.7095)", bound)
    show("log2(9/8)/(2+theta)", correction)
    eps = Q("0.001")
    power = (1 + eps) / (1 - gamma)
    ceiling, excursion = Q("1.475"), Q("1.64")
    check(1 - gamma == Q("0.679"), "dyadic tail power")
    check(1 < power < ceiling, "YAH seed exponent")
    occupation = gamma * (ceiling + excursion)
    check(occupation == Q("0.999915") < 1, "vanishing fraction of low multipliers")
    show("YAH seed power", power)
    show("YAH occupancy power", occupation)


def escape():
    p = Q("0.6")
    main = p * (LN3 / LN2)
    additive = LN3 / LN2 - 1
    entropy = binary_entropy(p)
    check(0 < additive.lo and additive.hi < main.lo, "shortcut additive exponent")
    check(main.hi < Q("0.96"), "shortcut contraction estimate")
    check(Q(1, 2) < p and entropy.hi < Q("0.971"), "shortcut binomial exponent")
    check(max(Q("0.96"), Q("0.971")) < Q("0.98") < 1, "summable dyadic bound")
    show("0.6 log2(3)", main)
    show("H2(0.6)", entropy)


if __name__ == "__main__":
    grid()
    counting()
    restricted()
    escape()
    print("PASS  Numerical inequalities certified by rational arithmetic.")
