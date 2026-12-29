"""Tests for the guards of the corridor certificate, not for its arithmetic.

These answer three questions a reviewer should not have to take on trust:
whether the production descent itself (not a local recomputation) rejects the
withdrawn quadratic shortcut, whether an unproved cutoff can be slipped in on
the command line, and whether any guard disappears under `python3 -O`.

Run with `python3 -I test_guards.py` or `make check-guards`.  Every failure
raises, so the exit status is nonzero in both ordinary and optimised modes.
"""
from fractions import Fraction as Q
import ast, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_corridors as c
import farey


def need(ok, label):
    if not ok:
        raise ArithmeticError(label)


def test_production_step():
    """The real descend() must take the certified step at T = 380994.

    A regression that recomputes the two block lengths locally still passes if
    the shortcut is restored inside descend() itself.  This reads the step
    record that descend() produces, so it cannot be satisfied that way: with
    the ceiling capped at T^2 the step returns 5991 instead of 9770.
    """
    log, steps = [], []
    c.descend(Q(37, 10), 380994, "guard", log, steps)
    need(steps[0] == (380994, 1170383238475, 42, 9728, 9770),
         f"production descent took a wrong step at T=380994: {steps[0]}")
    need([s[0] for s in steps] == [380994, 9770, 504, 211, 92, 77],
         f"production descent chain changed: {[s[0] for s in steps]}")
    print("  production descent at T = 380994: step", steps[0])


def test_cutoff_override_refused():
    """--start below a row's certified cutoff must fail, in all three branches."""
    cases = [([], 0), ([], 1), ([], 99), ([], 109999),
             (["--conditional"], 0), (["--conditional"], 1),
             (["--conditional"], 40959), (["--ten-thirds"], 4095)]
    for extra, value in cases:
        for opt in ([], ["-O"]):
            r = subprocess.run([sys.executable, "-I"] + opt +
                               [os.path.join(HERE, "check_corridors.py"),
                                "--start", str(value)] + extra,
                               capture_output=True, text=True, timeout=600)
            need(r.returncode != 0,
                 f"--start {value} {' '.join(extra)} {' '.join(opt)} "
                 f"was accepted below the certified cutoff")
            need("below the certified cutoff" in r.stderr,
                 f"--start {value} failed for the wrong reason: {r.stderr[-200:]}")
    # a value at or above the certified cutoff is sound and is accepted
    need(c.start_from(100, None, "x") == 100, "default start must be certified")
    need(c.start_from(100, 100, "x") == 100, "equal start must be accepted")
    need(c.start_from(100, 10 ** 6, "x") == 10 ** 6, "larger start is sound")
    print(f"  {2 * len(cases)} below-cutoff overrides refused, "
          f"at-or-above accepted")


def test_no_bare_assertions():
    """No guard may be a bare assert, which `python3 -O` deletes."""
    for name in sorted(os.listdir(HERE)):
        if not name.endswith(".py"):
            continue
        tree = ast.parse(open(os.path.join(HERE, name)).read(), name)
        bad = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Assert)]
        need(not bad, f"{name} uses assert at line(s) {bad}; -O would drop it")
    print("  no bare assertions in any checker")


def test_domain_guards_under_O():
    """The farey domain guards must still raise with assertions disabled."""
    prog = ("import sys; sys.path.insert(0, %r); import farey\n"
            "for bad in ((0, 3), (2, 3), (-1, 5)):\n"
            "    try: farey.ln_frac(bad[0], bad[1], 64); raise SystemExit(9)\n"
            "    except ArithmeticError: pass\n"
            "try: farey.ln_scaled(5, 64); raise SystemExit(9)\n"
            "except ArithmeticError: pass\n") % HERE
    r = subprocess.run([sys.executable, "-I", "-O", "-c", prog],
                       capture_output=True, text=True, timeout=120)
    need(r.returncode == 0, "a farey domain guard vanished under -O")
    print("  farey domain guards survive -O")


def test_cutoff_rows_are_tight():
    """Deliberately wrong rows and caps must be refused, not absorbed.

    Each perturbation below breaks exactly one hypothesis of the cutoff
    argument.  A checker that accepted any of them would be certifying the
    conclusion rather than deriving it.
    """
    rows = {r[0]: r for r in c.CUTOFF_ROWS}
    K10 = Q(10, 3)
    base = rows[K10]
    cases = [
        ("H raised above the slope bound",
         (base[0], base[1], base[2], base[3], Q(1, 10), base[5], base[6], base[7])),
        ("H lowered below the eligible fraction",
         (base[0], base[1], base[2], base[3], Q("0.0959"), base[5], base[6], base[7])),
        ("grid u/v replaced by a non-approximation",
         (base[0], base[1], base[2], base[3], base[4], 2, 3, base[7])),
        ("D below 4R, so 4(b+1) <= Ds cannot persist",
         (base[0], base[1], base[2], 39, base[4], base[5], base[6], base[7])),
        ("cutoff exponent S cut to 100, breaking the entropy comparison",
         (base[0], 100, base[2], base[3], base[4], base[5], base[6], base[7])),
        ("J reduced to 0, so the states need not fit below 2^b",
         (base[0], base[1], 0, base[3], base[4], base[5], base[6], base[7])),
    ]
    for label, row in cases:
        try:
            c.cutoff_exponent(*row, [])
        except ArithmeticError:
            continue
        need(False, f"the row test accepted a broken row: {label}")
    # a cap above the threshold 3^(11/10) must fail the slope test at R = 10
    over = (Q(17, 5), base[1], base[2], base[3], base[4], base[5], base[6], base[7])
    try:
        c.cutoff_exponent(*over, [])
        need(False, "the row test accepted the cap 17/5, above 3^(11/10)")
    except ArithmeticError:
        pass
    need(c.cutoff_exponent(*base, []) == base[1], "the genuine row must still pass")
    print(f"  {len(cases) + 1} broken cutoff rows refused, the genuine one accepted")


