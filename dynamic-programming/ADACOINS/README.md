# ADACOINS - Ada and Coins (SPOJ)

<https://www.spoj.com/problems/ADACOINS/>

## Problem

Ada has N coins with values Ai and asks Q range queries [B, E]: how many distinct subset sums of her coins fall inside the range?

| item | bound |
|---|---|
| N | up to 10000 |
| Q | up to 500000 |
| coin value Ai | 1 to 100000 |
| query bounds B, E | 1 to 100000 |

Sample:

```
10 10
1 2 2 3 5 30 31 90 100 100
1 1
1 5
3 6
2 9
30 100
1 10000
30 32
5 12
9 29
190 220
```

Output:

```
1
5
4
8
40
231
3
8
5
25
```

## Idea

A subset sum never exceeds the largest query bound that can be asked, 100000, so a 100001-bit set tracks exactly the sums that matter. For each coin the set of reachable sums becomes `reachable | (reachable << coin)`, which is one bitset OR and shift. A prefix count over the final set answers any [B, E] query as `prefix[E] - prefix[B - 1]` in O(1).

## Why It Works

1. `reachable[s]` is true exactly when some subset of the processed coins sums to s; initially only the empty subset, sum 0, is reachable.
2. Adding a coin of value a offers every old sum s as s + a, and no other sums, so `reachable |= reachable << a` is the exact 0/1-knapsack update.
3. Sums above 100000 are dropped by the bitset width; they can never contribute to a query bound of at most 100000 and shifting only increases sums.
4. The prefix array counts reachable sums at most x, so a range count is a difference of two prefixes.
5. B is at least 1, so sum 0 is never counted; the prefix starts at index 1 for that reason.

| term | meaning |
|---|---|
| `reachable` | bitset of achievable subset sums |
| `prefix[x]` | number of achievable sums in [1, x] |

## Code

```cpp
  std::bitset<maximumSum + 1> reachable;
  reachable[0] = true;
  for (int index = 0; index < coinCount; index++) {
    int value = 0;
    if (!fastio::readInt(value)) return 0;
    reachable |= reachable << value;
  }
```

```cpp
  static int prefix[maximumSum + 1];
  for (int value = 1; value <= maximumSum; value++) {
    prefix[value] = prefix[value - 1] + (reachable[value] ? 1 : 0);
  }
```

```cpp
    fastio::writeInt(prefix[end] - prefix[begin - 1]);
```

Input and output go through a buffered `fread`/`fwrite` layer because Q reaches 500000 within a 1 s limit.

## Complexity

| phase | time | space |
|---|---|---|
| subset sums | O(N * 100000 / 64) | O(100000) bits |
| prefix counts | O(100000) | O(100000) |
| all queries | O(Q) | O(1) |

| measure | Big O |
|---|---|
| time | O(N * 100000 / 64 + Q) |
| space | O(100000) |
