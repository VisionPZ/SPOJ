# SPOJ

![Nim 0.19.4](https://img.shields.io/badge/Nim-0.19.4-yellowgreen) ![1511 problems](https://img.shields.io/badge/problems-1511-brightgreen) ![GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-lightgrey)

## What it is

SPOJ is an online judge: it feeds a program input and checks its output against a time limit. The 1509 write-ups are grouped into topic folders; each folder has its own README index. Each problem folder holds four files:

- **`solution.cpp` / `solution.nim`** — one file, no comments, bulk input, block output. C++ covers big integers, tight limits, and problems where Nim is not accepted; Nim handles the remaining cases. A few legacy problems use `solution.c`, `solution.bf`, or `solution.java`.
- **`gen.py`** — independent oracle that generates sample, edge, wide, random and max-output cases.
- **`test.sh`** — byte diff, hard kill, time gate, output gate.
- **`README.md`** — Problem, Idea, Why It Works, Code, Complexity.

Cases are generated, not committed.

## Index

| Category | Problems |
|---|---|
| [Basic implementation](basic-implementation/README.md) | 229 |
| [Graphs & trees](graphs-trees/README.md) | 216 |
| [Math & combinatorics](math-combinatorics/README.md) | 199 |
| [Dynamic programming](dynamic-programming/README.md) | 188 |
| [Number theory & big integers](number-theory/README.md) | 186 |
| [Greedy, search & enumeration](greedy-search-enumeration/README.md) | 171 |
| [Geometry & grids](geometry-grids/README.md) | 123 |
| [Strings & text](strings-text/README.md) | 100 |
| [Data structures, bits & simulation](data-structures/README.md) | 99 |
| [Blocked problems](blocked/README.md) | 11 |
| [Difficult problems](difficult/README.md) | 0 |

## Status

Live per-problem table with local suite level, gate state, and recorded online verdict: [docs/Team/Solutions.md](docs/Team/Solutions.md). Refresh it with `python3 .spoj/solutions_status.py`.

## License

GPL-3.0. See [LICENSE](LICENSE).
