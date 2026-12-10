# TFSETS — Triple-Free Sets (SPOJ)

<https://www.spoj.com/problems/TFSETS/>

## Problem

Count the subsets of {1, 2, ..., n} that never contain both x and 2x and never contain both x and 3x, for each test case, modulo 1 000 000 001.

The first line holds T, the number of test cases. Each of the next T lines holds one integer n. For every n print one line with F(n) modulo 1 000 000 001.

| Item | Bound |
|---|---|
| Test cases T | 1 ≤ T ≤ 500 |
| n | 1 ≤ n ≤ 100 000 |
| Modulus | 1 000 000 001 |
| Judge limit | 8 s, 1536 MB |

Sample in, sample out:

```
5
3
1
10
20
39
```

```
5
2
198
43776
971827200
```

## Idea

Write a number as its core times a power of 2 times a power of 3, where the core is not divisible by 2 or 3. All numbers with the same core form a small staircase of cells: stepping down doubles, stepping right triples. Picking a valid subset means picking cells so that no two chosen cells touch down or right, like seats in a narrow staircase where neighbours may not both be taken.

Count one staircase with a row-by-row bitmask DP. A row is a bitmask over its columns, adjacent bits are banned inside a row, and a column used in one row is banned in the next. The trick is that the count depends only on the staircase shape, not on the core: for n ≤ 100 000 there are only 101 different shapes. Count each shape once, keep how many chains currently have it, and multiply the shape counts with powers.

The per-shape work is at most 17 rows against 233 masks. The naive way enumerates 2^n subsets, and recomputing the DP for every number repeats the row work n times.

## Why It Works

1. Every integer has one unique form `v = core · 2^a · 3^b` with the core free of factors 2 and 3.
2. Two numbers are linked by doubling or tripling only when they share a core, so separate cores never interact.
3. Inside one core, the ban "if x is chosen then 2x and 3x are not" becomes "if cell (a, b) is chosen then (a+1, b) and (a, b+1) are not". This is a local down/right rule on the staircase.
4. The staircase is a Young diagram: row widths never increase as the row index grows.
5. The row DP transition is `dp_next[m] = sum(dp[p])` over previous masks `p` with `p & m == 0`, where `m` itself has no two adjacent bits.
6. The total is a product over shapes, not over numbers.

| Term | Meaning |
|---|---|
| `core` | the number left after removing every factor 2 and 3 |
| `shape` | the list of row widths of one chain at a given n |
| `count(shape)` | valid configurations on that staircase |
| `freq(shape)` | how many chains have this shape at the current n |
| `F(n)` | `prod(count(shape) ^ freq(shape)) mod 1 000 000 001` |

The modulus is composite (7 · 11 · 13 · 19 · 52579), so dividing a running product by an old chain count can fail. The program never divides: it recomputes the product from shape frequencies, and the frequencies absorb every change.

A script generated the counts for n = 10. The chains are core 1 with values 1, 2, 3, 4, 6, 8, 9; core 5 with 5, 10; core 7 with 7.

| Shape | Row widths | Count | Chains at n = 10 |
|---|---|---|---|
| `[3, 2, 1, 1]` | 3, 2, 1, 1 | 33 | core 1 |
| `[2]` | 2 | 3 | core 5 |
| `[1]` | 1 | 2 | core 7 |

For shape `[3, 2, 1, 1]`, the DP states after each row are `{0: 1, 1: 1, 2: 1, 4: 1, 5: 1}`, then `{0: 5, 1: 3, 2: 4}`, then `{0: 12, 1: 9}`, then `{0: 21, 1: 12}`, which sums to 33. The product 33 · 3 · 2 = 198 matches F(10).

## Code

**Mask tables for each row width.** Built once at startup.

```cpp
  for (int width = 0; width <= maxWidth; width++) {
    for (int mask = 0; mask < (1 << width); mask++) {
      if ((mask & (mask << 1)) == 0) allowedMasks[width].push_back(mask);
    }
  }
```

Width 11 is the largest staircase row because 3^10 = 59 049 and 3^11 = 177 147. The mask check `mask & (mask << 1)` removes every mask with two adjacent bits.

**Count one shape.** Row-by-row DP over a vector of masks and ways.

```cpp
static int64_t countShape(const std::vector<int>& rows) {
  if (rows.empty()) return 1;
  static std::vector<int64_t> current, following;
  current.assign(1 << rows[0], 0);
  for (int mask : allowedMasks[rows[0]]) current[mask] = 1;
  for (size_t rowIndex = 1; rowIndex < rows.size(); rowIndex++) {
    int width = rows[rowIndex];
    following.assign(1 << width, 0);
    for (int mask : allowedMasks[width]) {
      int64_t total = 0;
      for (int previous : allowedMasks[rows[rowIndex - 1]]) {
        if (previous & mask) continue;
        total += current[previous];
      }
      following[mask] = total % modulus;
    }
    current.swap(following);
  }
  int64_t total = 0;
  for (size_t index = 0; index < current.size(); index++) total += current[index];
  return total % modulus;
}
```

The loop runs once per row, not once per number, and the modulo keeps the values small. The result is cached by shape, so each of the 101 shapes is counted once.

**Sweep n once.** Update the staircase, move one unit of frequency from the old shape to the new one, and answer when n is queried.

```cpp
  for (int number = 1; number <= maxInput; number++) {
    int core = number;
    int row = 0, column = 0;
    while (core % 2 == 0) { core /= 2; row++; }
    while (core % 3 == 0) { core /= 3; column++; }
    std::vector<int>& rows = rowsOfCore[core];
    std::vector<int> before(rows);
    int oldId = shapeId(before);
    while ((int)rows.size() <= row) rows.push_back(0);
    rows[row] = column + 1;
    int newId = shapeId(rows);
    shapeUsage[oldId] -= 1;
    shapeUsage[newId] += 1;
    if (nextQuery < sortedQueries.size() && number == sortedQueries[nextQuery]) {
      int64_t product = 1;
      for (size_t id = 0; id < shapeUsage.size(); id++) {
        if (shapeUsage[id] > 0) {
          product = product * powerMod(shapeCounts[id], shapeUsage[id]) % modulus;
        }
      }
      answers[number] = product;
      nextQuery++;
    }
  }
```

`rows[row] = column + 1` is exact: when `value` is the new cell of its chain, the cell `value / 3` already sits at column `column - 1`. Queries are sorted once, so each answer is built only at its own n.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(T) | O(T) |
| Build mask tables | O(2^11) | O(2^11) |
| Count each distinct shape | O(R · F^2) | O(F) |
| Sweep numbers 1 to max n | O(n) | O(n) staircase rows |
| Build each queried answer | O(S · log n) | O(S) |

`R` is at most 17 rows, `F` at most 233 valid masks, and `S` is the number of distinct shapes, 101 for the full range. `Q` is the number of distinct queried values.

| Measure | Big O |
|---|---|
| Time | O(n + S · R · F^2 + Q · S · log n) |
| Space | O(n + 2^11) |

With the stated bounds, the sweep and the answer products dominate: about 100 000 loop steps plus at most 500 · 101 modular powers. The naive enumeration of 2^n subsets is impossible at n = 100 000, and recomputing one row DP per number multiplies the staircase work by n.
