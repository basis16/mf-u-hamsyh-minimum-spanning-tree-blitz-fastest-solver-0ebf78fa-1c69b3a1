"""Timing + correctness on synthetic graphs near the stated bounds.

Generates cases shaped like the hidden tests (random connected, dense,
long chain, star, disconnected), verifies the answer against the
independent Prim reference from tests/test_main.py, then times main.py
end to end as a subprocess (interpreter start included) and prints the
best of 5 runs per case.

    python3 tests/bench_large.py

Hidden-test caps are 1.05-1.28 s wall per case, interpreter start
included, on the grader's hardware.
"""

import os
import random
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_main import prim_reference  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WMAX = (1 << 62) - 1


def gen_random_connected(n, m, seed):
    rng = random.Random(seed)
    edges = []
    perm = list(range(n))
    rng.shuffle(perm)
    for i in range(1, n):
        edges.append((perm[i], perm[rng.randrange(i)], rng.randrange(WMAX + 1)))
    while len(edges) < m:
        edges.append((rng.randrange(n), rng.randrange(n), rng.randrange(WMAX + 1)))
    return edges


def gen_dense(n, m, seed):
    rng = random.Random(seed)
    edges = []
    for u in range(n):
        for v in range(u + 1, n):
            edges.append((u, v, rng.randrange(WMAX + 1)))
    while len(edges) < m:
        edges.append((rng.randrange(n), rng.randrange(n), rng.randrange(WMAX + 1)))
    rng.shuffle(edges)
    return edges


def gen_chain(n, extra, seed):
    rng = random.Random(seed)
    perm = list(range(n))
    rng.shuffle(perm)
    edges = [(perm[i], perm[i + 1], rng.randrange(WMAX + 1)) for i in range(n - 1)]
    for _ in range(extra):
        edges.append((rng.randrange(n), rng.randrange(n), rng.randrange(WMAX + 1)))
    return edges


def gen_star(n, extra, seed):
    rng = random.Random(seed)
    edges = [(0, v, rng.randrange(WMAX + 1)) for v in range(1, n)]
    for _ in range(extra):
        u = rng.randrange(1, n)
        v = rng.randrange(1, n)
        edges.append((u, v, rng.randrange(WMAX + 1)))
    return edges


def gen_disconnected(n, m, seed):
    rng = random.Random(seed)
    half = n // 2
    edges = []
    while len(edges) < m:
        comp = rng.randrange(2)
        lo = 0 if comp == 0 else half
        hi = half if comp == 0 else n
        edges.append((rng.randrange(lo, hi), rng.randrange(lo, hi),
                      rng.randrange(WMAX + 1)))
    return edges


def run_case(name, n, edges):
    print(f"--- {name}: n={n} m={len(edges)}")
    t0 = time.perf_counter()
    expected = prim_reference(n, edges)
    print(f"    reference Prim: {time.perf_counter() - t0:.2f} s  answer={expected}")
    lines = [f"{n} {len(edges)}"]
    lines += [f"{u} {v} {w}" for u, v, w in edges]
    data = ("\n".join(lines) + "\n").encode()
    print(f"    input bytes: {len(data)}")
    with tempfile.TemporaryDirectory() as tmp:
        cin, cout = os.path.join(tmp, "in"), os.path.join(tmp, "out")
        os.makedirs(cin)
        os.makedirs(cout)
        case_id = "case"
        with open(os.path.join(cin, case_id + ".in"), "wb") as f:
            f.write(data)
        env = dict(os.environ)
        env["MST_INPUT_DIR"] = cin
        env["MST_OUTPUT_DIR"] = cout
        best = None
        for _ in range(5):
            t0 = time.perf_counter()
            r = subprocess.run([sys.executable, os.path.join(REPO, "main.py")],
                               env=env, capture_output=True, text=True, timeout=60)
            dt = time.perf_counter() - t0
            assert r.returncode == 0, f"exit {r.returncode}: {r.stderr}"
            with open(os.path.join(cout, case_id + ".out")) as f:
                got = f.read().strip()
            assert got == str(expected), f"got {got}, want {expected}"
            best = dt if best is None else min(best, dt)
        print(f"    main.py (incl. startup): best of 5 = {best * 1000:.0f} ms  OK")


def main():
    run_case("random connected 50k/100k", 50000,
             gen_random_connected(50000, 100000, 11))
    run_case("dense 390/77865", 390, gen_dense(390, 77865, 12))
    run_case("chain 49800 + 9201", 49800, gen_chain(49800, 9201, 13))
    run_case("star 39600 + 18480", 39600, gen_star(39600, 18480, 14))
    run_case("disconnected 49800/59000", 49800,
             gen_disconnected(49800, 59000, 15))
    print("BENCH DONE")


if __name__ == "__main__":
    main()
