# TRAVERSE - Traverse through the board (SPOJ)

<https://www.spoj.com/problems/TRAVERSE/>

## Problem

An n × n board holds one digit per square. From a square with digit `v` a step must move exactly `v` squares, either to the right or towards the bottom, and may not leave the board; a `0` is a dead end. Count the paths from the upper-left corner to the lower-right corner. The judge compares the output exactly, so no trailing newline is printed after the answer.

| item | bound |
|---|---|
| n | not stated; the kit exercises up to 1000 |
| square values | digits 0 to 9 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
4
2331
1213
1231
3110
```

Output:

```
3
```

The statement shows two more examples: `3332 1213 1232 2120` gives `0`, and the 5 × 5 board `11101 01111 11111 11101 11101` gives `7`.

## Idea

Let `paths[i][j]` be the number of ways to reach square `(i, j)`. Starting from `paths[0][0] = 1`, push every count forward: a square with digit `v` adds its count to `(i + v, j)` when `i + v < n` and to `(i, j + v)` when `j + v < n`. The answer is `paths[n-1][n-1]`. Path counts are sums of binomial coefficients and outgrow 64 bits for `n` above 36, so a count is a little-endian array of base-10^9 limbs.

## Why It Works

1. Every move increases the row or the column, so no square can be reached again; processing cells in row-major order visits each one only after all of its predecessors.
2. Each path is exactly a sequence of right/down jumps of the written size, and pushing a count along both legal moves counts every such sequence once.
3. A `0` has no outgoing move, which is precisely the dead end described by the statement.
4. By induction `paths[i][j]` equals the number of paths from the start to `(i, j)`, so the target cell holds the requested total.

| term | meaning |
|---|---|
| `paths` | flat `n * n` table of big-integer path counts |
| `limb` | base-10^9 digit of a count, least significant first |
| `step` | board digit at the current square |

## Code

```cpp
      int step = board[index];
      if (step == 0) continue;
      if (row + step < n) {
        addTo(paths[static_cast<std::size_t>(row + step) * n + column], paths[index]);
      }
      if (column + step < n) {
        addTo(paths[index + step], paths[index]);
      }
```

```cpp
    std::uint64_t sum = carry + target.limb[index];
    if (index < source.limb.size()) sum += source.limb[index];
    target.limb[index] = static_cast<std::uint32_t>(sum % 1000000000ULL);
    carry = sum / 1000000000ULL;
```

```cpp
  std::printf("%u", static_cast<unsigned>(value.limb.back()));
  for (std::size_t index = value.limb.size() - 1; index-- > 0;) {
    std::printf("%09u", static_cast<unsigned>(value.limb[index]));
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one board | O(n^3) word operations | O(n^3) words worst case |
| one board, 64-bit counts | O(n^2) | O(n^2) |

| measure | Big O |
|---|---|
| time | cubic in n with big integers, quadratic when a count fits one machine word |
| space | cubic in n with big integers, quadratic when a count fits one machine word |