def test_descent_requires_strict_decrease():
    """A step that does not decrease must stop the descent, not be accepted."""
    log, steps = [], []
    T, M = c.descend(Q(10, 3), 1 << 20, "guard", log, steps)
    need(all(steps[i][4] < steps[i][0] for i in range(len(steps) - 1)),
         "a non-decreasing step was treated as progress")
    need(steps[-1][4] >= steps[-1][0] or T == 18,
         "the descent did not terminate at a fixed point")
    print(f"  descent at 10/3 from 2^20: {len(steps)} steps, terminal t <= {T}, m <= {M}")


def test_appendix_c_band_certificate():
    """The shipped band certificate must reject the defects that were found.

    These drive `appendix_c_bands.band_certificate`, which `check_appendix_c.py`
    itself calls, so the production path is the one under test.
    """
    import appendix_c_bands as ab
    n = ab.band_certificate(ab.TAIL_CUTOFF)
    need(n == 59, f"the genuine certificate must give 59 bands, got {n}")

    # (1) the transposed recurrence, which yields convergents of 1/theta
    try:
        ab.band_certificate(ab.TAIL_CUTOFF, seed=ab.SEED_RECIPROCAL)
        need(False, "the reciprocal recurrence was accepted")
    except ArithmeticError:
        pass
    # it really does produce the convergents of log_3 2
    wrong = ab.convergents(100, seed=ab.SEED_RECIPROCAL)[:6]
    need([(p, q) for p, q in wrong] == [(1,1),(1,2),(2,3),(5,8),(12,19),(41,65)],
         f"the reciprocal seed no longer reproduces the known defect: {wrong}")
    right = ab.convergents(100)[:6]
    need([(p, q) for p, q in right] == [(1,1),(2,1),(3,2),(8,5),(19,12),(65,41)],
         f"the correct seed does not give the convergents of log_2 3: {right}")

    # (2) incomplete denominator coverage must be refused
    try:
        ab.band_certificate(1 << 40)
        need(False, "a certificate stopping short of 2^102 was accepted")
    except ArithmeticError as e:
        need("coverage" in str(e) or "short" in str(e),
             f"coverage shortfall refused for the wrong reason: {e}")

    # (3) a lowered analytic-tail cutoff must not silently pass
    lowered = 1 << 101
    try:
        k = ab.band_certificate(lowered)
        need(False, f"the cutoff 2^101 was accepted with {k} bands")
    except ArithmeticError:
        pass
    print(f"  band certificate: 59 bands; reciprocal seed, short coverage and a "
          f"lowered cutoff all refused")


def test_logarithmic_input_attribution():
    """Each cutoff row must report the input it actually uses."""
    rows = {r[0]: r for r in c.CUTOFF_ROWS}
    want = {Q(16, 5): "Rhin", Q(6479, 2000): "Rhin", Q(10, 3): "(P)", Q(37, 10): "(E)"}
    for K, label in want.items():
        log = []
        c.cutoff_exponent(*rows[K], log)
        line = log[-1]
        need(f"certified from {label}" in line,
             f"K = {K} is attributed wrongly: {line}")
        for other in {"Rhin", "(P)", "(E)"} - {label}:
            need(f"certified from {other}" not in line,
                 f"K = {K} also claims {other}: {line}")
    print(f"  all {len(want)} cutoff rows attribute their logarithmic input correctly")


def test_no_vacuous_guards():
    """No guard may be a condition that cannot fail."""
    import ast
    names = {"chk", "need", "require"}
    bad = []
    for fn in sorted(os.listdir(HERE)):
        if not fn.endswith(".py"):
            continue
        tree = ast.parse(open(os.path.join(HERE, fn)).read(), fn)
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in names and node.args):
                continue
            a = node.args[0]
            if isinstance(a, ast.Constant) and a.value is True:
                bad.append((fn, node.lineno, "literal True"))
            if isinstance(a, ast.IfExp) and isinstance(a.test, ast.Constant):
                bad.append((fn, node.lineno, "conditional with a constant test"))
            if isinstance(a, ast.Compare) and len(a.comparators) == 1:
                if ast.dump(a.left) == ast.dump(a.comparators[0]):
                    bad.append((fn, node.lineno, "compares an expression with itself"))
                # Also catch two sides that are different spellings of the same
                # constant, which is how the G check escaped the earlier detector.
                elif all(isinstance(x, ast.Eq) for x in a.ops):
                    try:
                        env = {"Q": Q, "__builtins__": {"abs": abs}}
                        lv = eval(compile(ast.Expression(a.left), "<l>", "eval"), env, {})
                        rv = eval(compile(ast.Expression(a.comparators[0]), "<r>", "eval"),
                                  env, {})
                        if lv == rv:
                            bad.append((fn, node.lineno,
                                        "both sides are the same constant"))
                    except Exception:
                        pass
    need(not bad, f"vacuous guard(s): {bad}")
    print("  no guard in any checker is a condition that cannot fail")


if __name__ == "__main__":
    print("Guard tests:")
    test_production_step()
    test_cutoff_override_refused()
    test_no_bare_assertions()
    test_domain_guards_under_O()
    test_cutoff_rows_are_tight()
    test_descent_requires_strict_decrease()
    test_appendix_c_band_certificate()
    test_logarithmic_input_attribution()
    test_no_vacuous_guards()
    print("All guard tests passed.")
