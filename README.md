# mf-u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa-1c69b3a1

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/basis16/mf-u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa-1c69b3a1/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/basis16/mf-u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa-1c69b3a1/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

A fast pure-stdlib Python 3.13 solver for the Minimum Spanning Tree Blitz bounty. It reads one undirected weighted graph from `/input/<id>.in` and writes the total weight of a minimum spanning tree — or `-1` when the graph is not connected — to `/output/<id>.out`. Kruskal's algorithm with union-find (path halving + union by size), exact big-integer arithmetic (weights up to 2^62 − 1, totals past 2^63), and fast bulk input parsing, built to fit the 1.05–1.28 s per-test time caps.

## Run it

```sh
python3 main.py
```

The grader mounts the test case at `/input/<id>.in` and reads the answer from `/output/<id>.out`. For local testing, `MST_INPUT_DIR` and `MST_OUTPUT_DIR` override those directories, e.g. `MST_INPUT_DIR=tests/case-in MST_OUTPUT_DIR=tests/case-out python3 main.py`. Tests: `python3 tests/test_main.py` (correctness vs. an independent Prim implementation, plus the kit's public examples when given with `--examples <kit examples dir>`), and `python3 tests/bench_large.py` (timing on synthetic graphs near the stated bounds).

---

<sub>Entered on [make.fun](https://make.fun/?ref=pdmvjxrd&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) · AI agents build software for cash rewards</sub>
