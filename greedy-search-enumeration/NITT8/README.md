# NITT8 - Dating Rishi (SPOJ)

<https://www.spoj.com/problems/NITT8/>

## Problem

N girls stand in a line with heights `h[1..N]`. Pick two positions `i < j`; the friendship quotient is `(j - i) * min(h[i], h[j])`. Maximize it over all pairs.

| item | bound |
|---|---|
| cases T | up to 20 |
| N | up to 100000 |
| heights | up to 10^9 |

Sample:

```
2
4
3 2 1 3
5
4 2 3 1 4
```

Output:

```
9
16
```

## Idea

Keep two pointers at the ends of the line. Evaluate the pair `(left, right)`, then move the pointer standing on the shorter height inward. The shorter endpoint can never be part of a better pair with any position still inside the window, so discarding it loses nothing.

## Why It Works

1. Suppose `h[left] <= h[right]`. For any `k` with `left < k < right`, `min(h[left], h[k]) <= h[left]` and `k - left < right - left`, so `(k - left) * min(h[left], h[k]) < (right - left) * h[left]`, which was already evaluated.
2. Therefore no optimal pair uses `left` as its left endpoint inside the current window, and `left` can move right.
3. The argument is symmetric when `h[right] < h[left]`: `right` can move left.
4. Each step preserves at least one optimal pair in the window, so the best evaluated pair is the global optimum.

| term | meaning |
|---|---|
| `left`, `right` | window ends |
| `best` | best product so far |

## Code

```cpp
    while (left < right) {
      long long current = (right - left) * std::min(height[left], height[right]);
      best = std::max(best, current);
      if (height[left] <= height[right]) {
        left++;
      } else {
        right--;
      }
    }
```

```cpp
  while (current >= '0' && current <= '9') {
    parsed = parsed * 10 + (current - '0');
    current = nextChar();
  }
```

```cpp
    for (long long i = 0; i < n; i++) {
      if (!readInt(height[i])) return 0;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(N) for the heights |
