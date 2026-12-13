# ICANDIES - Candies (SPOJ)

<https://www.spoj.com/problems/ICANDIES/>

## Problem

Sava splits N candies between Sara and Sami. Sara's share must be a positive multiple of 3, Sami's a positive multiple of 5, and Sara's share must be as large as possible. For each case print `Case X: A` with the maximum Sara share, or `-1` when no split makes both sisters happy.

| item | bound |
|---|---|
| cases T | up to 50 |
| N | 1 to 1000000 |

Sample:

```
3
8
9
20
```

Output:

```
Case 1: 3
Case 2: -1
Case 3: 15
```

## Idea

Sami's share is a positive multiple of 5, so it is `5k` with `k >= 1`, and Sara's share is `N - 5k`. Sara's share is divisible by 3 exactly when `5k ≡ N (mod 3)`, that is `k ≡ 2N (mod 3)`. The smallest positive such `k` leaves the largest possible share for Sara; if that share is not positive, no valid split exists.

## Why It Works

1. Any valid split gives Sami `5k` candies for some integer `k >= 1`, so Sara receives `N - 5k`.
2. `N - 5k` is a multiple of 3 exactly when `5k ≡ N (mod 3)`, and since `5 ≡ 2` this is `k ≡ 2N (mod 3)`.
3. The least positive `k` in that residue class is `2N mod 3`, or 3 when that residue is 0. Every larger `k` gives Sara fewer candies, so this choice is optimal.
4. If `N - 5k <= 0` then Sara's share is not positive, and increasing `k` only makes it smaller, so the answer is `-1`.

| term | meaning |
|---|---|
| `residue` | `2N mod 3` |
| `fives` | `k`, the multiple of 5 handed to Sami |

## Code

```cpp
    int residue = (2 * candies) % 3;
    int fives = residue == 0 ? 3 : residue;
    int sara = candies - 5 * fives;
```

```cpp
    std::printf("Case %d: %d\n", caseIndex, sara > 0 ? sara : -1);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| whole input | O(T) | O(1) |
