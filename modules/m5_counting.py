"""Module 5 - Counting Calculator.

Every solver takes its numbers as ARGUMENTS (nothing is hard-coded inside),
prints the formula, the substitution of the numbers, and the answer.

Formulas
  Permutations        P(n, r) = n! / (n - r)!        order matters, no repeats
  Combinations        C(n, r) = n! / (r! (n - r)!)   order does not matter
  Circular seating    (n - 1)!                       rotations are the same
  Two must be adjacent  glue them as one block: 2! * (n - 1)!
  Product rule        multiply the number of choices at each position
  Arrangements with repeated letters   n! / (m1! m2! ...)
  Inclusion-exclusion |A u B u C| = |A|+|B|+|C| - |AnB| - |AnC| - |BnC| + |AnBnC|
  Binomial theorem    (x + y)^n = sum over k of C(n, k) x^(n-k) y^k
  Pascal's triangle   C(n, k) = C(n-1, k-1) + C(n-1, k)
"""
import itertools
import math
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import load_csv


def show(title, formula, substitution, answer, check=None):
    """Print one solved problem in a uniform way."""
    print(f"\n{title}")
    print(f"  Formula     : {formula}")
    print(f"  Substitution: {substitution}")
    print(f"  Answer      : {answer:,}" if isinstance(answer, int) else f"  Answer      : {answer}")
    if check is not None:
        print(f"  Check: {check}")
    return answer


# ------------------------------------------------------------- solvers -----
def permutations(n, r, title="Permutations"):
    """Arrange r of n distinct items: P(n, r) = n!/(n-r)!"""
    if not (0 <= r <= n):
        raise ValueError("need 0 <= r <= n")
    ans = math.factorial(n) // math.factorial(n - r)
    return show(title, "P(n, r) = n! / (n - r)!",
                f"P({n}, {r}) = {n}! / {n - r}! = {math.factorial(n):,} / {math.factorial(n - r):,}", ans)


def combinations(n, r, title="Combinations"):
    """Choose r of n distinct items: C(n, r) = n!/(r!(n-r)!)"""
    if not (0 <= r <= n):
        raise ValueError("need 0 <= r <= n")
    ans = math.factorial(n) // (math.factorial(r) * math.factorial(n - r))
    return show(title, "C(n, r) = n! / (r! (n - r)!)",
                f"C({n}, {r}) = {n}! / ({r}! * {n - r}!)", ans)


def committee_at_least(n1, n2, size, at_least, title="Committee with condition"):
    """Choose `size` people from n1 (group 1) and n2 (group 2), at least
    `at_least` from group 1. Sum over the number k taken from group 1."""
    terms, parts, total = [], [], 0
    for k in range(at_least, min(n1, size) + 1):
        if size - k > n2:
            continue
        t = math.comb(n1, k) * math.comb(n2, size - k)
        terms.append(f"C({n1},{k})*C({n2},{size - k}) = {t}")
        total += t
    # complement check: all committees minus those with fewer than `at_least`
    bad = sum(math.comb(n1, k) * math.comb(n2, size - k) for k in range(0, at_least)
              if 0 <= size - k <= n2)
    check = f"C({n1 + n2},{size}) - (too few from group 1) = {math.comb(n1 + n2, size)} - {bad} = " \
            f"{math.comb(n1 + n2, size) - bad}"
    return show(title, "sum over k >= at_least of C(n1, k) * C(n2, size - k)",
                " + ".join(terms) + f" = {total}", total, check)


def row_seating(n, title="Seating in a row"):
    """n people in n chairs: n!"""
    ans = math.factorial(n)
    return show(title, "n!", f"{n}! = {ans}", ans)


def circular_seating(n, title="Seating around a circle"):
    """Rotations count as the same: (n-1)!"""
    ans = math.factorial(n - 1)
    return show(title, "(n - 1)!", f"({n} - 1)! = {n - 1}! = {ans}", ans)


def adjacent_pair(n, title="Seating with two adjacent"):
    """Two particular people side by side: treat them as one block.
    The block can be ordered 2! ways, and there are (n-1) units to arrange."""
    ans = 2 * math.factorial(n - 1)
    return show(title, "2! * (n - 1)!", f"2! * ({n} - 1)! = 2 * {math.factorial(n - 1)} = {ans}", ans)


