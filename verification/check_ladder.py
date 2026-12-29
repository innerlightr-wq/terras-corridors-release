"""Certify five corridor thresholds and check finite word counts.

Only Python's standard library is needed. All comparisons use exact rationals.
The exponent bounds M are inputs. This script does not prove them or test the
finiteness of the exceptional sets.
"""

from fractions import Fraction as Q


def log_bounds(x):
    """Enclose log(x) by summing 40 terms and bounding the tail geometrically."""
    x = Q(x)
    if not 1 <= x <= 3:
        raise ValueError(x)
    z = (x - 1) / (x + 1)
    lower = 2 * sum(z**k / k for k in range(1, 81, 2))
    return lower, lower + 2 * z**81 / (81 * (1 - z*z))


L2, U2 = log_bounds(2)
L3, U3 = log_bounds(3)
C_LO, C_HI = 2 - U3 / L2, 2 - L3 / U2
D_LO, D_HI = 1 - U2 / L3, 1 - L2 / U3
JOIN = Q(9, 2)


def rate_bounds(cap):
    """Enclose h(K) = w - c max(w - delta, 0) on 3 <= K < 6."""
    if not 3 <= cap < 6:
        raise ValueError(cap)
    a, b = log_bounds(Q(cap) / 3)
    lo, hi = a / U3, b / L3
    if cap <= JOIN:
        return lo, hi
    return (lo - C_HI * max(hi - D_LO, 0),
            hi - C_LO * max(lo - D_HI, 0))


def thresholds():
    # Both slopes in w are positive. Strict endpoint comparisons therefore
    # certify the displayed digits without rounding a cap up to the root.
    if not 0 < C_LO <= C_HI < 1:
        raise ArithmeticError("Failed to certify the slopes")
    for m, digits, example in (
        ("14.3",  "3.2395626069643694", "63/20"),
        ("8.616", "3.4079831977519011", "17/5"),
        ("5.117", "3.7184644514849643", "37/10"),
        ("3",     "4.3267487109222251", "43/10"),
        ("2",     "5.7544603800454956", "23/4"),
    ):
        left = Q(digits)
        places = len(digits.split(".")[1])
        step = Q(1, 10**places)
        if not rate_bounds(left)[1] < 1 / Q(m) < rate_bounds(left + step)[0]:
            raise ArithmeticError(f"Root bracket failed for M={m}")
        if not 3 <= Q(example) < left:
            raise ArithmeticError(f"Example cap failed for M={m}")
        print(f"M={m:5s}  0 < K_M - {digits} < 10^-{places}  example K={example}")


def word_counts(depth=60):
    # At date i, the least possible power of 3 is the first one >= 2^i.
    # The next power divided by 2^i is the exact cap for a second lift.
    hits = []
    power = 1
    for i in range(depth + 1):
        while power < 2**i:
            power *= 3
        hits.append(Q(3 * power, 2**i))
    cuts = sorted({h for h in hits if h <= JOIN})
    caps = cuts + [(a + b) / 2 for a, b in zip(cuts, cuts[1:])]
    caps.extend(map(Q, ("63/20", "17/5", "37/10", "43/10")))

    for cap in caps:
        # Independent integer recurrence. The key is 3^(number of ones).
        # Extend each surviving word by a zero or a one, then test its value.
        counts = {1: 1}
        for i in range(1, depth + 1):
            following = {}
            for num, count in counts.items():
                for nxt in (num, 3 * num):
                    if 2**i <= nxt and nxt * cap.denominator <= cap.numerator * 2**i:
                        following[nxt] = following.get(nxt, 0) + count
            counts = following
            eligible = sum(h <= cap for h in hits[:i+1])
            # At equality K=9/2, the initial pair is pinned to 00.
            pinned = 2 if cap == JOIN else 1
            if sum(counts.values()) != 2**(eligible - pinned):
                raise ArithmeticError(f"Count failed at K={cap}, b={i}")
    print(f"Word counts agree for b=1..{depth} at {len(caps)} caps "
          f"({len(cuts)} boundary values, {len(cuts)-1} midpoints, 4 examples).")


if __name__ == "__main__":
    thresholds()
    word_counts()
