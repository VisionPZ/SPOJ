# PRESIDEN - The new President (SPOJ)

<https://www.spoj.com/problems/PRESIDEN/>

## Problem

An election with C candidates and V voters (V odd). Each voter ranks all candidates. In round 1 every candidate competes and each voter picks his highest-ranked candidate. A candidate with more than 50% of the votes wins immediately; otherwise the top two candidates go to round 2, where each voter again picks his higher-ranked of the two, and the one with more votes wins. The input guarantees the second and third candidates of round 1 never tie.

| item | bound |
|---|---|
| cases T | up to 100 |
| candidates C | 1 to 100 |
| voters V | 1 to 100, always odd |

Sample:

```
2
2 3
2 1
1 2
2 1
3 5
1 2 3
1 2 3
2 1 3
2 3 1
3 2 1
```

Output:

```
2 1
2 2
```

## Idea

Store every voter's ranking. Count first preferences for round 1 and take the candidate with the most votes. If his count is more than half of V he wins in round 1. Otherwise find the runner-up with the most votes among the rest; the guarantee makes the top two unambiguous as a set. For round 2, walk each ranking and give the vote to whichever of the two contenders appears first.

## Why It Works

1. In round 1 the only competing candidates are all of them, so a voter's vote is exactly his first preference, and `votes[c]` counts them.
2. More than 50% means `2 * votes > V`; with V odd at most one candidate can pass it, so the winner is unique.
3. If nobody passes it, the two candidates with the largest counts are exactly the top two, and the statement rules out a tie between the second and the third.
4. In round 2 each voter votes for the earlier of the two contenders in his ranking, so one scan per voter splits the votes between them.
5. V is odd, so the round-2 counts can never tie and the comparison picks the true winner.

| term | meaning |
|---|---|
| `votes` | round-1 count per candidate |
| `first`, `second` | the two round-2 contenders |
| `lead`, `rival` | round-2 counts for those two |

## Code

```cpp
        std::vector<int> votes(c + 1, 0);
        for (int i = 0; i < v; ++i) ++votes[pref[i][0]];
        int first = 1;
        for (int cand = 2; cand <= c; ++cand) {
            if (votes[cand] > votes[first]) first = cand;
        }
        if (votes[first] * 2 > v) {
            std::printf("%d 1\n", first);
            continue;
        }
```

```cpp
        for (int i = 0; i < v; ++i) {
            for (int j = 0; j < c; ++j) {
                int cand = pref[i][j];
                if (cand == first) {
                    ++lead;
                    break;
                }
                if (cand == second) {
                    ++rival;
                    break;
                }
            }
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(V * C) | O(V * C) |
| whole input | O(T * V * C) | O(V * C) |

| measure | Big O |
|---|---|
| time | O(T * V * C) |
| space | O(V * C) |
