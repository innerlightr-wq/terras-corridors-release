"""Test the proposed exact prefix count without irrational arithmetic.

Run with Python >= 3.9. All comparisons are integer or rational.
The direct recursion branches on the next parity, testing exact coefficients.
The independent count uses eligible phases and pairs, without generating words.
"""
from fractions import Fraction as F
from itertools import product


def count_direct(K, depth):
    # Key = 3^d. The common power of 2 in the denominator is two_i.
    states = {1: 1}
    two_i = 1
    p, q = K.numerator, K.denominator
    for _ in range(depth):
        two_i *= 2
        next_states = {}
        for u, paths in states.items():
            for v in (u, 3*u):
                if two_i <= v and q*v <= p*two_i:
                    next_states[v] = next_states.get(v, 0)+paths
        states = next_states
        yield sum(states.values())


def count_pairs(K, depth):
    # Base = 3^ceil(i*alpha), the least power of 3 >= 2^i.
    base = two_i = 1
    p, q = K.numerator, K.denominator
    last = True  # index zero qualifies
    E, P = 1, 0
    for i in range(1, depth+1):
        two_i *= 2
        if base < two_i:
            base *= 3
        eligible = 3*q*base <= p*two_i
        E += int(eligible)
        P += int(eligible and last)
        last = eligible
        if E < 2*P or P < 1:
            raise ArithmeticError(("unexpected pair counts", K, i, E, P))
        yield 2**(E-2*P) * 3**(P-1)


def count_by_words(K, depth):
    # Brute force every binary string and check every prefix without using lifts.
    p, q = K.numerator, K.denominator
    count = 0
    for word in product((0, 1), repeat=depth):
        num = den = 1
        for bit in word:
            num *= 3 if bit else 1
            den *= 2
            if not den <= num or q*num > p*den:
                break
        else:
            count += 1
    return count


def main():
    # Test each open interval of the cap parameter and every possible
    # point of change for all prefix comparisons through depth 64.
    cuts = {F(9, 2), F(6)}
    for i in range(65):
        for d in range(i+1):
            t = F(3**d, 2**i)
            if F(9, 2) <= t < 6:
                cuts.add(t)
    cuts = sorted(cuts)
    caps = set(cuts[:-1]) | {(a+b)/2 for a,b in zip(cuts,cuts[1:])}
    long_caps = [F(9,2), F(5), F(11,2), F(23,4), F(575446038,100000000), F(59999,10000)]
    for K in sorted(caps | set(long_caps)):
        depth = 4096 if K in long_caps else 64
        for b, (got, want) in enumerate(zip(count_direct(K,depth),count_pairs(K,depth)),1):
            if got != want:
                raise ArithmeticError(("recursion",K,b,got,want))
            if K in long_caps and b <= 16 and got != count_by_words(K,b):
                raise ArithmeticError(("enumeration",K,b,got))
        if K in long_caps:
            print(f"K={K}: all binary words at each depth 1..16 and coefficient recursion at 1..4096 passed")
    print(f"Cap partition through depth 64: {len(cuts)-1} half-open intervals, {len(caps)} left endpoints and midpoints tested in total")
    print("PASS. These are finite consistency checks. The general proof is in manuscript/note.tex.")


if __name__ == "__main__":
    main()
