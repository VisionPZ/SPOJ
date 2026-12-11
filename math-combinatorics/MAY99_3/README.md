# MAY99_3 - Water jug (SPOJ)

<https://www.spoj.com/problems/MAY99_3/>

## Problem

Two jugs of x and y litres, filled and emptied from a well, with pouring between them. Can either jug hold exactly z litres? Answer YES or NO.

| item | bound |
|---|---|
| cases T | up to 25 |
| x, y, z | up to 10^8 |

## Idea

Possible exactly when `z <= max(x, y)` and `z` is a multiple of `gcd(x, y)`.

## Why It Works

1. Every measurable amount is an integer combination `a x + b y`, which is always a multiple of the gcd.
2. With two jugs the standard pouring procedure achieves every multiple of the gcd up to `max(x, y)`.
3. A target above the larger jug can never be held, and a target that is not a gcd multiple can never be formed.

| term | meaning |
|---|---|
| `common` | gcd of the jug sizes |
| `possible` | the criterion |

## Code

```cpp
    const long long common = std::gcd(first, second);
    const bool possible = target <= (first > second ? first : second) && target % common == 0;
    std::printf("%s\n", possible ? "YES" : "NO");
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log min(x, y)) | O(1) |

| measure | Big O |
|---|---|
| time | O(T log V) |
| space | O(1) |
