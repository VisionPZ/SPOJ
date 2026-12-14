# XOINC - A Coin Game (SPOJ)

<https://www.spoj.com/problems/XOINC/>

## Problem

A stack of N coins sits on the ground, each coin with a value. Two players alternate taking coins from the top: the first move takes one or two coins, and after that a player takes at least one and at most twice the number the opponent took last. Both players maximize their own total. What is the largest total the first player can guarantee?

| item | bound |
|---|---|
| N | 5 to 2000 |
| coin value | 1 to 100000 |
| time limit | 1 s |
| memory limit | 1536 MB |

Sample:

```
5
1
3
1
7
2
```

Output:

```
9
```

## Idea

Number the coins from the top and let `suffix[i]` be the value of coins i..N-1. A game state is two numbers: `taken`, the coins already removed, and `previous`, the amount the opponent took on the last move. The player to move may take k coins for any k from 1 to `2*previous`, gaining those top k coins. The opponent then faces `(taken+k, k)`.

Let `best[taken][previous]` be the most the player to move can collect from that state. Whatever the opponent collects later comes out of the remaining pile, so

```
best[taken][previous] = suffix[taken] - min over k of best[taken+k][k].
```

The answer is `best[0][1]`: a previous take of one allows exactly one or two coins, the same as the first move.

Scanning `previous` upward keeps the running minimum of the right side. Going from j-1 to j adds exactly two moves, k = 2j-1 and k = 2j, so the table costs O(N^2) instead of O(N^3).

## Why It Works

1. Every legal move takes the top k coins with 1 <= k <= 2*previous, and the rest of the game depends only on `taken+k` and `k`. The state is complete.
2. The player to move gets `suffix[taken]` minus everything the opponent eventually gets, and the opponent's best from the next state is `best[taken+k][k]`. One move is worth `suffix[taken] - best[taken+k][k]`.
3. Maximizing over k is the same as subtracting the minimum of `best[taken+k][k]`, which the running minimum tracks.
4. `best[N][j]` is zero for every j: no coins remain. Rows fill from the bottom of the stack upward, so every lookup is already computed.

| term | meaning |
|---|---|
| `suffix[i]` | total value of coins i..N-1 |
| `best[i][j]` | most the player to move can get with i coins gone and j taken last |
| `previous` | j, the opponent's last take |
| `take` | k, the current move |

Worked sample: coins 1 3 1 7 2. The first player takes 1. The second takes 1. The first then takes 2 coins, 1 and 7, reaching 9. The second keeps the last coin, 2. Opening with 2 coins would hand the second player the remaining 10, so 9 is the best guarantee.

## Code

Suffix totals, so a move's value is one subtraction:

```cpp
        std::vector<int> suffix(coinCount + 1, 0);
        for (int index = coinCount - 1; index >= 0; --index) {
            suffix[index] = suffix[index + 1] + coins[index];
        }
```

The running minimum only looks at the two moves a new j adds:

```cpp
            for (int previous = 1; previous <= coinCount; ++previous) {
                int take = 2 * previous - 1;
                if (take <= available) {
                    lowest = std::min(lowest, best[(taken + take) * width + take]);
                }
                take = 2 * previous;
                if (take <= available) {
                    lowest = std::min(lowest, best[(taken + take) * width + take]);
                }
                best[taken * width + previous] = suffix[taken] - lowest;
            }
```

One integer per case:

```cpp
        std::printf("%d\n", best[1]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N^2) | O(N^2) |
| input | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | quadratic in N |
| space | quadratic in N |

The naive table tries every move at every state, O(N^3); the running minimum removes that inner scan.
