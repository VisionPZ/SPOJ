# MCARDS - Maverick cards (SPOJ)

<https://www.spoj.com/problems/MCARDS/>

## Problem

C colors, N cards of each color, dealt in a sequence of C*N cards. The cards must be rearranged into color groups, each group sorted by value, with the group order free. One move relocates one card. Find the minimum number of moves.

| item | bound |
|---|---|
| C | 1 to 4 |
| N | 1 to 100 |
| cards | C*N, all distinct |

Sample:

```
2 2
2 1
1 2
1 1
2 2
```

Output:

```
2
```

## Idea

Fix an order of the color groups. The finished hand is then a fixed sequence: every card of the first color in increasing value, then the second color, and so on. A card that is never moved keeps its position relative to the other unmoved cards, so the unmoved cards form a common subsequence of the deal and of the finished hand. For one color order this is a longest increasing subsequence over the key `position(color)*N + value` of each dealt card. Try all C! color orders (at most 24), keep the longest, and the answer is `C*N - kept`.

## Why It Works

1. One move relocates exactly one card, so `moves >= C*N - kept` for any set of cards that stay untouched.
2. The untouched cards must appear in the same relative order in the deal and in the finished hand, which is exactly a common subsequence.
3. For a fixed color order the finished hand is sorted by `position(color)*N + value`, and since all cards are distinct, a longest increasing subsequence of those keys is a longest common subsequence.
4. Moving every other card into its place takes exactly `C*N - kept` moves, so the bound is reached.
5. The group order is free, so the maximum over all C! orders is the best kept set.

| term | meaning |
|---|---|
| `kept` | cards left untouched |
| `key` | rank of a card in the finished hand |

## Code

Longest increasing subsequence of the keys for one color order:

```cpp
        std::vector<int> tails;
        tails.reserve(total);
        for (int i = 0; i < total; ++i) {
            int key = position[cardColor[i]] * perColor + cardValue[i];
            std::vector<int>::iterator slot =
                std::lower_bound(tails.begin(), tails.end(), key);
            if (slot == tails.end()) {
                tails.push_back(key);
            } else {
                *slot = key;
            }
        }
```

All color orders, then the answer:

```cpp
    } while (std::next_permutation(order.begin(), order.end()));
    std::printf("%d\n", total - fixed);
```

## Complexity

| phase | time | space |
|---|---|---|
| one color order | O(C*N log(C*N)) | O(C*N) |
| all C! orders | O(C! * C*N log(C*N)) | O(C*N) |

| measure | Big O |
|---|---|
| time | O(C! * C*N log(C*N)) |
| space | O(C*N) |

C is at most 4 and C*N at most 400, so the worst case is a few thousand operations.
