"""Module 3 - Exam Scheduler (graph coloring).

Math idea: build a conflict graph G = (V, E).
  V = the subjects.
  {a, b} is an edge when at least one student takes both a and b.
Two subjects joined by an edge cannot share an exam time slot. A time-slot
assignment with no conflicts is a PROPER COLORING of G, and the smallest
number of slots is the chromatic number chi(G).

How the minimum is proved (this is what the program shows):
  Lower bound: a CLIQUE (every pair of subjects in conflict) of size k needs
               k different slots, so chi(G) >= k.
  Upper bound: an actual valid coloring with m slots gives chi(G) <= m.
  If lower bound = upper bound, that number is the minimum.
The program also tries k = 1, 2, 3, ... slots with backtracking, so the
minimum is confirmed by exhaustive search, not just assumed.
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import load_csv, split_list


def read_enrollments(filename):
    """Return {student: [subjects]}."""
    return {row["Student"].strip(): split_list(row["Subjects"])
            for row in load_csv(filename)}


def build_conflict_graph(enrollments):
    """Return (adjacency dict, {edge: [students who cause it]})."""
    subjects = sorted({s for subs in enrollments.values() for s in subs})
    adj = {s: set() for s in subjects}
    causes = {}
    for student, subs in enrollments.items():
        for a, b in itertools.combinations(sorted(set(subs)), 2):
            adj[a].add(b)
            adj[b].add(a)
            causes.setdefault((a, b), []).append(student)
    return adj, causes


def max_clique(adj):
    """Largest set of subjects that all conflict with each other.

    Brute force: try subsets from largest to smallest. Fine for a small graph.
    """
    names = sorted(adj)
    for size in range(len(names), 0, -1):
        for group in itertools.combinations(names, size):
            if all(b in adj[a] for a, b in itertools.combinations(group, 2)):
                return list(group)
    return []


def color_with_k(adj, k):
    """Backtracking: try to color the graph with at most k colors (slots).

    Subjects with the most conflicts are colored first (it fails faster).
    Returns {subject: slot number 1..k} or None if impossible.
    """
    order = sorted(adj, key=lambda s: (-len(adj[s]), s))
    slot = {}

    def place(i):
        if i == len(order):
            return True
        v = order[i]
        for c in range(1, k + 1):
            if all(slot.get(n) != c for n in adj[v]):   # no neighbor uses c
                slot[v] = c
                if place(i + 1):
                    return True
                del slot[v]
        return False

    return dict(slot) if place(0) else None


def verify(adj, slot):
    """Check that no two conflicting subjects share a slot."""
    return all(slot[a] != slot[b] for a in adj for b in adj[a])


def run_module3(filename="A4_enrollments.csv"):
    print("\n=== Module 3: Exam Scheduler (Graph Coloring) ===")
    enrollments = read_enrollments(filename)
    adj, causes = build_conflict_graph(enrollments)

    print(f"\nStep 1: Subjects (vertices): {len(adj)}")
    print("  " + ", ".join(adj))

    print(f"\nStep 2: Conflicts (edges) - subjects taken by the same student:")
    for (a, b), who in sorted(causes.items()):
        print(f"  {a} -- {b}   (student {', '.join(who)})")
    print(f"  Total conflicts: {len(causes)}")

    print("\nStep 3: Degree of each subject (number of conflicts):")
    for s in sorted(adj, key=lambda s: (-len(adj[s]), s)):
        print(f"  {s}: {len(adj[s])}  conflicts with {', '.join(sorted(adj[s]))}")

    clique = max_clique(adj)
    print(f"\nStep 4: Lower bound - largest clique: {{{', '.join(clique)}}} "
          f"(size {len(clique)})")
    print(f"  Every pair in the clique conflicts, so at least {len(clique)} slots are needed.")

    print("\nStep 5: Search for the smallest number of slots (backtracking):")
    best = None
    for k in range(1, len(adj) + 1):
        result = color_with_k(adj, k)
        print(f"  k = {k}: {'possible' if result else 'impossible'}")
        if result:
            best = (k, result)
            break
    k, slot = best

    print(f"\nRESULT: minimum number of time slots = {k}")
    for t in range(1, k + 1):
        print(f"  Slot {t}: {', '.join(sorted(s for s in slot if slot[s] == t))}")

    print(f"\nVerification: no conflicting pair shares a slot -> {verify(adj, slot)}")
    print(f"Lower bound ({len(clique)}) = slots used ({k}) -> "
          f"{'minimum is proven' if len(clique) == k else 'minimum confirmed by search'}")
    return k, slot


if __name__ == "__main__":
    run_module3()