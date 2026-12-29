"""Finite consistency checks for three parts of the argument.

These examples have no role as search certificates or as proof of a theorem.
"""

from fractions import Fraction as Q
from itertools import product


def require(statement, context):
    if not statement:
        raise ArithmeticError(context)


def shortcut(x):
    return (3 * x + 1) // 2 if x % 2 else x // 2


def shortcut_examples(length=12):
    """All residue classes at the chosen depth, including a repeat at 1."""
    seen = set()
    for seed in range(1, 2**length + 1):
        states, coeff = [seed], [Q(1)]
        word, correction = [], Q(1)
        for i in range(length):
            x = states[-1]
            odd = x % 2
            word.append(odd)
            if odd:
                correction *= 1 + Q(1, 3 * x)
            states.append(shortcut(x))
            coeff.append(Q(3**sum(word), 2**(i + 1)))
            require(states[-1] == seed * coeff[-1] * correction, (seed, i, "product"))
        seen.add(tuple(word))

        # Test the telescoping relation on off-origin segments too.
        for start in (0, 1, length // 2):
            total, shifted = Q(0), Q(1)
            for end in range(start + 1, length + 1):
                total += coeff[start] / coeff[end - 1]
                shifted *= 1 + Q(1, 4 * states[end-1] + 1)
                ratio = coeff[end] / coeff[start]
                require(4 * states[end] + 1 == (4 * states[start] + 1) * ratio * shifted,
                        (seed, start, end, "shifted product"))
                require((4 * states[end] + 1) / ratio == 4 * states[start] + 1 + total,
                        (seed, start, end, "telescoping"))
                if states[end] == states[start]:
                    require(ratio < 1, (seed, start, end, "loop"))
    require(len(seen) == 2**length, "distinct parity words")
    print(f"Shortcut  {len(seen)} residue classes at length {length}")


def phases(cap, length):
    """Return all singleton cuts and one interior point per arc in 3^theta."""
    # Preimages in [1,3) of 1 and K/3 at offset i are obtained by
    # multiplying by 2^i and reducing by powers of three.
    cuts = set()
    for i in range(length + 1):
        for boundary in (Q(1), cap / 3):
            x = boundary * 2**i
            while x >= 3:
                x /= 3
            cuts.add(x)
    ends = sorted(cuts) + [Q(3)]
    require(ends[0] == 1, "phase origin")
    for left, right in zip(ends, ends[1:]):
        yield left
        yield (left + right) / 2


def lifted_paths(cap, phase, length):
    """Enumerate the lifts allowed by eligibility and by parity increments."""
    baseline, eligible, x = [0], [3 * phase <= cap], phase
    for _ in range(length):
        step = int(x < 2)
        x *= Q(3**step, 2)
        require(1 <= x < 3, "normalized phase")
        baseline.append(baseline[-1] + step)
        eligible.append(3 * x <= cap)
    pairs = [i for i in range(length) if eligible[i] and eligible[i + 1]]
    for i in pairs:
        require(i + 1 not in pairs, (phase, i, "overlapping pairs"))
        require(baseline[i + 1] - baseline[i] == 1, (phase, i, "pair increment"))
    bound = 2**(sum(eligible) - 2 * len(pairs)) * 3**len(pairs)
    choices = [(0, 1) if e else (0,) for e in eligible]
    paths = set()
    for lifts in product(*choices):
        counts = [a + b for a, b in zip(baseline, lifts)]
        parity = tuple(b - a for a, b in zip(counts, counts[1:]))
        if all(x in (0, 1) for x in parity):
            paths.add((lifts[0], parity))
    require(len(paths) <= bound, (cap, phase, length, "lift count"))
    return paths


def direct_paths(cap, phase, length):
    """Enumerate coefficient paths directly without phases or lift counts."""
    paths = set()

    def visit(x, first, parity):
        if 1 <= x <= cap:
            if len(parity) == length:
                paths.add((first, parity))
            else:
                visit(x / 2, first, parity + (0,))
                visit(3 * x / 2, first, parity + (1,))

    visit(phase, 0, ())
    visit(3 * phase, 1, ())
    return paths


def phase_examples(max_length=12):
    for cap in (Q(11, 2), Q(23, 4)):
        total = 0
        for length in range(1, max_length + 1):
            cells = list(phases(cap, length))
            require(len(cells) <= 4 * (length + 1), (length, "cell count"))
            for phase in cells:
                paths = direct_paths(cap, phase, length)
                require(paths == lifted_paths(cap, phase, length), (cap, length, phase))
                total += 1
        print(f"Cap {cap}  {total} boundary and interior cases at lengths 1..{max_length}")


def affine_word(word):
    """Compose F and R formally as (P*n + B)/Q."""
    p, b, q = 1, 0, 1
    for rise in word:
        if rise:
            p, b, q = 9 * p, 9 * b + q, 8 * q
        else:
            p, b, q = 3 * p, 3 * b, 4 * q
    return p, b, q


def run_word(seed, word):
    """Determine each branch from the actual input, then compare coordinates."""
    x, rises = seed, 0
    normalized, correction = Q(seed), Q(1)
    seen, above = set(), True
    for i, rise in enumerate(word):
        if above:
            require(x not in seen and x >= seed, (word, seed, i, "distinct inputs"))
            require(normalized <= seed + Q(i, 9), (word, seed, i, "normalized bound"))
            seen.add(x)
        old = x
        if x % 4 == 0:
            x = 3 * x // 4
            require(not rise and x % 3 == 0, (word, seed, i, "fall"))
        elif x % 8 == 7:
            normalized += Q(2**(2 * i + rises), 9 * 3**(i + rises))
            correction *= 1 + Q(1, 9 * x)
            rises += 1
            x = (9 * x + 1) // 8
            require(rise and x % 3 == 2, (word, seed, i, "rise"))
        else:
            raise ArithmeticError((word, seed, i, "unexpected terminal input"))
        y = 6 * old + 1
        for _ in range(2 + rise):
            y = shortcut(y)
        require(y == 6 * x + 1, (word, seed, i, "shortcut coordinate"))
        ratio = Q(3**(i + 1 + rises), 2**(2 * (i + 1) + rises))
        require(x == ratio * normalized == seed * ratio * correction, (word, seed, i))
        above = above and ratio > 1
    return x


def yah_examples(length=10):
    count = 0
    for word in product((0, 1), repeat=length):
        p, b, q = affine_word(word)
        rises = sum(word)
        require(p == 3**(length + rises) and q == 2**(2 * length + rises), word)
        require(Q(b, q) <= Q(9, 8)**length - 1, (word, "additive bound"))
        representative = (-b * pow(p, -1, q)) % q
        if representative < 8:
            representative += q
        for seed in (representative, representative + q):
            endpoint = run_word(seed, word)
            require(p * seed + b == q * endpoint, (word, seed, "affine endpoint"))
        count += 1
    print(f"YAH  {count} legal words at length {length}, two starts per word")


if __name__ == "__main__":
    shortcut_examples()
    phase_examples()
    yah_examples()
    print("PASS  Finite examples only.")
