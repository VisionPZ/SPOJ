# CNTINDX - Count Index (SPOJ)

<https://www.spoj.com/problems/CNTINDX/>

## Problem

An array starts empty and receives Q operations (Q up to 200000):

| operation | meaning |
|---|---|
| `1 x` | insert x at the end |
| `0` | delete the last inserted number, or print `invalid` when the array is empty |
| `2 x i j` | count occurrences of x in positions i..j (i <= j, x present) |

Values are between 1 and 200000. Sample:

```
7
1 10
1 20
2 20 1 2
0
2 10 1 1
0
0
```

Output:

```
1
1
invalid
```

## Idea

Keep, for every value x, the sorted list of array positions holding x. The array only grows and shrinks at its end, so a deletion always removes the largest position, which is the last entry of the popped value's list. Counting x inside [i, j] is then two binary searches over that list: the number of entries in the range.

## Why It Works

1. Insertions append increasing positions, so each per-value list stays sorted.
2. A deletion removes the last element of the array; its position is the maximum overall, hence the last entry of exactly that value's list, and popping it preserves sortedness.
3. `lower_bound(i)` skips positions below i and `upper_bound(j)` skips positions above j, so their distance is exactly the count of x in [i, j].
4. Every operation touches one list in O(log n), and the lists together hold at most Q positions.

## Code

```cpp
        stackValues.push_back(value);
        positions[value].push_back(static_cast<int>(stackValues.size()));
```

```cpp
          positions[stackValues.back()].pop_back();
          stackValues.pop_back();
```

```cpp
        std::vector<int>::const_iterator low =
            std::lower_bound(occurrences.begin(), occurrences.end(), first);
        std::vector<int>::const_iterator high =
            std::upper_bound(occurrences.begin(), occurrences.end(), last);
        std::printf("%d\n", static_cast<int>(high - low));
```

## Complexity

| phase | time | space |
|---|---|---|
| insert or delete | O(1) amortized | O(1) |
| count query | O(log n) | O(1) |
| whole input | O(Q log Q) | O(Q) |