def codes(letters, n_letters, digits, n_digits, repeats, title="Room codes"):
    """Codes of n_letters letters then n_digits digits."""
    if repeats:
        ans = letters ** n_letters * digits ** n_digits
        return show(title + " (repeats allowed)", "L^a * D^b  (product rule)",
                    f"{letters}^{n_letters} * {digits}^{n_digits} = {letters ** n_letters:,} * {digits ** n_digits:,}", ans)
    ans = (math.factorial(letters) // math.factorial(letters - n_letters)) * \
          (math.factorial(digits) // math.factorial(digits - n_digits))
    return show(title + " (no repeats)", "P(L, a) * P(D, b)",
                f"P({letters},{n_letters}) * P({digits},{n_digits}) = "
                f"{math.perm(letters, n_letters):,} * {math.perm(digits, n_digits):,}", ans)


def arrange_letters(word, title="Arranging letters"):
    """Distinct arrangements of a word: n! / (product of m_i!)"""
    word = word.upper()
    counts = Counter(word)
    denom = 1
    for m in counts.values():
        denom *= math.factorial(m)
    ans = math.factorial(len(word)) // denom
    repeated = {ch: m for ch, m in counts.items() if m > 1}
    den_txt = " * ".join(f"{m}!" for m in repeated.values()) or "1"
    check = None
    if len(word) <= 9:
        check = f"{len(set(itertools.permutations(word))):,} distinct arrangements counted directly"
    return show(f"{title} ({word})", "n! / (m1! * m2! * ...)  (m = copies of each repeated letter)",
                f"{len(word)}! / ({den_txt}) = {math.factorial(len(word)):,} / {denom}"
                + (f"   [repeated: {repeated}]" if repeated else ""), ans, check)


def inclusion_exclusion(total, a, b, c, ab, ac, bc, abc, title="Inclusion-exclusion"):
    """Union of three sets and the number outside all of them."""
    union = a + b + c - ab - ac - bc + abc
    print(f"\n{title}")
    print("  Formula     : |A u B u C| = |A|+|B|+|C| - |AnB| - |AnC| - |BnC| + |AnBnC|")
    print(f"  Substitution: {a} + {b} + {c} - {ab} - {ac} - {bc} + {abc} = {union}")
    print(f"  At least one club: {union}")
    print(f"  None: total - union = {total} - {union} = {total - union}")
    return union, total - union


def binomial_coefficient(n, a, b, title="Binomial theorem"):
    """Coefficient of x^a y^b in (x + y)^n, where a + b = n."""
    if a + b != n:
        raise ValueError("exponents must add up to n")
    ans = math.comb(n, a)
    return show(f"{title}: coefficient of x^{a} y^{b} in (x + y)^{n}",
                "(x+y)^n = sum C(n,k) x^(n-k) y^k, so the coefficient is C(n, a)",
                f"C({n}, {a}) = {n}! / ({a}! * {b}!)", ans)


def pascal_row(n, title="Pascal's triangle"):
    """Row n (row 0 is just 1) built with C(n,k) = C(n-1,k-1) + C(n-1,k)."""
    row = [1]
    steps = [row]
    for _ in range(n):
        row = [1] + [row[i] + row[i + 1] for i in range(len(row) - 1)] + [1]
        steps.append(row)
    print(f"\n{title}: row {n}")
    print("  Formula     : each entry = sum of the two entries above it")
    for i, r in enumerate(steps):
        print(f"  Row {i:>2}: {' '.join(map(str, r))}")
    return row


# ----------------------------------------------------------- A6 problems ---
def run_a6():
    print("\n--- Table A6 problems (values from the project data) ---")
    rows = {r["ID"]: r for r in load_csv("A6_counting.csv")}   # shows the list
    for pid in rows:
        print(f"  {pid}: {rows[pid]['Problem']}")

    permutations(8, 5, "C1 Timetable: choose and arrange 5 of 8 subjects")
    combinations(12, 4, "C2 Committee of 4 from 12")
    committee_at_least(7, 5, 4, 2, "C3 Committee of 4, at least 2 BSCS (7 BSCS, 5 BSIT)")
    row_seating(6, "C4 Seat 6 in a row")
    circular_seating(6, "C5 Seat 6 around a circular table")
    adjacent_pair(6, "C6 Seat 6 in a row, two must be adjacent")
    codes(26, 3, 10, 2, True, "C7 Room codes")
    codes(26, 3, 10, 2, False, "C8 Room codes")
    arrange_letters("SCHEDULE", "C9 Arrangements")
    inclusion_exclusion(60, 35, 28, 20, 12, 9, 7, 4, "C10 Clubs")
    binomial_coefficient(7, 3, 4, "C11")
    pascal_row(10, "C12")


# ------------------------------------------------------ own-number mode ----
def ask_int(prompt):
    while True:
        try:
            return int(input(prompt).strip())
        except ValueError:
            print("  Please enter a whole number.")


def interactive():
    """Menu so the user can type any numbers."""
    menu = """
Counting calculator - enter your own numbers
  1 Permutations P(n,r)          2 Combinations C(n,r)
  3 Committee with 'at least'    4 Row seating n!
  5 Circular seating (n-1)!      6 Row seating, two adjacent
  7 Codes (repeats allowed)      8 Codes (no repeats)
  9 Arrangements of a word      10 Inclusion-exclusion (3 sets)
 11 Binomial coefficient        12 Pascal's triangle row
  0 Back"""
    while True:
        print(menu)
        c = input("Choose: ").strip()
        try:
            if c == "0":
                return
            elif c == "1":
                permutations(ask_int("n: "), ask_int("r: "))
            elif c == "2":
                combinations(ask_int("n: "), ask_int("r: "))
            elif c == "3":
                committee_at_least(ask_int("Group 1 size: "), ask_int("Group 2 size: "),
                                   ask_int("Committee size: "), ask_int("At least from group 1: "))
            elif c == "4":
                row_seating(ask_int("n: "))
            elif c == "5":
                circular_seating(ask_int("n: "))
            elif c == "6":
                adjacent_pair(ask_int("n: "))
            elif c in ("7", "8"):
                codes(ask_int("Letters available: "), ask_int("Letters in code: "),
                      ask_int("Digits available: "), ask_int("Digits in code: "), c == "7")
            elif c == "9":
                arrange_letters(input("Word: ").strip())
            elif c == "10":
                inclusion_exclusion(ask_int("Total: "), ask_int("|A|: "), ask_int("|B|: "),
                                    ask_int("|C|: "), ask_int("|AnB|: "), ask_int("|AnC|: "),
                                    ask_int("|BnC|: "), ask_int("|AnBnC|: "))
            elif c == "11":
                n = ask_int("n: ")
                binomial_coefficient(n, ask_int("power of x: "), ask_int("power of y: "))
            elif c == "12":
                pascal_row(ask_int("row n: "))
            else:
                print("Invalid choice.")
        except ValueError as e:
            print(f"  Input error: {e}")


def run_module5(ask_user=True):
    print("\n=== Module 5: Counting Calculator ===")
    run_a6()
    if ask_user and input("\nTry your own numbers? (y/n): ").strip().lower() == "y":
        interactive()


if __name__ == "__main__":
    run_module5()