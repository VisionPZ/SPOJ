# WEIRDFN - Weird Function (SPOJ)

<https://www.spoj.com/problems/WEIRDFN/>

## Problem

Define `F[1] = 1` and `F[i] = (a * M[i] + b * i + c) % 1000000007` for `i > 1`, where `M[i]` is the median of `{F[1], ..., F[i-1]}`. For an even count the median is the first of the two middle elements, so it is always the element at sorted index `(k - 1) / 2`. For each test case print `F[1] + F[2] + ... + F[n]`, without reducing the sum modulo `1000000007`.

| item | bound |
|---|---|
| cases T | up to 100 |
| a, b, c | 0 to 1000000006 |
| n | 1 to 200000 |
| time limit | 1.116 s |
| source limit | 50000 B |

Sample:

```
2
1 0 0 3
3 1 2 6
```

Output:

```
3
103
```

## Idea

The median is needed after every insertion, so keep the values seen so far split into a lower half and an upper half:

- `lower`, a max-heap holding the `ceil(k/2)` smallest values,
- `upper`, a min-heap holding the remaining `floor(k/2)` values.

The lower median is then always `lower.top()`. A new value goes to `lower` when it is at most that top, otherwise to `upper`, and sizes are restored to `lower == upper` or `lower == upper + 1` by moving one element across.

## Why It Works

1. For `k` seen values the lower median is the element of rank `(k - 1) / 2` (0-based), that is the `ceil(k/2)`-th smallest.
2. `lower` contains exactly the `ceil(k/2)` smallest values, so its maximum is that rank element.
3. Every value in `lower` is at most every value in `upper` (the split is by comparison against `lower.top()` and only the two extreme elements move), so the two heaps together are the whole multiset.
4. After each insertion the sizes differ by at most one, which is exactly the rank condition above.
5. `a * M[i] + b * i + c` is below `10^18`, and the printed sum is below `2 * 10^14`, so both fit in a signed 64-bit integer.

| term | meaning |
|---|---|
| `lower.top()` | current lower median |
| `sum` | exact sum of all `F` values |

## Code

```cpp
      if (index > 1) value = (a * lower.top() + b * index + c) % kMod;
```

```cpp
      if (lower.size() > upper.size() + 1) {
        upper.push(lower.top());
        lower.pop();
      } else if (upper.size() > lower.size()) {
        lower.push(upper.top());
        upper.pop();
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(n log n) | O(n) |
| all cases | O(sum of n log n) | O(max n) |

| measure | Big O |
|---|---|
| time | `O(n log n)` per case |
| space | `O(n)` per case |
