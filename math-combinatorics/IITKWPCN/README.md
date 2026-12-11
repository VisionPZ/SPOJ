# IITKWPCN - Playing with Balls (SPOJ)

<https://www.spoj.com/problems/IITKWPCN/>

## Problem

A bag holds W white and B black balls. Repeatedly draw two: two of the same colour return one white ball, two different colours return one black ball. Print the probability that the last ball is black, with 6 decimals.

| item | bound |
|---|---|
| cases T | up to 10^4 |
| W, B | up to 10^8 |

Sample:

```
2
1 1
1 2
```

Output:

```
1.000000
0.000000
```

## Idea

The parity of the black count never changes: drawing two black balls removes two blacks and adds a white; drawing one of each removes one black and adds one black back; drawing two whites leaves blacks untouched. So the final ball is black exactly when B is odd, with probability 1 or 0.

## Why It Works

1. Each move changes the black count by 0 or -2, preserving parity.
2. The last ball's colour is therefore determined by the initial parity.
3. The probability is degenerate: 1.000000 for odd B, 0.000000 otherwise.
4. Exact fraction recursion over all small (W, B) confirms it.

| term | meaning |
|---|---|
| `white`, `black` | initial counts |
| answer | `1.0` if B is odd else `0.0` |

## Code

```cpp
    long long white, black;
    if (std::scanf("%lld %lld", &white, &black) != 2) return 0;
    std::printf("%.6f\n", (black % 2) ? 1.0 : 0.0);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |
