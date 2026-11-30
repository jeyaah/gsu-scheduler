"""Module 2 - Logic Rule Validator.

Math idea: a compound statement built from the variables P, Q, R, E with the
connectives NOT, AND, OR, IMPLIES, IFF has a truth value for each assignment
of True/False. With 4 variables there are 2^4 = 16 assignments (rows).
  - Tautology     : true in ALL rows
  - Contradiction : false in ALL rows
  - Contingency   : true in some rows and false in others

Method:
  1. Read the rule text from the CSV and parse it into a tree (a parser that
     follows the usual precedence: NOT, then AND, then OR, then IMPLIES, then IFF).
  2. For each of the 16 rows, evaluate every sub-statement bottom-up.
  3. Print the truth table (one column per sub-statement = the working steps)
     and classify the rule.

Formulas used:
  p -> q   is   (not p) or q
  p <-> q  is   (p -> q) and (q -> p), i.e. true when p and q have equal values
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import load_csv

VARIABLES = ["P", "Q", "R", "E"]


# ---------------------------------------------------------------- parsing ---
def tokenize(text):
    """Split '(P ∧ R) → E' into ['(', 'P', '∧', 'R', ')', '→', 'E']."""
    tokens = []
    for ch in text:
        if ch.isspace():
            continue
        if ch in "()¬∧∨→↔" or ch in VARIABLES:
            tokens.append(ch)
        else:
            raise ValueError(f"Unknown symbol '{ch}' in statement: {text}")
    return tokens


class Parser:
    """Recursive-descent parser. Each method handles one precedence level.

    Tree nodes are tuples: ('var','P'), ('not',a), ('and',a,b), ('or',a,b),
    ('imp',a,b), ('iff',a,b).
    """

    def __init__(self, tokens):
        self.t = tokens
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def eat(self, expected=None):
        tok = self.peek()
        if tok is None or (expected and tok != expected):
            raise ValueError(f"Expected '{expected}' but found '{tok}'")
        self.i += 1
        return tok

    def parse(self):
        node = self.iff()
        if self.peek() is not None:
            raise ValueError(f"Unexpected '{self.peek()}'")
        return node

    def iff(self):                      # lowest precedence: ↔
        left = self.imp()
        while self.peek() == "↔":
            self.eat()
            left = ("iff", left, self.imp())
        return left

    def imp(self):                      # →  (right-associative)
        left = self.or_()
        if self.peek() == "→":
            self.eat()
            return ("imp", left, self.imp())
        return left

    def or_(self):                      # ∨
        left = self.and_()
        while self.peek() == "∨":
            self.eat()
            left = ("or", left, self.and_())
        return left

    def and_(self):                     # ∧
        left = self.not_()
        while self.peek() == "∧":
            self.eat()
            left = ("and", left, self.not_())
        return left

    def not_(self):                     # ¬  (highest precedence)
        if self.peek() == "¬":
            self.eat()
            return ("not", self.not_())
        return self.atom()

    def atom(self):
        tok = self.peek()
        if tok == "(":
            self.eat("(")
            node = self.iff()
            self.eat(")")
            return node
        if tok in VARIABLES:
            self.eat()
            return ("var", tok)
        raise ValueError(f"Unexpected token '{tok}'")


# ------------------------------------------------------------- evaluation ---
def to_text(node):
    """Turn a tree back into text, always bracketed so there is no ambiguity."""
    kind = node[0]
    if kind == "var":
        return node[1]
    if kind == "not":
        return "¬" + to_text(node[1])
    sym = {"and": "∧", "or": "∨", "imp": "→", "iff": "↔"}[kind]
    return f"({to_text(node[1])} {sym} {to_text(node[2])})"


def evaluate(node, env):
    """Truth value of a tree for an assignment env, e.g. {'P': True, ...}."""
    kind = node[0]
    if kind == "var":
        return env[node[1]]
    if kind == "not":
        return not evaluate(node[1], env)
    a, b = evaluate(node[1], env), evaluate(node[2], env)
    if kind == "and":
        return a and b
    if kind == "or":
        return a or b
    if kind == "imp":
        return (not a) or b          # p -> q  ==  (not p) or q
    if kind == "iff":
        return a == b                # p <-> q  ==  same truth value
    raise ValueError(kind)


def subformulas(node, found=None):
    """List every compound sub-statement, smallest first, no duplicates."""
    if found is None:
        found = []
    if node[0] == "var":
        return found
    for child in node[1:]:
        if isinstance(child, tuple):
            subformulas(child, found)
    if node not in found:
        found.append(node)
    return found


def classify(results):
    if all(results):
        return "TAUTOLOGY (true in every row)"
    if not any(results):
        return "CONTRADICTION (false in every row)"
    return "CONTINGENCY (true in some rows, false in others)"


# ------------------------------------------------------------------ main ----
def check_rule(rule_id, statement, meaning="", show_table=True):
    """Parse one rule, print its truth table, and return its classification."""
    tree = Parser(tokenize(statement)).parse()
    columns = subformulas(tree) or [tree]   # last one is the whole rule (a lone variable has no sub-statements)
    labels = [to_text(c) for c in columns]

    print(f"\n--- {rule_id}: {statement} ---")
    if meaning:
        print(f"Meaning: {meaning}")

    rows = list(itertools.product([True, False], repeat=len(VARIABLES)))
    results = []
    header = " | ".join(f"{v:^3}" for v in VARIABLES) + " | " + " | ".join(
        f"{lab:^{max(len(lab), 1)}}" for lab in labels)
    if show_table:
        print(header)
        print("-" * len(header))

    for values in rows:
        env = dict(zip(VARIABLES, values))
        cells = [evaluate(c, env) for c in columns]
        results.append(cells[-1])
        if show_table:
            line = " | ".join(f"{'T' if env[v] else 'F':^3}" for v in VARIABLES)
            line += " | " + " | ".join(
                f"{'T' if val else 'F':^{len(lab)}}" for val, lab in zip(cells, labels))
            print(line)

    n_true = sum(results)
    print(f"True in {n_true} of {len(rows)} rows, false in {len(rows) - n_true}.")
    verdict = classify(results)
    print(f"RESULT: {rule_id} is a {verdict}")
    return verdict


def run_module2(filename="A3_rules.csv"):
    print("\n=== Module 2: Logic Rule Validator ===")
    print("Variables: P = prerequisite passed, Q = in lab section, "
          "R = fees paid, E = enrolled")
    summary = {}
    for row in load_csv(filename):
        summary[row["Rule"]] = check_rule(
            row["Rule"].strip(), row["Statement"].strip(), row["Meaning"].strip())
    print("\n=== Summary ===")
    for rule, verdict in summary.items():
        print(f"{rule}: {verdict.split(' (')[0]}")
    return summary


if __name__ == "__main__":
    run_module2()