# PATULJCI - Snow White and the N dwarfs (SPOJ)

<https://www.spoj.com/problems/PATULJCI/>

## Problem

A line of N dwarfs wears caps of C colors. For each of M pictures covering a range [A, B] of the line, decide whether one color appears strictly more than (B - A + 1) / 2 times, and name it.

| item | bound |
|---|---|
| N dwarfs | 3 to 300000 |
| C colors | 1 to 100000 |
| M pictures | 1 to 100000 |
| query | 1 <= A <= B <= N |

Sample:

```
10 3
1 2 1 2 1 2 3 2 3 3
8
1 2
1 3
1 4
1 5
2 5
2 6
6 9
7 10
```

Output:

```
no
yes 1
no
yes 1
no
yes 2
no
yes 3
```

## Idea

A majority element of a multiset survives cancelling pairs of different elements, so a segment tree stores, for every interval, the Boyer-Moore residue `(color, surplus)` and merges two children by cancelling their surpluses. A range query merges O(log N) nodes into one candidate. The candidate is then counted in [A, B] with a binary search over the sorted position list of its color, and the picture is pretty only when that count exceeds half the range.

## Why It Works

1. If a color appears more than half the time, cancelling a pair of different elements keeps it above half of the remaining elements, so the residue of the range is always that color.
2. Merging is order independent for the majority guarantee, so any merge order of the segment tree nodes yields the majority when one exists.
3. When no color is a majority the residue can be any color or empty, so the candidate is only a filter, never the answer.
4. The position list of each color is sorted, so two binary searches give the exact occurrences inside [A, B].
5. Strictly more than half is tested as `2 * occurrences > length`, with exact integers.

| term | meaning |
|---|---|
| `Candidate` | Boyer-Moore residue: surviving color and surplus |
| `colorStart` | prefix offsets of each color inside `colorPositions` |
| `size` | next power of two above N, the segment tree base |

## Code

```cpp
Candidate combine(const Candidate& first, const Candidate& second) {
  if (first.surplus == 0) return second;
  if (second.surplus == 0) return first;
  if (first.color == second.color) return {first.color, first.surplus + second.surplus};
  if (first.surplus > second.surplus) return {first.color, first.surplus - second.surplus};
  return {second.color, second.surplus - first.surplus};
}
```

```cpp
    int low = left - 1 + size;
    int high = right + size;
    while (low < high) {
      if ((low & 1) != 0) leftCandidate = combine(leftCandidate, tree[low++]);
      if ((high & 1) != 0) rightCandidate = combine(tree[--high], rightCandidate);
      low >>= 1;
      high >>= 1;
    }
    Candidate candidate = combine(leftCandidate, rightCandidate);
    int color = candidate.color;
    const int* begin = colorPositions + colorStart[color];
    const int* end = colorPositions + colorStart[color + 1];
    int occurrences = static_cast<int>(
        std::upper_bound(begin, end, right - 1) - std::lower_bound(begin, end, left - 1));
    if (2 * occurrences > right - left + 1) {
      output += "yes ";
      output += std::to_string(color);
      output += '\n';
    } else {
      output += "no\n";
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(N) | O(N + C) |
| one picture | O(log N) | O(1) |
| all pictures | O(N + M log N) | O(N + C) |

| measure | Big O |
|---|---|
| time | O(N + M log N) |
| space | O(N + C) |
