# CUBES — Perfect Cubes (SPOJ)

<https://www.spoj.com/problems/CUBES>

## Problem

List every cube that splits into three smaller cubes, a³ = b³ + c³ + d³, for
every base a up to 100, with 1 < b ≤ c ≤ d.

The judge sends no input at all. Every run must print the same complete list.

| Input | Output |
|-------|--------|
| None. The test file is empty. | All solutions for a ≤ 100, one per line, sorted by a and then by b. |

Each line has the fixed form `Cube = a, Triple = (b,c,d)`. The three bases on a
line are non-decreasing, and a triple with a smaller b comes first. The complete
answer is 81 lines.

| Constraint | Value |
|------------|-------|
| a | 2 < a ≤ 100 |
| b, c, d | 1 < b ≤ c ≤ d |
| Lines printed | 81 |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |

The statement shows only the first part of the output:

```
Cube = 6, Triple = (3,4,5)
Cube = 12, Triple = (6,8,10)
Cube = 18, Triple = (2,12,16)
Cube = 18, Triple = (9,12,15)
Cube = 19, Triple = (3,10,18)
Cube = 20, Triple = (7,14,17)
Cube = 24, Triple = (12,16,20)
```

The other 74 lines continue the same pattern up to a = 100.

## Idea

Mark every cube on a ruler, then read the missing value straight off its mark.

The program builds a table, `baseOfCube`, that stores the base of every cube up
to 100³ = 1,000,000 and 0 for values that are not cubes. Three loops pick a, b
and c. The fourth value is not searched: `remainder = a³ - b³ - c³` is the cube
that d³ has to supply, so one table lookup returns d. Each (a, b, c) costs one
lookup, and 98,451 of them cover the whole problem. The naive fourth loop takes
3,046,057 inner steps for the same answer.

## Why It Works

1.  A search over a, b and c with b ≤ c < a reaches every sorted triple exactly
    once.
2.  Once a, b and c are fixed, the equation fixes d³. Cubes of positive bases
    are strictly increasing, so at most one d can complete the line.
3.  `baseOfCube[remainder]` returns 0 when the remainder is not a cube. The test
    `d >= c` rejects that 0, because c is at least 2.
4.  The loops run a ascending, then b ascending, then c ascending. That order is
    the required output order.
5.  Two breaks prune dead branches: `b³·3 > a³` means even c = d = b overshoots,
    and `remainder < c³` means d would fall below c.

| Term | Meaning |
|------|---------|
| a³ | the target cube |
| b³ + c³ | the two cubes already chosen |
| remainder = a³ − b³ − c³ | the cube d³ has to supply |
| baseOfCube[remainder] | d, or 0 when the remainder is not a cube |
| d ≥ c | keeps the triple sorted |

**Worked example: a = 18**

18³ = 5832, and two triples reach it.

- b = 2, c = 12: 5832 − 8 − 1728 = 4096 = 16³, so d = 16 and the line is
  `Cube = 18, Triple = (2,12,16)`.
- b = 9, c = 12: 5832 − 729 − 1728 = 3375 = 15³, so d = 15 and the line is
  `Cube = 18, Triple = (9,12,15)`.

The smallest case is a = 6: 216 − 27 − 64 = 125 = 5³, which prints
`Cube = 6, Triple = (3,4,5)`. The full run ends with
`Cube = 100, Triple = (35,70,85)`.

## Code

```cpp
#include <cstdio>
#include <vector>
```

Role: the two headers, for one buffered write and the cube table.

```cpp
  const int maxBase = 100;
  const int cubeLimit = maxBase * maxBase * maxBase;
  const int blockLimit = 1 << 13;
```

Role: the three constants. `cubeLimit` is the largest value any remainder can
reach, and `blockLimit` is an 8 KB output block.

```cpp
  std::vector<unsigned char> baseOfCube(cubeLimit + 1, 0);
  for (int base = 2; base <= maxBase; ++base)
    baseOfCube[base * base * base] = static_cast<unsigned char>(base);
```

Role: the lookup table. One byte per value up to 100³, and each cube value gets
its base. Every other slot keeps 0.

```cpp
  char outputBlock[blockLimit];
  int outputLength = 0;

  for (int a = 2; a <= maxBase; ++a) {
    int a3 = a * a * a;
    for (int b = 2; b < a; ++b) {
      int b3 = b * b * b;
      if (b3 * 3 > a3) break;
      for (int c = b; c < a; ++c) {
        int c3 = c * c * c;
        int remainder = a3 - b3 - c3;
        if (remainder < c3) break;
        int d = baseOfCube[remainder];
        if (d >= c)
```

Role: three loops and one lookup in place of the fourth loop. The `b3 * 3 > a3`
break skips bases that cannot be completed, and the `remainder < c3` break keeps
d at or above c.

```cpp
          outputLength += snprintf(outputBlock + outputLength,
                                   blockLimit - outputLength,
                                   "Cube = %d, Triple = (%d,%d,%d)\n", a, b, c, d);
      }
    }
  }

  fwrite(outputBlock, 1, outputLength, stdout);
  return 0;
}
```

Role: format and flush. All 81 lines fit in the 8 KB block, so the program makes
one write for the whole answer.

## Complexity

| Phase | Time | Space |
|-------|------|-------|
| Cube table | one pass over 1,000,001 slots | 1 MB |
| Triple search | 98,451 lookups at a ≤ 100 | O(1) |
| Output | 81 formatted lines | 8 KB block |

Total time is O(N³) for N = 100, roughly one million simple steps. Total space
is O(N³), one byte per value up to N³. The naive fourth loop is O(N⁴) and spends
3,046,057 inner steps on the same answer.

Takeaway: one cubic table turns a four-deep search into a three-deep search.
