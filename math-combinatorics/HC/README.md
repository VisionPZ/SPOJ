# HC - Coins game (SPOJ)

<https://www.spoj.com/problems/HC/>

## Problem

A line of coins belongs to lxh or hhb. A move merges two adjacent coins: the result belongs to hhb if both were the same owner, otherwise to lxh. lxh moves first and both play optimally. Print the owner of the final coin.

| item | bound |
|---|---|
| cases T | several |
| coins N | up to 100000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
2
lxh
hhb
```

Output:

```
lxh
```

## Idea

Encode lxh as 1 and hhb as 0. Merging is exactly xor: different merges to 1 (lxh) and equal merges to 0 (hhb). The final coin is the xor of all coins, i.e. the parity of the number of lxh coins, independent of the order and of any strategy.

## Why It Works

1. `1 xor 1 = 0`, `0 xor 0 = 0`, `1 xor 0 = 1` matches the merge rule exactly.
2. Xor is associative and commutative, so every merge order gives the same final value.
3. Strategy cannot change the result, so optimal play is irrelevant.
4. The parity of lxh coins is computed in one pass.

| term | meaning |
|---|---|
| `parity` | xor of the coin bits |

## Code

```cpp
    int parity = 0;
    for (int index = 0; index < coinCount; index++) {
      if (std::scanf("%7s", name) != 1) return 0;
      if (name[0] == 'l') parity ^= 1;
    }
    std::printf("%s\n", parity ? "lxh" : "hhb");
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(total coins) |
| space | O(1) |
