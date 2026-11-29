# SPOJ

![Nim 0.19.4](https://img.shields.io/badge/Nim-0.19.4-yellowgreen) ![1418 problems](https://img.shields.io/badge/problems-1418-brightgreen) ![GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-lightgrey)

## What it is

SPOJ is an online judge: it feeds a program input and checks its output against a time limit. The 1418 write-ups are grouped into topic folders; each folder has its own README index. Each problem folder holds four files:

- **`solution.nim`** — one file, no comments, bulk input, block output.
  Judge-restricted problems use `solution.cpp` (`NUMTH02`, `PLATON`, `QTREE`, `RAHIA`, `SIS110G401`), `solution.c`, `solution.bf`, or `solution.java` where Nim is not accepted. Algebra-heavy problems such as `PERIOD5` also use `solution.cpp`. The page-250 batch uses it for `COVER` and `TCNUMFL`, where Nim lacks the needed speed or big integers.
- **`gen.py`** — independent oracle that generates sample, edge, wide, random and max-output cases.
- **`test.sh`** — byte diff, hard kill, time gate, output gate.
- **`README.md`** — Problem, Idea, Why It Works, Code, Complexity.

Cases are generated, not committed.

## Index

| Category | Problems |
|---|---|
| [Strings & text](strings-text/README.md) | 124 |
| [Geometry & grids](geometry-grids/README.md) | 117 |
| [Graphs & trees](graphs-trees/README.md) | 106 |
| [Dynamic programming](dynamic-programming/README.md) | 99 |
| [Number theory & big integers](number-theory/README.md) | 139 |
| [Greedy, search & enumeration](greedy-search-enumeration/README.md) | 764 |
| [Data structures, bits & simulation](data-structures/README.md) | 67 |
| [Blocked problems](blocked/README.md) | 9 |

## License

GPL-3.0. See [LICENSE](LICENSE).
