"""Minimum Spanning Tree Blitz: fastest solver.

Reads one undirected weighted graph from /input/<id>.in and writes the
total weight of a minimum spanning tree (or -1 when the graph is not
connected) to /output/<id>.out.

Algorithm: Kruskal with union-find (path halving + union by size).
The find step lives in the small ``_find`` helper below so the main
loop stays readable; it does exactly the same path-halving walk the
inlined version did.  Parsing is bulk: the whole file is read at once
and split into integers with the C-level ``map(int, data.split())``.
Edges are kept as ``(u, v, w)`` triples and sorted by weight with
``operator.itemgetter``, which is also C-level.  All arithmetic is
exact Python integers, so weights up to 2**62 - 1 and totals past 2**63
are handled exactly.

Standard library only, no network, no threads.  Local testing hooks:
MST_INPUT_DIR / MST_OUTPUT_DIR override the default /input and /output
directories; the grader never sets them.
"""

import os
from operator import itemgetter

INPUT_DIR = os.environ.get("MST_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MST_OUTPUT_DIR", "/output")


def _find(par, x):
    """Root of x with path halving: each visited node jumps to its grandparent."""
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


def solve(data):
    """Return the MST total weight, or -1 if the graph is disconnected."""
    it = map(int, data.split())
    n = next(it)
    next(it)  # m: the edge count; zip below consumes exactly 3*m numbers
    edges = list(zip(it, it, it))
    edges.sort(key=itemgetter(2))

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    par = parent
    sz = size
    for u, v, w in edges:
        ru = _find(par, u)
        rv = _find(par, v)
        if ru != rv:
            if sz[ru] < sz[rv]:
                ru, rv = rv, ru
            par[rv] = ru
            sz[ru] += sz[rv]
            total += w
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def main():
    names = os.listdir(INPUT_DIR)
    name = None
    for nm in names:
        if nm.endswith(".in"):
            name = nm
            break
    if name is None:
        name = names[0]
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(INPUT_DIR, name), "rb") as f:
        data = f.read()
    answer = solve(data)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(os.path.join(OUTPUT_DIR, stem + ".out"), "w") as f:
        f.write(str(answer))
        f.write("\n")


if __name__ == "__main__":
    main()
