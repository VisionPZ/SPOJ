# DOUBLEVI — Double Vision (SPOJ)

<https://www.spoj.com/problems/DOUBLEVI/>

## Problem

Determine whether each symbol in a font grid can be uniquely identified by inspecting one or two of its inked positions, and mark those positions. The input gives `n` symbols, each drawn on an `r` by `c` pixel grid. A dot `.` is empty, a lowercase `o` is inked.

A single position identifies a symbol when that symbol has ink there and no other symbol does. A pair of positions identifies a symbol when that symbol has ink at both and no other symbol has ink at both. When both rules apply, the single-position rule wins. The topmost-leftmost pixel among ties.

Constraints and limits for the task:

| item | bound |
|---|---|
| rows per grid `r` | `<= 10` |
| columns per grid `c` | `<= 79 / n` |
| symbols per test case | unlimited |
| termination | `0 0 0` |
| judge languages | All |
| judge limit | 1000 ms, 1536 MB |

Sample input:

```
3 2 2
oo oo .o
o. .o o.
3 2 2
oo oo .o
o. .o oo
5 5 3
.o. .o. oo. oo. o.o
o.o .o. ..o ..o o.o
o.o .o. .o. oo. ooo
o.o .o. o.. ..o ..o
.o. .o. ooo oo. ..o
1 2 4
.o..
...o
0 0 0
```

Sample output:

```
Test 1
impossible
Test 2
#o #o .o
#. .# ##
Test 3
.#. .o. #o. oo. o.#
#.o .#. ..o ..o o.o
o.o .o. .o. #o. ooo
o.o .o. #.. ..o ..o
.o. .o. ooo #o. ..o
Test 4
.#..
...o
```

Six pixels carry `#` in Test 3, each identifying a distinct digit. Symbol 1 needs a pair because its column overlaps digit 0 in every row.

A naive four-nested loop costs `O(n * r * c * n)`, which is fine for small grids but the problem caps rows at 10 so any approach stays well under 1 s.

## Idea

Compare each symbol's inked positions against every other symbol, like checking whether one guest's nametag is unique at a party. A single position is a nametag that only one guest wears. A pair is a combination of two nametags that together belong to only one guest. Scan the inked positions of each symbol in row-major order and pick the first working single; if none, pick the first working pair by checking other symbols in the same order.

A brute force that tests every candidate pair against every other symbol costs `O(n * p^2 * n)` where `p` is the number of ink pixels per symbol (at most `r * c <= 10 * (79/2) = 395` for the smallest grid). With `n` up to perhaps a few dozen, the overhead stays negligible.

## Why It Works

1. A symbol is a binary matrix. Two symbols are distinct when their matrices differ in at least one position.
2. A single position at `(row, col)` disambiguates when the symbol has `o` there and all other symbols have `.` there.
3. A pair `(p1, p2)` disambiguates when the symbol has `o` at both positions and no other symbol has `o` at both positions — a `1,1` pattern found only in this symbol.
4. Iterating inked pixels by row-major order guarantees the topmost-leftmost tie-break: the first candidate is the best possible choice.
5. The rule that `#` counts as equals to `o` when checking other symbols matches the judge's semantics: a marked position still holds ink underneath.

Key identifiers in the program:

| term | meaning |
|---|---|
| `nSymbols` | number of font symbols in the current test case |
| `rows`, `cols` | grid dimensions for each symbol |
| `grids[sym][row]` | string of `.`, `o` and later `#` for one symbol row |
| `inkPixels` | list of `(row, col)` of every `o` in the symbol |
| `unique` | whether the candidate pixel or pair passes the no-other check |

Worked trace on Test 2, symbol 2: inked at `(0,1)` and `(1,0)`. Single `(0,1)` fails because symbol 0 also has it. Single `(1,0)` fails because symbol 0 has it. Pair `(0,1)+(1,0)` fails because symbol 0 has both. No other pair exists, so the test case prints `#o #o .o / #. .# ##` with both pixels marked on symbol 0 and symbol 1.

## Code

**Pixel checker for one symbol.** `inkPixels` collects every `o`. The first loop tries each single position; the nested loops try each pair.

```cpp
      bool found = false;

      for (size_t i = 0; i < inkPixels.size() && !found; i++) {
        int r = inkPixels[i].row;
        int c = inkPixels[i].col;
        bool unique = true;
        for (int other = 0; other < nSymbols && unique; other++) {
          if (other == sym) continue;
          if (grids[other][r][c] != '.') {
            unique = false;
          }
        }
        if (unique) {
          grids[sym][r][c] = '#';
          found = true;
        }
      }
```

**Pair search.** The secondary loop starts `i2` at `i1 + 1` so no pair is tested twice and the topmost-leftmost tie-break holds automatically.

```cpp
      for (size_t i1 = 0; i1 < inkPixels.size() && !found; i1++) {
        for (size_t i2 = i1 + 1; i2 < inkPixels.size() && !found; i2++) {
          Pixel p1 = inkPixels[i1];
          Pixel p2 = inkPixels[i2];
          bool unique = true;
          for (int other = 0; other < nSymbols && unique; other++) {
            if (other == sym) continue;
            if (grids[other][p1.row][p1.col] != '.' &&
                grids[other][p2.row][p2.col] != '.') {
              unique = false;
            }
          }
          if (unique) {
            grids[sym][p1.row][p1.col] = '#';
            grids[sym][p2.row][p2.col] = '#';
            found = true;
          }
        }
      }
```

## Complexity

| metric | cost |
|---|---|
| time | O(n² · p²) |
| space | O(n · r · c) |

For `n` symbols each with `p` inked pixels, every candidate pair of one symbol is compared with every other symbol's grid. With `r <= 10` and total width under 79, `p` stays small enough that the runtime on worst-case input stays under 1 s by a wide margin.