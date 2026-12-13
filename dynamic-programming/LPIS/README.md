# LPIS - Longest Perfect Increasing Subsequence (SPOJ)

<https://www.spoj.com/problems/LPIS/>

## Problem

A perfect increasing subsequence is a subsequence in which every pair of consecutive elements differs by exactly 1. Given a sequence of N integers, output the length of its longest perfect increasing subsequence.

| item | bound |
|---|---|
| N | 1 to 100000 |
| each value | 1 to 1000000 |
| time limit | 1 s |
| memory limit | 1536 MB |

Sample:

```
9
5 1 5 6 2 3 8 7 4
```

Output:

```
4
```

## Idea

Keep `best[v]`, the longest perfect chain seen so far that ends exactly at value `v`. Scanning the sequence left to right, a new element `v` can only extend a chain that ended at `v - 1`, so `best[v] = max(best[v], best[v - 1] + 1)`. The answer is the largest `best[v]` ever reached.

## Why It Works

1. A perfect increasing subsequence ending at `v` is either the single element `v` or a perfect chain ending at `v - 1` followed by this element, so only `best[v - 1]` matters.
2. `best[v - 1]` is read before the current element updates anything, and `v - 1 != v`, so it always describes elements strictly earlier in the sequence.
3. Scanning left to right preserves the subsequence order requirement for every extension.
4. By induction over the positions, `best[v]` equals the longest perfect subsequence ending at `v` among processed elements, hence the running maximum is the global answer.

| term | meaning |
|---|---|
| `best` | chain length indexed by ending value |
| `length` | candidate chain ending at the current value |

## Code

```cpp
  std::vector<int> best(1000002, 0);
  int answer = 0;
```

```cpp
    int length = best[value - 1] + 1;
    if (length > best[value]) best[value] = length;
    if (length > answer) answer = length;
```

```cpp
  std::printf("%d\n", answer);
```

## Complexity

| measure | Big O |
|---|---|
| time | O(N) |
| space | O(max value) |
