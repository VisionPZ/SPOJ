# ANARC05B — The Double HeLiX (SPOJ)

<https://www.spoj.com/problems/ANARC05B/>

## Problem

Two finite, strictly increasing integer sequences are given, one per line as `n v1 ... vn`. A path starts at the beginning of either sequence, walks forward, and at any common value may switch to the other sequence, collecting every value walked over. Print the maximum collected sum for each pair of sequences; the input ends with a line containing a single zero.

| item | bound |
|---|---|
| elements per sequence | 1 to 10000 |
| values | -10000 to 10000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
13 3 5 7 9 20 25 30 40 55 56 57 60 62
11 1 4 7 11 14 25 44 47 55 57 100
4 -5 100 1000 1005
3 -12 1000 1001
0
```

Output:

```
450
2100
```

## Idea

Merge the two sequences with two pointers. Between two consecutive common values the path is stuck on one sequence, so its best contribution is the larger of the two segment sums; at each common value add the better segment plus the value itself, then reset. The tails after the last common value contribute the larger of the two remaining sums.

## Why It Works

1. Common values split both sequences into paired segments, and the path must traverse exactly one segment per pair to reach the next common value.
2. Choices at different common values are independent, so taking the maximum per segment is optimal.
3. The tails are the last independent choice; the path may finish on either sequence.
4. Negative values are handled because the maximum is taken over actual sums, not counts.

| term | meaning |
|---|---|
| `sumFirst`, `sumSecond` | sums since the last common value |
| `result` | accumulated best path sum |
| `firstPosition`, `secondPosition` | merge pointers |

## Code

```cpp
    while (firstPosition < firstCount && secondPosition < secondCount) {
      if (first[firstPosition] < second[secondPosition]) {
        sumFirst += first[firstPosition++];
      } else if (second[secondPosition] < first[firstPosition]) {
        sumSecond += second[secondPosition++];
      } else {
        result += std::max(sumFirst, sumSecond) + first[firstPosition];
        sumFirst = 0;
        sumSecond = 0;
        firstPosition++;
        secondPosition++;
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n + m) | O(n + m) |

| measure | Big O |
|---|---|
| time | linear in the sequence sizes |
| space | O(n + m) for the sequences |
