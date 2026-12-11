"""Correctness tests for main.py.

Checks the solver against an independent Prim implementation (heap-based,
written separately from the Kruskal solver) on many small random graphs
including loops, repeated edges, zero weights, weights near 2**62, and
disconnected graphs, plus hand-checked edge cases. Optionally also runs
the kit's public examples end to end through main.py as a subprocess:

    python3 tests/test_main.py [--examples <kit examples dir>]

The examples directory is expected to hold input/<id>.in and
reference/<id>.out files.
"""

import heapq
import os
import random
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from main import solve  # noqa: E402


def prim_reference(n, edges):
    """Independent MST weight via Prim's algorithm; -1 if disconnected."""
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        if u == v:
            continue
        adj[u].append((w, v))
        adj[v].append((w, u))
    if n == 1:
        return 0
    seen = [False] * n
    seen[0] = True
    heap = [(w, v) for w, v in adj[0]]
    heapq.heapify(heap)
    total = 0
    count = 1
    while heap and count < n:
        w, v = heapq.heappop(heap)
        if seen[v]:
            continue
        seen[v] = True
        total += w
        count += 1
        for w2, to in adj[v]:
            if not seen[to]:
                heapq.heappush(heap, (w2, to))
    return total if count == n else -1


def encode(n, edges):
    lines = [f"{n} {len(edges)}"]
    lines += [f"{u} {v} {w}" for u, v, w in edges]
    return ("\n".join(lines) + "\n").encode()


def test_hand_cases():
    cases = [
        # (n, edges, expected)
        (4, [(0, 1, 1), (1, 2, 2), (2, 3, 3), (0, 3, 4), (1, 3, 5)], 6),
        (3, [(0, 1, 5)], -1),  # vertex 2 isolated
        (1, [], 0),
        (2, [], -1),
        (2, [(0, 1, 0)], 0),
        (2, [(0, 0, 7), (1, 1, 9)], -1),  # only loops
        (3, [(0, 1, 10), (0, 1, 3), (1, 2, 4), (0, 2, 4)], 7),  # repeated edge
        # weights near 2**62, total past 2**63
        (3, [(0, 1, (1 << 62) - 1), (1, 2, (1 << 62) - 1),
             (0, 2, (1 << 62) - 1)], 2 * ((1 << 62) - 1)),
        # float-precision trap: weights 2**53..2**54, differ by 1
        (3, [(0, 1, (1 << 53) + 1), (1, 2, (1 << 53) + 3),
             (0, 2, (1 << 53) + 2)], (1 << 53) + 1 + (1 << 53) + 2),
        (5, [(0, 1, 0), (1, 2, 0), (2, 3, 0), (3, 4, 0)], 0),  # all zero
        # disconnected despite huge weights inside each component
        (4, [(0, 1, (1 << 62) - 1), (2, 3, (1 << 62) - 1)], -1),
    ]
    for n, edges, expected in cases:
        got = solve(encode(n, edges))
        assert got == expected, f"n={n} edges={edges}: got {got}, want {expected}"
    print(f"hand cases: {len(cases)} passed")


def test_random_small(trials=400):
    rng = random.Random(20261211)
    for t in range(trials):
        n = rng.randint(1, 14)
        m = rng.randint(0, 40)
        edges = []
        for _ in range(m):
            u = rng.randrange(n)
            v = rng.randrange(n)
            # mix of tiny weights, zero, and huge weights near 2**62
            r = rng.random()
            if r < 0.4:
                w = rng.randint(0, 3)
            elif r < 0.7:
                w = rng.randint(0, 1000)
            else:
                w = rng.randint((1 << 53), (1 << 62) - 1)
            edges.append((u, v, w))
        expected = prim_reference(n, edges)
        got = solve(encode(n, edges))
        assert got == expected, (
            f"trial {t}: n={n} edges={edges}: got {got}, want {expected}")
    print(f"random small: {trials} trials passed")


def run_examples(examples_dir):
    in_dir = os.path.join(examples_dir, "input")
    ref_dir = os.path.join(examples_dir, "reference")
    ids = sorted(f[:-3] for f in os.listdir(in_dir) if f.endswith(".in"))
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for case_id in ids:
        with tempfile.TemporaryDirectory() as tmp:
            cin = os.path.join(tmp, "in")
            cout = os.path.join(tmp, "out")
            os.makedirs(cin)
            os.makedirs(cout)
            with open(os.path.join(in_dir, case_id + ".in"), "rb") as f:
                data = f.read()
            with open(os.path.join(cin, case_id + ".in"), "wb") as f:
                f.write(data)
            env = dict(os.environ)
            env["MST_INPUT_DIR"] = cin
            env["MST_OUTPUT_DIR"] = cout
            r = subprocess.run(
                [sys.executable, os.path.join(repo, "main.py")],
                env=env, capture_output=True, text=True, timeout=60)
            assert r.returncode == 0, f"{case_id}: exit {r.returncode}: {r.stderr}"
            with open(os.path.join(cout, case_id + ".out")) as f:
                got = f.read().strip()
            with open(os.path.join(ref_dir, case_id + ".out")) as f:
                want = f.read().strip()
            assert got == want, f"{case_id}: got {got}, want {want}"
            print(f"example {case_id}: OK (answer {got})")
    print(f"kit examples: {len(ids)} passed")


def main():
    test_hand_cases()
    test_random_small()
    args = sys.argv[1:]
    if "--examples" in args:
        run_examples(args[args.index("--examples") + 1])
    print("ALL TESTS PASSED")


if __name__ == "__main__":
    main()
