# ACPC10B - Repeating digit-square sequences (SPOJ)

<https://www.spoj.com/problems/ACPC10B/>

## Problem

For a number, repeatedly replace it by the sum of the squares of its digits. Every such sequence ends in the fixed point `1` or in the cycle `89, 145, 42, 20, 4, 16, 37, 58`. For each pair `A B`, generate a prefix of A's sequence and a prefix of B's sequence that end at the same number, using as few numbers as possible, and print `A B S` where `S` is the minimum total length of the two prefixes. If the sequences never meet, `S = 0`. The input is a sequence of pairs closed by a `0 0` line.

| item | bound |
|---|---|
| `A`, `B` | `0 < A, B < 10^9` |
| judge limit | 1000 ms, 1536 MB, source limit 50000 B |

Sample input and output:

```
89 89
19 100
61 19
0 0
```

```
89 89 2
19 100 5
61 19 0
```

`89` is already shared, so both prefixes have one number. `19` reaches `100` after four numbers and `100` starts there. `61` ends in the 89-cycle while `19` ends at `1`, so they never meet.

## Idea

Both sequences are deterministic, so once a value repeats everything after it is a cycle that has already appeared. Only the prefix up to the first repeat matters. Record the step index of each value in that prefix; for a value shared by both prefixes at 0-based indices `i` and `j` the two prefix lengths are `i + 1` and `j + 1`, so the cost is `i + j + 2`. The answer is the minimum of that cost over all shared values, or `0` when there is none.

After the first step every value is a sum of at most nine digit squares, hence at most `9 * 81 = 729`, so one fixed array of 1000 slots covers every reachable value. The starting value can be larger than 729 and is therefore only indexed after one step; it is shared only when `A == B`, where the answer is exactly `2`. Per-case stamps mark which slots belong to the current case, so the arrays never need clearing.

## Why It Works

1. The step function is deterministic: if a value appears twice, the sequence from the second occurrence repeats the first, so the first-repeat prefix contains every value the sequence can ever show.
2. The shortest prefix of A's sequence ending at a shared value `v` has length `i + 1`, and likewise `j + 1` for B, giving exactly `i + j + 2`; minimizing over shared values gives the minimum total length.
3. If the two sequences ever meet, they coincide from that point on and end in the same cycle; if they do not meet, they end in different cycles, one at `1` and one in the 89-cycle, which is exactly the case `S = 0`.
4. Every value after the first step is at most `729 < 1000`, so the fixed arrays cover all of them, and the only unindexed value is the start, which is shared exactly when `A == B`.
5. A slot is read only when its stamp equals the current case stamp, so it always holds a position from the current case and never a stale one.

## Code

**Positions until the first repeat.** The start is stepped once before indexing, then each value is stored with its index until a stamped value repeats.

```cpp
  if (value >= kMaxValue) {
    value = digitSquareSum(value);
    index = 1;
  }
```

**Input loop.** Pairs are read until `0 0`, with the scanf result checked.

```cpp
  while (std::scanf("%d %d", &a, &b) == 2) {
```

**Intersection scan.** Only values of A's prefix are visited, and B's stamp decides whether they are shared.

```cpp
        const int total = positionsA[value] + positionsB[value] + 2;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(L) | O(1) |
| all cases | O(total input) | O(1) |

`L` is the prefix length up to the first repeat, at most about 1000 and in practice a few dozen; the working space is four fixed arrays of 1000 integers.
