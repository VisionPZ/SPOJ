# MARIO2 - Mario and mushrooms (SPOJ)

<https://www.spoj.com/problems/MARIO2/>

## Problem

Mario starts at HP 0 and receives mushrooms in random order: each max mushroom adds 1 HP, each bad mushroom subtracts m HP, and he dies as soon as his HP is zero or less after a mushroom. With k bad mushrooms the track holds exactly m*k+1 max mushrooms, so the final HP is always 1. For each pair m, k output the probability that Mario survives the whole track, rounded to eight decimals.

| item | bound |
|---|---|
| m | 1 to 1000 |
| k | 1 to 1000 |
| cases T | not bounded in the statement |

Sample input:

```
2
1 1
60 80
```

Sample output:

```
Case #1: 0.33333333
Case #2: 0.00020488
```

## Idea

The track is a sequence of n = (m+1)k+1 steps: k steps of -m and mk+1 steps of +1, with total sum 1. Surviving means every prefix sum is positive. The cycle lemma gives exactly one positive rotation per rotation class, so exactly 1 arrangement out of n survives and the answer is 1/n, printed as `Case #i: %.8f`.

## Why It Works

1. Every arrangement has the same n = (m+1)k+1 steps, so there are n rotations per arrangement, and rotation preserves the step multiset.
2. The final HP is (mk+1) - m*k = 1, so the total sum is positive and the cycle lemma applies to steps bounded above by 1.
3. The cycle lemma states that such a sequence has exactly one cyclic rotation whose prefix sums are all positive, hence exactly n-th of all arrangements survive.
4. The probability is therefore 1/n for every m and k, and `gen.py` checks it against an exact lattice-path count for m up to 5 and k up to 4.

| term | meaning |
|---|---|
| `n` | (m+1)k+1, total mushrooms |
| `decrease` | m, HP lost per bad mushroom |
| `badCount` | k, number of bad mushrooms |

## Code

```cpp
    if (std::scanf("%d %d", &decrease, &badCount) != 2) return 0;
```

```cpp
    const int total = (decrease + 1) * badCount + 1;
```

```cpp
    std::printf("Case #%d: %.8f\n", index, 1.0 / static_cast<double>(total));
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(T), linear in the input |
| space | O(1) |
