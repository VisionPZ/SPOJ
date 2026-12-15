# SPOJ

![C++17](https://img.shields.io/badge/C%2B%2B-17-blue) ![Nim](https://img.shields.io/badge/Nim-2.4.2-yellowgreen) ![2400+ problems](https://img.shields.io/badge/problems-2400%2B-brightgreen) ![GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-lightgrey)

## What it is

SPOJ is an online judge: it feeds a program input and checks its output against a time limit. The solutions are grouped into topic folders; each folder has its own README index. Each problem folder holds four files:

- **`solution.cpp` / `solution.nim`** - one file, no comments, bulk input, block output. C++ covers big integers, tight limits, and problems where Nim is not accepted; Nim handles the remaining cases. A few legacy problems use `solution.c`, `solution.bf`, or `solution.java`.
- **`gen.py`** - independent oracle that generates sample, edge, wide, random and max-output cases.
- **`test.sh`** - byte diff, hard kill, time gate, output gate.
- **`README.md`** - Problem, Idea, Why It Works, Code, Complexity.

Cases are generated, not committed. The pre-submission gate is `skills/spoj/tools/pre_submit.sh <CODE>`.

## Index

| Category | Problems |
|---|---|
| [Basic implementation](basic-implementation/README.md) | 293 |
| [Graphs & trees](graphs-trees/README.md) | 339 |
| [Math & combinatorics](math-combinatorics/README.md) | 405 |
| [Dynamic programming](dynamic-programming/README.md) | 277 |
| [Number theory & big integers](number-theory/README.md) | 286 |
| [Greedy, search & enumeration](greedy-search-enumeration/README.md) | 239 |
| [Geometry & grids](geometry-grids/README.md) | 178 |
| [Strings & text](strings-text/README.md) | 178 |
| [Data structures, bits & simulation](data-structures/README.md) | 197 |
| [Blocked problems](blocked/README.md) | 5 |
| [Difficult problems](difficult/README.md) | 0 |

Counts are directories that contain a solution source.

## Status

Live per-problem table with local suite level, gate state, and recorded online verdict: [docs/Team/Solutions.md](docs/Team/Solutions.md).

Campaign state: pages 1-27 of the SPOJ classical listing are fully accepted (1350 problems), with `GP1` the only open entry (judge wrong answer, recorded as RECHECK). Pages 28-29 are in progress.

## License

GPL-3.0. See [LICENSE](LICENSE).
