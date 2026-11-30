"""Module 1 - Prerequisite Checker.

Math idea: the prerequisite data is a relation R on the set of courses,
where (a, b) in R means "a must be taken before b". Drawn as a directed graph
(edge a -> b), a valid course order exists exactly when the graph has no
directed cycle. A valid order is a topological ordering.

Method: Kahn's algorithm.
  1. Find every course whose prerequisites are all already taken.
  2. Take them (in alphabetical order, so the output is repeatable).
  3. Repeat. If courses remain but none can be taken, a cycle exists.
Then a depth-first search is used to find and print one actual cycle.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import load_csv, split_list


def read_prereqs(filename):
    """Return ({course: [prerequisites]}, {course: title})."""
    prereqs, titles = {}, {}
    for row in load_csv(filename):
        code = row["Course Code"].strip()
        titles[code] = row["Course Title"].strip()
        prereqs[code] = split_list(row["Prerequisites"])
    return prereqs, titles


def find_cycle(prereqs):
    """Depth-first search that returns one cycle as a list, or None.

    Follows the edges 'course -> its prerequisite'. A node that is 'in
    progress' (GRAY) and is reached again closes a cycle.
    """
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {c: WHITE for c in prereqs}
    stack = []

    def visit(node):
        color[node] = GRAY
        stack.append(node)
        for nxt in sorted(prereqs.get(node, [])):
            if nxt not in color:       # prerequisite not listed as a course
                continue
            if color[nxt] == GRAY:     # back edge -> cycle found
                return stack[stack.index(nxt):] + [nxt]
            if color[nxt] == WHITE:
                found = visit(nxt)
                if found:
                    return found
        stack.pop()
        color[node] = BLACK
        return None

    for course in sorted(prereqs):
        if color[course] == WHITE:
            found = visit(course)
            if found:
                return found
    return None


def check_prereqs(filename, show_steps=True):
    """Run the whole module on one file. Returns (order, cycle)."""
    prereqs, titles = read_prereqs(filename)
    print(f"\n=== Module 1: Prerequisite Checker ({filename}) ===")

    # Prerequisites that are not listed as courses are reported, not ignored.
    for c, plist in prereqs.items():
        for p in plist:
            if p not in prereqs:
                print(f"  Note: {c} lists '{p}', which is not a course in this table.")

    remaining = {c: set(p for p in plist if p in prereqs) for c, plist in prereqs.items()}
    taken, order, step = set(), [], 1

    while remaining:
        ready = sorted(c for c, need in remaining.items() if need <= taken)
        if not ready:
            break
        if show_steps:
            print(f"  Step {step}: can take now -> {', '.join(ready)}")
        for c in ready:
            order.append(c)
            taken.add(c)
            del remaining[c]
        step += 1

    if remaining:
        print("  RESULT: NOT a valid ordering - circular prerequisite detected.")
        cycle = find_cycle(prereqs)
        if cycle:
            # cycle follows 'course -> prerequisite'; reverse to read as 'must precede'
            print("  Cycle: " + " -> ".join(cycle) + "   (each course requires the next)")
        print("  Courses that cannot be scheduled: " + ", ".join(sorted(remaining)))
        return order, cycle

    print("  RESULT: valid ordering (no circular prerequisites).")
    print("  Course order: " + " -> ".join(order))
    return order, None


if __name__ == "__main__":
    check_prereqs("A1_prerequisites.csv")
    check_prereqs("A2_cycle_test.csv")