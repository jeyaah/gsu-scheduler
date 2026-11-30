"""Module 4 - Route Finder.

The campus map is a weighted, undirected graph: vertices are locations, edges
are walkways, and the weight of an edge is its length in metres.

Algorithms
  Shortest path   Dijkstra's algorithm. Keep the best known distance d(v) to
                  every location. Repeatedly finalize the unfinalized location
                  with the smallest d, then 'relax' its edges:
                      if d(u) + w(u,v) < d(v):  d(v) = d(u) + w(u,v)
  Minimum spanning tree (MST)
                  Kruskal's algorithm. Sort the edges by length and add an edge
                  only if it does not close a cycle (checked with union-find).
                  A tree on n vertices has exactly n - 1 edges.
  BFS / DFS       Traversals from a start vertex, visiting neighbors in
                  alphabetical order. BFS uses a queue (level by level);
                  DFS goes as deep as possible first (recursion/stack).
"""
import heapq
import os
import sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import load_csv


def read_map(filename):
    """Return (adjacency {loc: {neighbor: distance}}, list of edges (a, b, w))."""
    adj, edges = {}, []
    for row in load_csv(filename):
        a, b = row["Location A"].strip(), row["Location B"].strip()
        w = int(row["Distance (m)"])
        adj.setdefault(a, {})[b] = w          # walkways go both ways
        adj.setdefault(b, {})[a] = w
        edges.append((a, b, w))
    return adj, edges


# ---------------------------------------------------------------- Dijkstra ---
def dijkstra(adj, source, show_steps=True):
    """Return (dist, previous). Prints each finalized location and updates."""
    dist = {v: float("inf") for v in adj}
    prev = {v: None for v in adj}
    dist[source] = 0
    heap = [(0, source)]
    done = set()
    step = 1
    while heap:
        d, u = heapq.heappop(heap)
        if u in done:
            continue
        done.add(u)
        updates = []
        for v in sorted(adj[u], key=str.lower):
            if v in done:
                continue
            new = d + adj[u][v]
            if new < dist[v]:
                old = dist[v]
                dist[v], prev[v] = new, u
                heapq.heappush(heap, (new, v))
                updates.append(f"{v}: {'inf' if old == float('inf') else old} -> {new} "
                               f"({d} + {adj[u][v]})")
        if show_steps:
            print(f"  Step {step}: finalize {u} (distance {d})"
                  + (f"; updates: {'; '.join(updates)}" if updates else "; no updates"))
        step += 1
    return dist, prev


def path_to(prev, target):
    path = []
    while target is not None:
        path.append(target)
        target = prev[target]
    return path[::-1]


# ----------------------------------------------------------------- Kruskal ---
def kruskal(adj, edges, show_steps=True):
    """Return (list of MST edges, total length)."""
    parent = {v: v for v in adj}

    def find(x):                      # root of x's set (with path compression)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    mst, total = [], 0
    for a, b, w in sorted(edges, key=lambda e: (e[2], e[0], e[1])):
        ra, rb = find(a), find(b)
        if ra != rb:                  # different components -> no cycle
            parent[ra] = rb
            mst.append((a, b, w))
            total += w
            if show_steps:
                print(f"  ADD    {a} -- {b} ({w} m)   running total = {total}")
        elif show_steps:
            print(f"  SKIP   {a} -- {b} ({w} m)   would form a cycle")
        if len(mst) == len(adj) - 1:
            break
    return mst, total


# ------------------------------------------------------------- BFS and DFS ---
def bfs(adj, start):
    order, seen, queue = [], {start}, deque([start])
    while queue:
        u = queue.popleft()
        order.append(u)
        for v in sorted(adj[u], key=str.lower):
            if v not in seen:
                seen.add(v)
                queue.append(v)
    return order


def dfs(adj, start):
    order, seen = [], set()

    def visit(u):
        seen.add(u)
        order.append(u)
        for v in sorted(adj[u], key=str.lower):
            if v not in seen:
                visit(v)

    visit(start)
    return order


# -------------------------------------------------------------------- main ---
def run_module4(filename="A5_campus_map.csv", source="Main Gate",
                targets=("Computer Lab", "Dormitory")):
    print("\n=== Module 4: Route Finder ===")
    adj, edges = read_map(filename)
    print(f"Locations ({len(adj)}): {', '.join(sorted(adj))}")
    print(f"Walkways: {len(edges)}")

    print(f"\n--- (a) Shortest paths from {source} (Dijkstra) ---")
    dist, prev = dijkstra(adj, source)
    print("\nFinal distances:")
    for v in sorted(adj, key=lambda v: dist[v]):
        print(f"  {v}: {dist[v]} m")
    for t in targets:
        p = path_to(prev, t)
        print(f"\nRESULT: {source} to {t}: {' -> '.join(p)}  =  {dist[t]} m")

    print("\n--- (b) Minimum spanning tree (Kruskal) ---")
    mst, total = kruskal(adj, edges)
    print(f"\nRESULT: MST has {len(mst)} edges (= {len(adj)} locations - 1):")
    for a, b, w in mst:
        print(f"  {a} -- {b}: {w} m")
    print(f"  Total length = {' + '.join(str(w) for _, _, w in mst)} = {total} m")

    print(f"\n--- Traversals from {source} (neighbors in alphabetical order) ---")
    print("BFS: " + " -> ".join(bfs(adj, source)))
    print("DFS: " + " -> ".join(dfs(adj, source)))
    return dist, mst, total


if __name__ == "__main__":
    run_module4()